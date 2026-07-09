"""Alert dispatcher — in-app + optional email notifications."""
import logging
from typing import Optional

logger = logging.getLogger(__name__)


def send_email_alert(
    recipient: str,
    subject: str,
    body: str,
    app=None,
) -> bool:
    """
    Send an email alert.

    TODO: Wire up Flask-Mail or smtplib once MAIL_* env vars are configured.
    Currently logs the alert and returns False to indicate email was not sent.
    """
    logger.warning(
        '[EMAIL STUB] Would send to %s | Subject: %s | Body: %s',
        recipient, subject, body[:120],
    )
    return False


def dispatch_alert(
    user,
    message: str,
    severity: str = 'info',
    scan_result_id: Optional[int] = None,
) -> None:
    """
    Dispatch an in-app alert and (optionally) an email alert.

    The in-app alert is created by the scan engine; this function handles
    the email side-channel.
    """
    if user.email:
        subject = f'[SecureIntegrity] {severity.upper()} — Integrity Alert'
        send_email_alert(user.email, subject, message)
