"""Core scan engine — establishes baselines and runs integrity scans."""
import os
from datetime import datetime
from typing import Tuple

from app import db
from app.utils.hashing import compute_hash, get_file_info
from app.models.file_record import FileRecord
from app.models.scan_result import ScanResult, ScanEvent
from app.models.alert import Alert


def _collect_files(path: str) -> list:
    """Return a list of all file paths under *path* (file or directory)."""
    if os.path.isfile(path):
        return [path]
    if os.path.isdir(path):
        results = []
        for root, _dirs, files in os.walk(path):
            for name in files:
                results.append(os.path.join(root, name))
        return results
    return []


def establish_baseline(watch_path) -> Tuple[int, str]:
    """
    Create (or overwrite) the baseline for *watch_path*.

    Returns (files_indexed, error_message).  error_message is '' on success.
    """
    if not os.path.exists(watch_path.path):
        return 0, f"Path does not exist: {watch_path.path}"

    # Clear existing baseline
    FileRecord.query.filter_by(watch_path_id=watch_path.id).delete()

    files = _collect_files(watch_path.path)
    indexed = 0
    for file_path in files:
        file_hash = compute_hash(file_path, watch_path.algorithm)
        info = get_file_info(file_path)
        if file_hash is None or info is None:
            continue
        record = FileRecord(
            watch_path_id=watch_path.id,
            file_path=file_path,
            file_hash=file_hash,
            file_size=info['size'],
            last_modified=info['last_modified'],
            baseline_at=datetime.utcnow(),
        )
        db.session.add(record)
        indexed += 1

    watch_path.has_baseline = True
    db.session.commit()
    return indexed, ''


def run_scan(watch_path, user_id: int) -> ScanResult:
    """
    Scan *watch_path* against its baseline and persist results.

    Returns the ScanResult object.
    """
    if not os.path.exists(watch_path.path):
        result = ScanResult(
            watch_path_id=watch_path.id,
            scanned_at=datetime.utcnow(),
            status='error',
            error_message=f"Path not found: {watch_path.path}",
        )
        db.session.add(result)
        db.session.commit()
        return result

    # Build baseline lookup
    baseline_map = {
        r.file_path: r
        for r in FileRecord.query.filter_by(watch_path_id=watch_path.id).all()
    }

    # Current state
    current_files = set(_collect_files(watch_path.path))

    events = []
    modified = deleted = added = 0

    # Check existing baseline entries
    for file_path, record in baseline_map.items():
        if file_path not in current_files:
            events.append(('DELETED', file_path, record.file_hash, None,
                           record.file_size, None))
            deleted += 1
        else:
            current_hash = compute_hash(file_path, watch_path.algorithm)
            info = get_file_info(file_path)
            if current_hash and current_hash != record.file_hash:
                events.append(('MODIFIED', file_path, record.file_hash, current_hash,
                               record.file_size, info['size'] if info else None))
                modified += 1

    # New files not in baseline
    for file_path in current_files:
        if file_path not in baseline_map:
            current_hash = compute_hash(file_path, watch_path.algorithm)
            info = get_file_info(file_path)
            events.append(('ADDED', file_path, None, current_hash,
                           None, info['size'] if info else None))
            added += 1

    status = 'clean' if not events else 'changes_detected'

    scan_result = ScanResult(
        watch_path_id=watch_path.id,
        scanned_at=datetime.utcnow(),
        total_files=len(current_files),
        modified_count=modified,
        deleted_count=deleted,
        added_count=added,
        status=status,
    )
    db.session.add(scan_result)
    db.session.flush()  # get scan_result.id

    for event_type, fp, old_h, new_h, old_s, new_s in events:
        db.session.add(ScanEvent(
            scan_result_id=scan_result.id,
            file_path=fp,
            event_type=event_type,
            old_hash=old_h,
            new_hash=new_h,
            old_size=old_s,
            new_size=new_s,
        ))

    # Generate alert if changes found
    if events:
        if deleted > 0:
            severity = 'critical'
        elif modified > 0:
            severity = 'warning'
        else:
            severity = 'info'

        message = (
            f"Scan on '{watch_path.display_name}': "
            f"{modified} modified · {deleted} deleted · {added} added"
        )
        db.session.add(Alert(
            user_id=user_id,
            scan_result_id=scan_result.id,
            message=message,
            severity=severity,
            is_read=False,
        ))

    watch_path.last_scanned_at = datetime.utcnow()
    db.session.commit()
    return scan_result
