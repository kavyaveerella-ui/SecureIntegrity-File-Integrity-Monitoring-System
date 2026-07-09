from app import db
from datetime import datetime


class ScanResult(db.Model):
    """Summary of a single scan run on a WatchPath."""
    __tablename__ = 'scan_results'

    id = db.Column(db.Integer, primary_key=True)
    watch_path_id = db.Column(db.Integer, db.ForeignKey('watch_paths.id'),
                               nullable=False, index=True)
    scanned_at = db.Column(db.DateTime, default=datetime.utcnow, index=True)
    total_files = db.Column(db.Integer, default=0)
    modified_count = db.Column(db.Integer, default=0)
    deleted_count = db.Column(db.Integer, default=0)
    added_count = db.Column(db.Integer, default=0)
    # 'clean' | 'changes_detected' | 'error'
    status = db.Column(db.String(32), default='clean')
    error_message = db.Column(db.Text, nullable=True)

    # Relationships
    events = db.relationship('ScanEvent', backref='scan_result', lazy='dynamic',
                              cascade='all, delete-orphan')
    alerts = db.relationship('Alert', backref='scan_result', lazy='dynamic')

    @property
    def total_changes(self) -> int:
        return self.modified_count + self.deleted_count + self.added_count

    def __repr__(self):
        return f'<ScanResult #{self.id} {self.status}>'


class ScanEvent(db.Model):
    """Individual file-level change event within a scan."""
    __tablename__ = 'scan_events'

    id = db.Column(db.Integer, primary_key=True)
    scan_result_id = db.Column(db.Integer, db.ForeignKey('scan_results.id'),
                                nullable=False, index=True)
    file_path = db.Column(db.String(512), nullable=False)
    # 'MODIFIED' | 'DELETED' | 'ADDED'
    event_type = db.Column(db.String(16), nullable=False)
    old_hash = db.Column(db.String(128), nullable=True)
    new_hash = db.Column(db.String(128), nullable=True)
    old_size = db.Column(db.BigInteger, nullable=True)
    new_size = db.Column(db.BigInteger, nullable=True)

    def __repr__(self):
        return f'<ScanEvent {self.event_type} {self.file_path}>'
