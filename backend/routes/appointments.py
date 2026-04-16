from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from database import db
from models.appointment import Appointment
from models.patient import Patient
from datetime import datetime

appointments_bp = Blueprint('appointments', __name__)

@appointments_bp.route('', methods=['GET'])
@jwt_required()
def get_appointments():
    """Get all appointments for current user's patients"""
    try:
        user_id = int(get_jwt_identity())
        
        # Get all patient IDs for current user
        patients = Patient.query.filter_by(user_id=user_id).all()
        patient_ids = [p.id for p in patients]
        
        # Get appointments for these patients
        appointments = Appointment.query.filter(Appointment.patient_id.in_(patient_ids)).all()
        
        return jsonify([a.to_dict() for a in appointments]), 200
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@appointments_bp.route('', methods=['POST'])
@jwt_required()
def create_appointment():
    """Create a new appointment/booking"""
    try:
        user_id = int(get_jwt_identity())
        data = request.get_json()
        
        if not data or not data.get('patient_id') or not data.get('service_id') \
           or not data.get('appointment_date') or not data.get('appointment_time'):
            return jsonify({'error': 'Missing required fields'}), 400
        
        # Verify patient belongs to current user
        patient = Patient.query.filter_by(id=data['patient_id'], user_id=user_id).first()
        if not patient:
            return jsonify({'error': 'Patient not found'}), 404
        
        # Parse date and time
        try:
            appointment_date = datetime.strptime(data['appointment_date'], '%Y-%m-%d').date()
            appointment_time = datetime.strptime(data['appointment_time'], '%H:%M').time()
        except ValueError:
            return jsonify({'error': 'Invalid date or time format. Use YYYY-MM-DD for date and HH:MM for time'}), 400
        
        appointment = Appointment(
            patient_id=data['patient_id'],
            service_id=data['service_id'],
            appointment_date=appointment_date,
            appointment_time=appointment_time,
            status=data.get('status', 'pending'),
            notes=data.get('notes')
        )
        
        db.session.add(appointment)
        db.session.commit()
        
        return jsonify({'message': 'Appointment created', 'appointment': appointment.to_dict()}), 201
    
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@appointments_bp.route('/<int:appointment_id>', methods=['GET'])
@jwt_required()
def get_appointment(appointment_id):
    """Get appointment by ID"""
    try:
        user_id = int(get_jwt_identity())
        appointment = Appointment.query.get(appointment_id)
        
        if not appointment:
            return jsonify({'error': 'Appointment not found'}), 404
        
        # Verify appointment belongs to current user
        patient = Patient.query.filter_by(id=appointment.patient_id, user_id=user_id).first()
        if not patient:
            return jsonify({'error': 'Unauthorized'}), 403
        
        return jsonify(appointment.to_dict()), 200
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@appointments_bp.route('/<int:appointment_id>', methods=['PUT'])
@jwt_required()
def update_appointment(appointment_id):
    """Update appointment"""
    try:
        user_id = int(get_jwt_identity())
        appointment = Appointment.query.get(appointment_id)
        
        if not appointment:
            return jsonify({'error': 'Appointment not found'}), 404
        
        # Verify appointment belongs to current user
        patient = Patient.query.filter_by(id=appointment.patient_id, user_id=user_id).first()
        if not patient:
            return jsonify({'error': 'Unauthorized'}), 403
        
        data = request.get_json()
        
        # Parse date and time if provided
        if data.get('appointment_date'):
            try:
                appointment_date = datetime.strptime(data['appointment_date'], '%Y-%m-%d').date()
                appointment.appointment_date = appointment_date
            except ValueError:
                return jsonify({'error': 'Invalid date format. Use YYYY-MM-DD'}), 400
        
        if data.get('appointment_time'):
            try:
                appointment_time = datetime.strptime(data['appointment_time'], '%H:%M').time()
                appointment.appointment_time = appointment_time
            except ValueError:
                return jsonify({'error': 'Invalid time format. Use HH:MM'}), 400
        
        appointment.status = data.get('status', appointment.status)
        appointment.notes = data.get('notes', appointment.notes)
        
        db.session.commit()
        
        return jsonify({'message': 'Appointment updated', 'appointment': appointment.to_dict()}), 200
    
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@appointments_bp.route('/<int:appointment_id>', methods=['DELETE'])
@jwt_required()
def delete_appointment(appointment_id):
    """Delete appointment"""
    try:
        user_id = int(get_jwt_identity())
        appointment = Appointment.query.get(appointment_id)
        
        if not appointment:
            return jsonify({'error': 'Appointment not found'}), 404
        
        # Verify appointment belongs to current user
        patient = Patient.query.filter_by(id=appointment.patient_id, user_id=user_id).first()
        if not patient:
            return jsonify({'error': 'Unauthorized'}), 403
        
        db.session.delete(appointment)
        db.session.commit()
        
        return jsonify({'message': 'Appointment deleted'}), 200
    
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@appointments_bp.route('/patient/<int:patient_id>', methods=['GET'])
@jwt_required()
def get_patient_appointments(patient_id):
    """Get all appointments for a specific patient"""
    try:
        user_id = int(get_jwt_identity())
        
        # Verify patient belongs to current user
        patient = Patient.query.filter_by(id=patient_id, user_id=user_id).first()
        if not patient:
            return jsonify({'error': 'Patient not found'}), 404
        
        appointments = Appointment.query.filter_by(patient_id=patient_id).all()
        
        return jsonify([a.to_dict() for a in appointments]), 200
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500
