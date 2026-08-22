"""
Slack Integration
-------------------
Posts alerts (attrition risk, anomaly detected, leave conflicts) to a Slack
channel via an Incoming Webhook. In DEMO_MODE, the payload is logged instead
of actually POSTed, so the demo works without a real Slack workspace.
"""
import requests
from sqlalchemy.orm import Session

from app.config import settings
from app.models import IntegrationEventLog


def send_slack_alert(db: Session, message: str, event_type: str = "generic_alert") -> bool:
    success = True
    if settings.demo_mode or not settings.slack_webhook_url:
        print(f"[DEMO MODE] Would post to Slack: {message}")
    else:
        try:
            resp = requests.post(settings.slack_webhook_url, json={"text": message}, timeout=5)
            success = resp.status_code == 200
        except Exception as e:
            success = False
            message = f"{message}\n[ERROR: {e}]"

    db.add(IntegrationEventLog(
        channel="slack", event_type=event_type, target=settings.slack_webhook_url or "demo",
        payload_summary=message[:250], success=success,
    ))
    db.commit()
    return success
