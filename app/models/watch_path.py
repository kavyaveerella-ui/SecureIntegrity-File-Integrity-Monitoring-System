from app import db
from datetime import datetime


class WatchPath(db.Model):
    __tablename__ = 'watch_paths'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, index=True)
    path = db.Column(db.String(512), nullable=False)
    label = db.Column(db.String(128), nullable=True)
    algorithm = db.Column(db.String(16), default='sha256')  # sha256 | md5 | sha1
    is_active = db.Column(db.Boolean, default=True)
    scan_interval_minutes = db.Column(db.Integer, default=60)
    has_baseline = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    last_scanned_at = db.Column(db.DateTime, nullable=True)

    # Relationships
    file_records = db.relationship('FileRecord', backref='watch_path', lazy='dynamic',
                                   cascade='all, delete-orphan')
    scan_results = db.relationship('ScanResult', backref='watch_path', lazy='dynamic',
                                   cascade='all, delete-orphan')

    @property
    def display_name(self) -> str:
        return self.label if self.label else self.path

    @property
    def file_count(self) -> int:
        return self.file_records.count()

    @property
    def scan_count(self) -> int:
        return self.scan_results.count()

    def __repr__(self):
        return f'<WatchPath {self.display_name}>'
