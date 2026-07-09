from flask import render_template, redirect, url_for, flash
from flask_login import login_required, current_user
from app.integrity import integrity_bp
from app.models.watch_path import WatchPath
from app.models.file_record import FileRecord
from app.utils.monitor import establish_baseline
from app.utils.hashing import format_size
from datetime import datetime


@integrity_bp.route('/baseline/<int:path_id>', methods=['GET'])
@login_required
def baseline(path_id):
    """View the current baseline file list for a watch path."""
    wp = WatchPath.query.filter_by(id=path_id, user_id=current_user.id).first_or_404()
    records = (
        FileRecord.query
        .filter_by(watch_path_id=wp.id)
        .order_by(FileRecord.file_path.asc())
        .all()
    )
    return render_template(
        'integrity/baseline.html',
        title=f'Baseline — {wp.display_name}',
        watch_path=wp,
        records=records,
        format_size=format_size,
    )


@integrity_bp.route('/baseline/<int:path_id>/establish', methods=['POST'])
@login_required
def establish(path_id):
    """Establish (or re-establish) the baseline for a watch path."""
    wp = WatchPath.query.filter_by(id=path_id, user_id=current_user.id).first_or_404()
    indexed, error = establish_baseline(wp)
    if error:
        flash(f'Baseline failed: {error}', 'danger')
    else:
        flash(
            f'✓ Baseline established for "{wp.display_name}" — {indexed} file(s) indexed.',
            'success',
        )
    return redirect(url_for('integrity.baseline', path_id=wp.id))
