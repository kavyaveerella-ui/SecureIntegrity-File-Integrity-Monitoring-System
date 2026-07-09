from flask import render_template, request
from flask_login import login_required, current_user
from app.reports import reports_bp
from app.models.watch_path import WatchPath
from app.models.scan_result import ScanResult, ScanEvent
from app.utils.hashing import format_size


@reports_bp.route('/')
@login_required
def list_reports():
    """Paginated list of all scan reports for the current user's paths."""
    user_path_ids = [
        p.id for p in WatchPath.query.filter_by(user_id=current_user.id).all()
    ]

    # Optional filter
    status_filter = request.args.get('status', '')
    path_filter = request.args.get('path_id', '', type=int)
    page = request.args.get('page', 1, type=int)

    query = ScanResult.query.filter(
        ScanResult.watch_path_id.in_(user_path_ids)
    ) if user_path_ids else ScanResult.query.filter_by(id=None)

    if status_filter in ('clean', 'changes_detected', 'error'):
        query = query.filter_by(status=status_filter)
    if path_filter:
        query = query.filter_by(watch_path_id=path_filter)

    pagination = query.order_by(ScanResult.scanned_at.desc()).paginate(
        page=page, per_page=20, error_out=False)

    user_paths = WatchPath.query.filter_by(user_id=current_user.id).all()

    return render_template(
        'reports/list.html',
        title='Scan Reports',
        pagination=pagination,
        scans=pagination.items,
        user_paths=user_paths,
        status_filter=status_filter,
        path_filter=path_filter,
    )


@reports_bp.route('/<int:report_id>')
@login_required
def report_detail(report_id):
    """Detailed view of a single scan result with all file events."""
    # Ensure this report belongs to the current user
    user_path_ids = [
        p.id for p in WatchPath.query.filter_by(user_id=current_user.id).all()
    ]
    scan = ScanResult.query.filter(
        ScanResult.id == report_id,
        ScanResult.watch_path_id.in_(user_path_ids),
    ).first_or_404()

    events = (
        ScanEvent.query
        .filter_by(scan_result_id=scan.id)
        .order_by(ScanEvent.event_type.asc(), ScanEvent.file_path.asc())
        .all()
    )

    return render_template(
        'reports/detail.html',
        title=f'Report #{scan.id}',
        scan=scan,
        events=events,
        format_size=format_size,
    )
