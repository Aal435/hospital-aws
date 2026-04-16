import os
from flask import Flask, jsonify
from flask_cors import CORS
from flask_jwt_extended import JWTManager
from dotenv import load_dotenv
from database import db

# Load environment variables
load_dotenv()

# Initialize Flask app
app = Flask(__name__)

# Configuration
app.config['SQLALCHEMY_DATABASE_URI'] = os.getenv('DATABASE_URL', 'mysql+pymysql://root:password@localhost:3306/hospital_db')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['SECRET_KEY'] = os.getenv('FLASK_SECRET_KEY', 'dev-secret-key')
app.config['JWT_SECRET_KEY'] = os.getenv('JWT_SECRET_KEY', 'jwt-secret-key')

# Initialize extensions
db.init_app(app)
jwt = JWTManager(app)
CORS(app, resources={r"/api/*": {"origins": "*"}})

# Import models (after db initialization)
from models.user import User
from models.patient import Patient
from models.service import Service
from models.appointment import Appointment
from models.medical_record import MedicalRecord
from models.medication import Medication
from models.environmental_health import EnvironmentalHealth

# Import routes
from routes.auth import auth_bp
from routes.patients import patients_bp
from routes.services import services_bp
from routes.appointments import appointments_bp
from routes.medical import medical_bp
from routes.reports import reports_bp
from routes.health import health_bp

# Register blueprints
app.register_blueprint(auth_bp, url_prefix='/api/auth')
app.register_blueprint(patients_bp, url_prefix='/api/patients')
app.register_blueprint(services_bp, url_prefix='/api/services')
app.register_blueprint(appointments_bp, url_prefix='/api/appointments')
app.register_blueprint(medical_bp, url_prefix='/api/medical')
app.register_blueprint(reports_bp, url_prefix='/api/reports')
app.register_blueprint(health_bp, url_prefix='/api')

# Error handlers
@app.errorhandler(404)
def not_found(error):
    return jsonify({'error': 'Not found'}), 404

@app.errorhandler(500)
def internal_error(error):
    db.session.rollback()
    return jsonify({'error': 'Internal server error'}), 500

if __name__ == '__main__':
    with app.app_context():
        # Tables already created in database, no need to create
        pass
    port = int(os.getenv('APP_PORT', 5000))
    app.run(host='0.0.0.0', port=port, debug=os.getenv('FLASK_DEBUG', False))
