from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from werkzeug.utils import secure_filename
from database import db
from models.medical_record import MedicalRecord
from models.medication import Medication
from models.patient import Patient
from utils.s3 import upload_file_to_s3, get_presigned_url, delete_file_from_s3
from datetime import datetime

medical_bp = Blueprint('medical', __name__)

# Medical Records routes
@medical_bp.route('/records', methods=['GET'])
@jwt_required()
def get_medical_records():
    """Get all medical records for current user's patients"""
    try:
        user_id = int(get_jwt_identity())
        
        patients = Patient.query.filter_by(user_id=user_id).all()
        patient_ids = [p.id for p in patients]
        
        records = MedicalRecord.query.filter(MedicalRecord.patient_id.in_(patient_ids)).all()
        
        return jsonify([r.to_dict() for r in records]), 200
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@medical_bp.route('/records', methods=['POST'])
@jwt_required()
def create_medical_record():
    """Create a new medical record with optional file upload"""
    try:
        user_id = int(get_jwt_identity())
        
        if not request.form.get('patient_id') or not request.form.get('visit_date'):
            return jsonify({'error': 'Patient ID and visit date required'}), 400
        
        # Verify patient belongs to current user
        patient = Patient.query.filter_by(id=request.form.get('patient_id'), user_id=user_id).first()
        if not patient:
            return jsonify({'error': 'Patient not found'}), 404
        
        # Parse visit date
        try:
            visit_date = datetime.strptime(request.form.get('visit_date'), '%Y-%m-%d').date()
        except ValueError:
            return jsonify({'error': 'Invalid date format. Use YYYY-MM-DD'}), 400
        
        file_url = None
        
        # Handle file upload if provided
        if 'file' in request.files:
            file = request.files['file']
            result = upload_file_to_s3(file, folder='medical-reports')
            
            if not result['success']:
                return jsonify({'error': result['error']}), 400
            
            file_url = result['file_url']
        
        record = MedicalRecord(
            patient_id=request.form.get('patient_id'),
            visit_date=visit_date,
            diagnosis=request.form.get('diagnosis'),
            notes=request.form.get('notes'),
            file_url_s3=file_url
        )
        
        db.session.add(record)
        db.session.commit()
        
        return jsonify({'message': 'Medical record created', 'record': record.to_dict()}), 201
    
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@medical_bp.route('/records/<int:record_id>', methods=['GET'])
@jwt_required()
def get_medical_record(record_id):
    """Get medical record by ID"""
    try:
        user_id = int(get_jwt_identity())
        record = MedicalRecord.query.get(record_id)
        
        if not record:
            return jsonify({'error': 'Record not found'}), 404
        
        # Verify record belongs to current user
        patient = Patient.query.filter_by(id=record.patient_id, user_id=user_id).first()
        if not patient:
            return jsonify({'error': 'Unauthorized'}), 403
        
        record_dict = record.to_dict()
        
        # Add presigned URL if file exists
        if record.file_url_s3:
            record_dict['presigned_url'] = get_presigned_url(record.file_url_s3)
        
        return jsonify(record_dict), 200
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@medical_bp.route('/records/<int:record_id>', methods=['PUT'])
@jwt_required()
def update_medical_record(record_id):
    """Update medical record"""
    try:
        user_id = int(get_jwt_identity())
        record = MedicalRecord.query.get(record_id)
        
        if not record:
            return jsonify({'error': 'Record not found'}), 404
        
        # Verify record belongs to current user
        patient = Patient.query.filter_by(id=record.patient_id, user_id=user_id).first()
        if not patient:
            return jsonify({'error': 'Unauthorized'}), 403
        
        data = request.get_json()
        
        record.diagnosis = data.get('diagnosis', record.diagnosis)
        record.notes = data.get('notes', record.notes)
        
        db.session.commit()
        
        return jsonify({'message': 'Record updated', 'record': record.to_dict()}), 200
    
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@medical_bp.route('/records/<int:record_id>', methods=['DELETE'])
@jwt_required()
def delete_medical_record(record_id):
    """Delete medical record"""
    try:
        user_id = int(get_jwt_identity())
        record = MedicalRecord.query.get(record_id)
        
        if not record:
            return jsonify({'error': 'Record not found'}), 404
        
        # Verify record belongs to current user
        patient = Patient.query.filter_by(id=record.patient_id, user_id=user_id).first()
        if not patient:
            return jsonify({'error': 'Unauthorized'}), 403
        
        # Delete file from S3 if exists
        if record.file_url_s3:
            delete_file_from_s3(record.file_url_s3)
        
        db.session.delete(record)
        db.session.commit()
        
        return jsonify({'message': 'Record deleted'}), 200
    
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

