"""
Outbound Webhook Dispatcher
------------------------------
Lets other systems (a Slack app, another Odoo module, a payroll tool) register
a URL + list of event types they care about. When something interesting
happens in this service (attrition alert, anomaly detected, leave conflict),
we POST a signed JSON payload to every matching registered webhook.

This is what makes the module a genuine "integration hub" rather than a
one-off script: it's a pub/sub layer other teammates' modules (or external
tools) can subscribe to without you needing to know about them in advance.
"""
import hashlib
import hmac
import json
from datetime import datetime

import requests
from sqlalchemy.orm import Session

from app.config import settings
from app.models import RegisteredWebhook, IntegrationEventLog


def _sign(payload: str) -> str:
    return hmac.new(settings.webhook_signing_secret.encode(), payload.encode(), hashlib.sha256).hexdigest()


def dispatch_event(db: Session, event_type: str, data: dict):
    payload = {
        "event_type": event_type,
        "occurred_at": datetime.utcnow().isoformat(),
        "data": data,
    }
    body = json.dumps(payload)
    signature = _sign(body)

    subscribers = db.query(RegisteredWebhook).filter(RegisteredWebhook.active == True).all()  # noqa: E712
    matched = [s for s in subscribers if event_type in (s.event_types or "").split(",")]

    for sub in matched:
        success = True
        if settings.demo_mode:
            print(f"[DEMO MODE] Would POST to {sub.url}: {body}")
        else:
            try:
                resp = requests.post(
                    sub.url, data=body,
                    headers={"Content-Type": "application/json", "X-Dayflow-Signature": signature},
                    timeout=5,
                )
                success = resp.ok
            except Exception:
                success = False

        db.add(IntegrationEventLog(
            channel="webhook", event_type=event_type, target=sub.url,
            payload_summary=body[:250], success=success,
        ))
    db.commit()
    return {"dispatched_to": len(matched)}
