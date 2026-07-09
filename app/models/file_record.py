from app import db
from datetime import datetime


class FileRecord(db.Model):
    """Baseline snapshot of a file at a given time."""
    __tablename__ = 'file_records'

    id = db.Column(db.Integer, primary_key=True)
    watch_path_id = db.Column(db.Integer, db.ForeignKey('watch_paths.id'),
                               nullable=False, index=True)
    file_path = db.Column(db.String(512), nullable=False)
    file_hash = db.Column(db.String(128), nullable=False)
    file_size = db.Column(db.BigInteger, nullable=True)
    last_modified = db.Column(db.Float, nullable=True)  # Unix timestamp
    baseline_at = db.Column(db.DateTime, default=datetime.utcnow)

    def __repr__(self):
        return f'<FileRecord {self.file_path}>'