# Medication routes
@medical_bp.route('/medications', methods=['GET'])
@jwt_required()
def get_medications():
    """Get all medications for current user's patients"""
    try:
        user_id = int(get_jwt_identity())
        
        patients = Patient.query.filter_by(user_id=user_id).all()
        patient_ids = [p.id for p in patients]
        
        medications = Medication.query.filter(Medication.patient_id.in_(patient_ids)).all()
        
        return jsonify([m.to_dict() for m in medications]), 200
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@medical_bp.route('/medications', methods=['POST'])
@jwt_required()
def create_medication():
    """Create a new medication tracking entry"""
    try:
        user_id = int(get_jwt_identity())
        data = request.get_json()
        
        if not data or not data.get('patient_id') or not data.get('medication_name'):
            return jsonify({'error': 'Patient ID and medication name required'}), 400
        
        # Verify patient belongs to current user
        patient = Patient.query.filter_by(id=data['patient_id'], user_id=user_id).first()
        if not patient:
            return jsonify({'error': 'Patient not found'}), 404
        
        # Parse dates if provided
        start_date = None
        end_date = None
        
        if data.get('start_date'):
            try:
                start_date = datetime.strptime(data['start_date'], '%Y-%m-%d').date()
            except ValueError:
                return jsonify({'error': 'Invalid start_date format. Use YYYY-MM-DD'}), 400
        
        if data.get('end_date'):
            try:
                end_date = datetime.strptime(data['end_date'], '%Y-%m-%d').date()
            except ValueError:
                return jsonify({'error': 'Invalid end_date format. Use YYYY-MM-DD'}), 400
        
        medication = Medication(
            patient_id=data['patient_id'],
            medication_name=data['medication_name'],
            dosage=data.get('dosage'),
            frequency=data.get('frequency'),
            start_date=start_date,
            end_date=end_date,
            notes=data.get('notes')
        )
        
        db.session.add(medication)
        db.session.commit()
        
        return jsonify({'message': 'Medication created', 'medication': medication.to_dict()}), 201
    
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@medical_bp.route('/medications/<int:med_id>', methods=['GET'])
@jwt_required()
def get_medication(med_id):
    """Get medication by ID"""
    try:
        user_id = int(get_jwt_identity())
        medication = Medication.query.get(med_id)
        
        if not medication:
            return jsonify({'error': 'Medication not found'}), 404
        
        # Verify medication belongs to current user
        patient = Patient.query.filter_by(id=medication.patient_id, user_id=user_id).first()
        if not patient:
            return jsonify({'error': 'Unauthorized'}), 403
        
        return jsonify(medication.to_dict()), 200
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@medical_bp.route('/medications/<int:med_id>', methods=['PUT'])
@jwt_required()
def update_medication(med_id):
    """Update medication"""
    try:
        user_id = int(get_jwt_identity())
        medication = Medication.query.get(med_id)
        
        if not medication:
            return jsonify({'error': 'Medication not found'}), 404
        
        # Verify medication belongs to current user
        patient = Patient.query.filter_by(id=medication.patient_id, user_id=user_id).first()
        if not patient:
            return jsonify({'error': 'Unauthorized'}), 403
        
        data = request.get_json()
        
        # Parse dates if provided
        if data.get('start_date'):
            try:
                start_date = datetime.strptime(data['start_date'], '%Y-%m-%d').date()
                medication.start_date = start_date
            except ValueError:
                return jsonify({'error': 'Invalid start_date format. Use YYYY-MM-DD'}), 400
        
        if data.get('end_date'):
            try:
                end_date = datetime.strptime(data['end_date'], '%Y-%m-%d').date()
                medication.end_date = end_date
            except ValueError:
                return jsonify({'error': 'Invalid end_date format. Use YYYY-MM-DD'}), 400
        
        medication.medication_name = data.get('medication_name', medication.medication_name)
        medication.dosage = data.get('dosage', medication.dosage)
        medication.frequency = data.get('frequency', medication.frequency)
        medication.notes = data.get('notes', medication.notes)
        
        db.session.commit()
        
        return jsonify({'message': 'Medication updated', 'medication': medication.to_dict()}), 200
    
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@medical_bp.route('/medications/<int:med_id>', methods=['DELETE'])
@jwt_required()
def delete_medication(med_id):
    """Delete medication"""
    try:
        user_id = int(get_jwt_identity())
        medication = Medication.query.get(med_id)
        
        if not medication:
            return jsonify({'error': 'Medication not found'}), 404
        
        # Verify medication belongs to current user
        patient = Patient.query.filter_by(id=medication.patient_id, user_id=user_id).first()
        if not patient:
            return jsonify({'error': 'Unauthorized'}), 403
        
        db.session.delete(medication)
        db.session.commit()
        
        return jsonify({'message': 'Medication deleted'}), 200
    
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@medical_bp.route('/patient/<int:patient_id>/medications', methods=['GET'])
@jwt_required()
def get_patient_medications(patient_id):
    """Get all medications for a specific patient"""
    try:
        user_id = get_jwt_identity()
        
        # Verify patient belongs to current user
        patient = Patient.query.filter_by(id=patient_id, user_id=user_id).first()
        if not patient:
            return jsonify({'error': 'Patient not found'}), 404
        
        medications = Medication.query.filter_by(patient_id=patient_id).all()
        
        return jsonify([m.to_dict() for m in medications]), 200
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500
