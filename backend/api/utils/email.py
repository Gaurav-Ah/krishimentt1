import logging
from typing import Iterable, Optional, Union

from django.conf import settings
from django.core.mail import EmailMultiAlternatives

logger = logging.getLogger(__name__)


def send_transactional_email(
    *,
    to: Union[str, Iterable[str]],
    subject: str,
    html: str,
    text: str = '',
    reply_to: Optional[str] = None,
) -> bool:
    """
    Send a transactional email via Resend's HTTPS API when RESEND_API_KEY is
    configured, or fall back to Django's configured email backend otherwise.
    Returns True if accepted for delivery, False on error (never raises).
    """
    recipients = [to] if isinstance(to, str) else [addr for addr in to if addr]
    if not recipients:
        return False

    api_key = (getattr(settings, 'RESEND_API_KEY', '') or '').strip()
    from_email = (
        getattr(settings, 'RESEND_FROM_EMAIL', '') or 'KrishiMent <onboarding@resend.dev>'
    ).strip()

    if api_key:
        try:
            import resend

            resend.api_key = api_key
            payload = {
                'from': from_email,
                'to': recipients,
                'subject': subject,
                'html': html,
            }
            if reply_to:
                payload['reply_to'] = reply_to
            resend.Emails.send(payload)
            return True
        except Exception as exc:
            logger.warning(
                'Resend email delivery failed (%s): %s',
                type(exc).__name__,
                exc,
            )
            return False

    try:
        msg = EmailMultiAlternatives(
            subject=subject,
            body=text or subject,
            from_email=getattr(settings, 'DEFAULT_FROM_EMAIL', from_email),
            to=recipients,
            reply_to=[reply_to] if reply_to else None,
        )
        if html:
            msg.attach_alternative(html, 'text/html')
        msg.send(fail_silently=False)
        return True
    except Exception as exc:
        logger.warning(
            'Fallback email delivery failed (%s): %s',
            type(exc).__name__,
            exc,
        )
        return False
