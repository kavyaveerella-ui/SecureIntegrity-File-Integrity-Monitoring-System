from app import db
from datetime import datetime


class Alert(db.Model):
    """In-app notification generated when a scan detects changes."""
    __tablename__ = 'alerts'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, index=True)
    scan_result_id = db.Column(db.Integer, db.ForeignKey('scan_results.id'), nullable=True)
    message = db.Column(db.Text, nullable=False)
    # 'info' | 'warning' | 'critical'
    severity = db.Column(db.String(16), default='info')
    is_read = db.Column(db.Boolean, default=False, index=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, index=True)

    def __repr__(self):
        return f'<Alert [{self.severity}] {self.message[:40]}>'
