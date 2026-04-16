from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from database import db
from models.service import Service
from models.user import User

services_bp = Blueprint('services', __name__)

@services_bp.route('', methods=['GET'])
def get_services():
    """Get all available services"""
    try:
        services = Service.query.all()
        return jsonify([s.to_dict() for s in services]), 200
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@services_bp.route('', methods=['POST'])
@jwt_required()
def create_service():
    """Create a new service (admin only)"""
    try:
        user_id = int(get_jwt_identity())
        user = User.query.get(user_id)
        
        # Check if user is admin
        if user.role != 'admin':
            return jsonify({'error': 'Admin access required'}), 403
        
        data = request.get_json()
        
        if not data or not data.get('name'):
            return jsonify({'error': 'Service name is required'}), 400
        
        service = Service(
            name=data['name'],
            description=data.get('description'),
            cost=data.get('cost'),
            duration_minutes=data.get('duration_minutes')
        )
        
        db.session.add(service)
        db.session.commit()
        
        return jsonify({'message': 'Service created', 'service': service.to_dict()}), 201
    
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@services_bp.route('/<int:service_id>', methods=['GET'])
def get_service(service_id):
    """Get service by ID"""
    try:
        service = Service.query.get(service_id)
        
        if not service:
            return jsonify({'error': 'Service not found'}), 404
        
        return jsonify(service.to_dict()), 200
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@services_bp.route('/<int:service_id>', methods=['PUT'])
@jwt_required()
def update_service(service_id):
    """Update service (admin only)"""
    try:
        user_id = int(get_jwt_identity())
        user = User.query.get(user_id)
        
        if user.role != 'admin':
            return jsonify({'error': 'Admin access required'}), 403
        
        service = Service.query.get(service_id)
        
        if not service:
            return jsonify({'error': 'Service not found'}), 404
        
        data = request.get_json()
        
        service.name = data.get('name', service.name)
        service.description = data.get('description', service.description)
        service.cost = data.get('cost', service.cost)
        service.duration_minutes = data.get('duration_minutes', service.duration_minutes)
        
        db.session.commit()
        
        return jsonify({'message': 'Service updated', 'service': service.to_dict()}), 200
    
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@services_bp.route('/<int:service_id>', methods=['DELETE'])
@jwt_required()
def delete_service(service_id):
    """Delete service (admin only)"""
    try:
        user_id = int(get_jwt_identity())
        user = User.query.get(user_id)
        
        if user.role != 'admin':
            return jsonify({'error': 'Admin access required'}), 403
        
        service = Service.query.get(service_id)
        
        if not service:
            return jsonify({'error': 'Service not found'}), 404
        
        db.session.delete(service)
        db.session.commit()
        
        return jsonify({'message': 'Service deleted'}), 200
    
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500
