import os
from flask import render_template, redirect, url_for, flash, request, jsonify
from flask_login import login_required, current_user
from app.monitor import monitor_bp
from app.models.watch_path import WatchPath
from app.models.alert import Alert
from app.utils.monitor import run_scan
from app import db


@monitor_bp.route('/paths')
@login_required
def paths():
    """List all watched paths for the current user."""
    watch_paths = (
        WatchPath.query
        .filter_by(user_id=current_user.id)
        .order_by(WatchPath.created_at.desc())
        .all()
    )
    return render_template('monitor/paths.html', title='Watch Paths',
                           watch_paths=watch_paths)


@monitor_bp.route('/paths/add', methods=['POST'])
@login_required
def add_path():
    """Add a new watch path."""
    path = request.form.get('path', '').strip()
    label = request.form.get('label', '').strip()
    algorithm = request.form.get('algorithm', 'sha256')
    interval = request.form.get('scan_interval', '60')

    if not path:
        flash('Path is required.', 'danger')
        return redirect(url_for('monitor.paths'))

    if not os.path.exists(path):
        flash(f'Path does not exist on this system: {path}', 'danger')
        return redirect(url_for('monitor.paths'))

    # Prevent duplicate paths per user
    existing = WatchPath.query.filter_by(
        user_id=current_user.id, path=path).first()
    if existing:
        flash('This path is already being monitored.', 'warning')
        return redirect(url_for('monitor.paths'))

    try:
        interval_int = max(1, int(interval))
    except ValueError:
        interval_int = 60

    wp = WatchPath(
        user_id=current_user.id,
        path=path,
        label=label or None,
        algorithm=algorithm if algorithm in ('sha256', 'md5', 'sha1') else 'sha256',
        scan_interval_minutes=interval_int,
    )
    db.session.add(wp)
    db.session.commit()
    flash(f'Watch path "{wp.display_name}" added. Establish a baseline to start monitoring.', 'success')
    return redirect(url_for('monitor.paths'))


@monitor_bp.route('/paths/<int:path_id>/delete', methods=['POST'])
@login_required
def delete_path(path_id):
    """Remove a watch path and all its data."""
    wp = WatchPath.query.filter_by(id=path_id, user_id=current_user.id).first_or_404()
    name = wp.display_name
    db.session.delete(wp)
    db.session.commit()
    flash(f'Watch path "{name}" removed.', 'info')
    return redirect(url_for('monitor.paths'))


@monitor_bp.route('/paths/<int:path_id>/scan', methods=['POST'])
@login_required
def scan_path(path_id):
    """Run a manual integrity scan on a watch path."""
    wp = WatchPath.query.filter_by(id=path_id, user_id=current_user.id).first_or_404()

    if not wp.has_baseline:
        flash('Establish a baseline first before running a scan.', 'warning')
        return redirect(url_for('monitor.paths'))

    result = run_scan(wp, current_user.id)

    if result.status == 'error':
        flash(f'Scan failed: {result.error_message}', 'danger')
    elif result.status == 'clean':
        flash(f'✓ Scan complete — no changes detected in "{wp.display_name}".', 'success')
    else:
        flash(
            f'⚠ Scan complete — {result.total_changes} change(s) detected in "{wp.display_name}". '
            f'Check the Reports page for details.',
            'warning',
        )
    return redirect(url_for('monitor.paths'))


@monitor_bp.route('/paths/<int:path_id>/toggle', methods=['POST'])
@login_required
def toggle_path(path_id):
    """Enable or disable monitoring for a watch path."""
    wp = WatchPath.query.filter_by(id=path_id, user_id=current_user.id).first_or_404()
    wp.is_active = not wp.is_active
    db.session.commit()
    status = 'enabled' if wp.is_active else 'disabled'
    flash(f'Watch path {status}.', 'info')
    return redirect(url_for('monitor.paths'))


@monitor_bp.route('/alerts/mark-read', methods=['POST'])
@login_required
def mark_alerts_read():
    """Mark all alerts as read (AJAX-friendly)."""
    Alert.query.filter_by(user_id=current_user.id, is_read=False).update({'is_read': True})
    db.session.commit()
    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        return jsonify({'status': 'ok'})
    flash('All alerts marked as read.', 'info')
    return redirect(url_for('dashboard.index'))
