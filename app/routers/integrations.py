from datetime import date

from fastapi import APIRouter, Depends, Response
from sqlalchemy.orm import Session

from app.database import get_db
from app.services.email_service import send_email
from app.services.slack_service import send_slack_alert
from app.services.calendar_service import create_leave_calendar_event
from app.services.export_service import build_payroll_export
from app.models import Employee

router = APIRouter(prefix="/integrations", tags=["Integrations"])


@router.post("/email/send")
def send_test_email(to: str, subject: str, body: str, db: Session = Depends(get_db)):
    success = send_email(db, to, subject, body, event_type="manual_test")
    return {"success": success}


@router.post("/slack/send")
def send_test_slack(message: str, db: Session = Depends(get_db)):
    success = send_slack_alert(db, message, event_type="manual_test")
    return {"success": success}


@router.post("/calendar/sync-leave/{employee_id}")
def sync_leave_to_calendar(employee_id: int, start: date, end: date, db: Session = Depends(get_db)):
    emp = db.query(Employee).get(employee_id)
    if not emp:
        return {"error": "employee not found"}
    result = create_leave_calendar_event(db, emp.email, start, end, title="Approved Leave")
    return result


@router.get("/export/payroll")
def export_payroll(month: int, year: int, db: Session = Depends(get_db)):
    """Downloads an .xlsx payroll-ready export for the given month/year."""
    content = build_payroll_export(db, month, year)
    return Response(
        content=content,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={"Content-Disposition": f"attachment; filename=payroll_{year}_{month:02d}.xlsx"},
    )
