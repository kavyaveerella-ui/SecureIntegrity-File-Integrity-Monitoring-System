from flask import render_template, jsonify, request
from flask_login import login_required, current_user
from app.dashboard import dashboard_bp
from app.models.watch_path import WatchPath
from app.models.scan_result import ScanResult
from app.models.alert import Alert
from app import db
from datetime import datetime, timedelta


@dashboard_bp.route('/')
@login_required
def index():
    user_id = current_user.id

    # Watch path stats
    total_paths = WatchPath.query.filter_by(user_id=user_id, is_active=True).count()
    paths_with_baseline = WatchPath.query.filter_by(
        user_id=user_id, is_active=True, has_baseline=True).count()

    # Get all scan results for this user's paths
    user_path_ids = [
        p.id for p in WatchPath.query.filter_by(user_id=user_id).all()
    ]
    total_scans = ScanResult.query.filter(
        ScanResult.watch_path_id.in_(user_path_ids)).count() if user_path_ids else 0

    unread_alerts = Alert.query.filter_by(user_id=user_id, is_read=False).count()
    total_alerts = Alert.query.filter_by(user_id=user_id).count()

    # Recent alerts (last 10)
    recent_alerts = (
        Alert.query
        .filter_by(user_id=user_id)
        .order_by(Alert.created_at.desc())
        .limit(10)
        .all()
    )

    # Recent scans (last 8)
    recent_scans = (
        ScanResult.query
        .filter(ScanResult.watch_path_id.in_(user_path_ids))
        .order_by(ScanResult.scanned_at.desc())
        .limit(8)
        .all()
    ) if user_path_ids else []

    # Chart data: last 14 days of scans grouped by day
    since = datetime.utcnow() - timedelta(days=14)
    chart_scans = (
        ScanResult.query
        .filter(
            ScanResult.watch_path_id.in_(user_path_ids),
            ScanResult.scanned_at >= since,
        )
        .order_by(ScanResult.scanned_at.asc())
        .all()
    ) if user_path_ids else []

    # Aggregate by date
    from collections import defaultdict
    day_data = defaultdict(lambda: {'modified': 0, 'deleted': 0, 'added': 0})
    for sr in chart_scans:
        day = sr.scanned_at.strftime('%b %d')
        day_data[day]['modified'] += sr.modified_count
        day_data[day]['deleted'] += sr.deleted_count
        day_data[day]['added'] += sr.added_count

    chart_labels = list(day_data.keys())
    chart_modified = [day_data[d]['modified'] for d in chart_labels]
    chart_deleted = [day_data[d]['deleted'] for d in chart_labels]
    chart_added = [day_data[d]['added'] for d in chart_labels]

    # Donut: clean vs changes_detected scans
    clean_scans = sum(1 for s in chart_scans if s.status == 'clean')
    changed_scans = sum(1 for s in chart_scans if s.status == 'changes_detected')

    return render_template(
        'dashboard/index.html',
        title='Dashboard',
        total_paths=total_paths,
        paths_with_baseline=paths_with_baseline,
        total_scans=total_scans,
        unread_alerts=unread_alerts,
        total_alerts=total_alerts,
        recent_alerts=recent_alerts,
        recent_scans=recent_scans,
        chart_labels=chart_labels,
        chart_modified=chart_modified,
        chart_deleted=chart_deleted,
        chart_added=chart_added,
        clean_scans=clean_scans,
        changed_scans=changed_scans,
    )
