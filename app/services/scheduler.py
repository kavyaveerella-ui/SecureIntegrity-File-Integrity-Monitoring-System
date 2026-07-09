"""
APScheduler-based background service for automatic periodic scans.

Usage:
    from app.services.scheduler import init_scheduler
    scheduler = init_scheduler(app)
    scheduler.start()

The scheduler runs a job every minute that checks each active WatchPath
to see if it is due for a scan (based on scan_interval_minutes).
"""
import logging
from datetime import datetime, timedelta

logger = logging.getLogger(__name__)

_scheduler = None


def init_scheduler(app):
    """Initialise and return the APScheduler BackgroundScheduler."""
    try:
        from apscheduler.schedulers.background import BackgroundScheduler
        from apscheduler.triggers.interval import IntervalTrigger
    except ImportError:
        logger.warning('APScheduler not installed — background scans disabled.')
        return None

    scheduler = BackgroundScheduler(timezone='UTC')

    def _check_due_scans():
        """Called every minute by APScheduler."""
        with app.app_context():
            from app.models.watch_path import WatchPath
            from app.utils.monitor import run_scan

            now = datetime.utcnow()
            paths = WatchPath.query.filter_by(is_active=True, has_baseline=True).all()
            for wp in paths:
                due_after = timedelta(minutes=wp.scan_interval_minutes)
                last = wp.last_scanned_at or datetime.min
                if now - last >= due_after:
                    logger.info('Scheduled scan: %s', wp.display_name)
                    try:
                        run_scan(wp, wp.user_id)
                    except Exception as exc:
                        logger.error('Scheduled scan failed for %s: %s', wp.path, exc)

    scheduler.add_job(
        _check_due_scans,
        trigger=IntervalTrigger(minutes=1),
        id='check_due_scans',
        replace_existing=True,
    )

    global _scheduler
    _scheduler = scheduler
    return scheduler
