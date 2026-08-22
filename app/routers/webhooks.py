from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import RegisteredWebhook
from app.schemas import WebhookRegisterIn, HRMSEventIn
from app.services.webhook_dispatcher import dispatch_event

router = APIRouter(prefix="/webhooks", tags=["Webhooks & External Integration"])


@router.post("/register")
def register_webhook(sub: WebhookRegisterIn, db: Session = Depends(get_db)):
    """Other systems (Slack app, payroll tool, other Odoo modules) call this
    to subscribe to Dayflow events, e.g. event_types=['leave.needs_review', 'anomaly.detected']"""
    row = RegisteredWebhook(url=sub.url, event_types=",".join(sub.event_types))
    db.add(row)
    db.commit()
    db.refresh(row)
    return {"id": row.id, "status": "registered"}


@router.post("/hrms-event")
def receive_hrms_event(event: HRMSEventIn, db: Session = Depends(get_db)):
    """
    Inbound integration point: the CORE HRMS (your teammates' Auth/Attendance/
    Leave modules) POSTs here whenever something happens, e.g.:
      { "event_type": "attendance.checked_in", "employee_id": 12, "data": {...} }
    This lets the AI layer react in near-real-time without polling the DB,
    and re-broadcasts to any external subscribers via the dispatcher.
    """
    dispatch_event(db, event.event_type, {"employee_id": event.employee_id, **event.data})
    return {"status": "received", "event_type": event.event_type}
