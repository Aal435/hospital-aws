from database import db
from datetime import datetime

class EnvironmentalHealth(db.Model):
    __tablename__ = 'environmental_health'
    
    id = db.Column(db.Integer, primary_key=True)
    metric_name = db.Column(db.String(100), nullable=False)
    metric_value = db.Column(db.DECIMAL(10, 2), nullable=False)
    unit = db.Column(db.String(50))
    location = db.Column(db.String(255))
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'metric_name': self.metric_name,
            'metric_value': float(self.metric_value),
            'unit': self.unit,
            'location': self.location,
            'timestamp': self.timestamp.isoformat(),
            'created_at': self.created_at.isoformat()
        }
