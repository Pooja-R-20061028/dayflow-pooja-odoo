"""
Email Integration
-------------------
Sends transactional emails (leave approved/rejected, attrition alert to HR, etc).
In DEMO_MODE (default), nothing is actually sent over the network — the email
is logged to the IntegrationEventLog table and printed, so the whole hackathon
demo works with zero SMTP credentials. Flip DEMO_MODE=false + fill in .env to
send real emails via smtplib.
"""
import smtplib
from email.mime.text import MIMEText

from sqlalchemy.orm import Session

from app.config import settings
from app.models import IntegrationEventLog


def send_email(db: Session, to: str, subject: str, body: str, event_type: str = "generic_email") -> bool:
    success = True
    if settings.demo_mode:
        print(f"[DEMO MODE] Would send email to {to}\nSubject: {subject}\n{body}\n")
    else:
        try:
            msg = MIMEText(body)
            msg["Subject"] = subject
            msg["From"] = settings.smtp_from
            msg["To"] = to
            with smtplib.SMTP(settings.smtp_host, settings.smtp_port) as server:
                server.starttls()
                server.login(settings.smtp_user, settings.smtp_password)
                server.sendmail(settings.smtp_from, [to], msg.as_string())
        except Exception as e:
            success = False
            body = f"{body}\n\n[ERROR: {e}]"

    db.add(IntegrationEventLog(
        channel="email", event_type=event_type, target=to,
        payload_summary=f"{subject} | {body[:200]}", success=success,
    ))
    db.commit()
    return success
