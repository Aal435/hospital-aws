from flask import Blueprint, jsonify, request
from flask_jwt_extended import jwt_required, get_jwt_identity
from database import db
from models.environmental_health import EnvironmentalHealth
from sqlalchemy import func

reports_bp = Blueprint('reports', __name__)

@reports_bp.route('/environmental', methods=['GET'])
@jwt_required()
def get_environmental_report():
    """Generate environmental health report"""
    try:
        # Get latest environmental health data
        latest_data = db.session.query(
            EnvironmentalHealth.metric_name,
            func.avg(EnvironmentalHealth.metric_value).label('average_value'),
            func.max(EnvironmentalHealth.metric_value).label('max_value'),
            func.min(EnvironmentalHealth.metric_value).label('min_value'),
            EnvironmentalHealth.unit
        ).group_by(EnvironmentalHealth.metric_name, EnvironmentalHealth.unit).all()
        
        report = []
        for row in latest_data:
            report.append({
                'metric_name': row.metric_name,
                'average_value': float(row.average_value) if row.average_value else 0,
                'max_value': float(row.max_value) if row.max_value else 0,
                'min_value': float(row.min_value) if row.min_value else 0,
                'unit': row.unit
            })
        
        return jsonify({
            'message': 'Environmental health report generated',
            'report': report
        }), 200
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@reports_bp.route('/environmental/add', methods=['POST'])
@jwt_required()
def add_environmental_metric():
    """Add environmental health metric"""
    try:
        user_id = int(get_jwt_identity())
        data = request.get_json()
        
        if not data or not data.get('metric_name') or data.get('metric_value') is None:
            return jsonify({'error': 'Metric name and value required'}), 400
        
        metric = EnvironmentalHealth(
            metric_name=data['metric_name'],
            metric_value=data['metric_value'],
            unit=data.get('unit'),
            location=data.get('location')
        )
        
        db.session.add(metric)
        db.session.commit()
        
        return jsonify({'message': 'Environmental metric added', 'metric': metric.to_dict()}), 201
    
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500
