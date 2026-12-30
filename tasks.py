import time
import logging

logger = logging.getLogger(__name__)

def send_welcome_email(email: str):
    try:
        logger.info(f"Sending email to {email}")

        time.sleep(5)

        raise Exception("Email server unavailable")

        logger.info(f"Email sent successfully to {email}")

    except Exception:
        logger.exception(
            f"Failed to send welcome email to {email}"
        )