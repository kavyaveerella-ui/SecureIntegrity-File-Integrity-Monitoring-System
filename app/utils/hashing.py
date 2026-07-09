"""Cryptographic hashing utilities for file integrity checks."""
import hashlib
import os
import stat
from typing import Optional, Dict


SUPPORTED_ALGORITHMS = ('sha256', 'md5', 'sha1')


def compute_hash(file_path: str, algorithm: str = 'sha256') -> Optional[str]:
    """
    Compute the hash of a file using the given algorithm.

    Returns hex digest string, or None if the file cannot be read.
    Uses a 64 KB read buffer to handle large files efficiently.
    """
    if algorithm not in SUPPORTED_ALGORITHMS:
        algorithm = 'sha256'

    try:
        h = hashlib.new(algorithm)
        with open(file_path, 'rb') as fh:
            for chunk in iter(lambda: fh.read(65_536), b''):
                h.update(chunk)
        return h.hexdigest()
    except (IOError, OSError, PermissionError):
        return None


def get_file_info(file_path: str) -> Optional[Dict]:
    """
    Return a dict with 'size' (bytes) and 'last_modified' (float Unix ts).

    Returns None if the file is inaccessible.
    """
    try:
        st = os.stat(file_path)
        return {
            'size': st.st_size,
            'last_modified': st.st_mtime,
        }
    except (IOError, OSError, PermissionError):
        return None


def format_size(size_bytes: Optional[int]) -> str:
    """Return a human-readable file size string."""
    if size_bytes is None:
        return 'N/A'
    for unit in ('B', 'KB', 'MB', 'GB', 'TB'):
        if abs(size_bytes) < 1024.0:
            return f'{size_bytes:.1f} {unit}'
        size_bytes /= 1024.0
    return f'{size_bytes:.1f} PB'
