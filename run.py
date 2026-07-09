import os
from app import create_app, db
from app.models.user import User
from app.models.watch_path import WatchPath
from app.models.file_record import FileRecord
from app.models.scan_result import ScanResult, ScanEvent
from app.models.alert import Alert

app = create_app(os.getenv('FLASK_CONFIG', 'default'))


@app.shell_context_processor
def make_shell_context():
    return dict(
        db=db,
        User=User,
        WatchPath=WatchPath,
        FileRecord=FileRecord,
        ScanResult=ScanResult,
        ScanEvent=ScanEvent,
        Alert=Alert,
    )


@app.cli.command('init-db')
def init_db():
    """Initialize the database tables."""
    db.create_all()
    print('✓ Database tables created.')


if __name__ == '__main__':
    app.run(host='127.0.0.1', port=5001, debug=True)
