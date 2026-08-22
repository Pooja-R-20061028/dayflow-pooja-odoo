from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import LeaveRequest
from app.schemas import LeaveRequestIn
from app.services.smart_approval_service import evaluate_leave_request
from app.services.webhook_dispatcher import dispatch_event

router = APIRouter(prefix="/ai/smart-approval", tags=["AI - Smart Leave Approval"])


@router.post("/evaluate")
def create_and_evaluate_leave(leave_in: LeaveRequestIn, db: Session = Depends(get_db)):
    """
    Create a leave request AND immediately return an AI recommendation for it.
    In production this is called right after the core HRMS Leave module creates
    the request (or this service creates it directly, per your integration choice).
    """
    leave = LeaveRequest(**leave_in.model_dump())
    db.add(leave)
    db.commit()
    db.refresh(leave)

    result = evaluate_leave_request(db, leave)
    leave.ai_recommendation = result["recommendation"]
    leave.ai_reason = result["reason"]
    db.commit()

    if result["recommendation"] == "Review":
        dispatch_event(db, "leave.needs_review", {
            "leave_request_id": leave.id, "employee_id": leave.employee_id, "reason": result["reason"],
        })

    return result


@router.get("/evaluate/{leave_request_id}")
def evaluate_existing(leave_request_id: int, db: Session = Depends(get_db)):
    leave = db.query(LeaveRequest).get(leave_request_id)
    if not leave:
        raise HTTPException(404, "Leave request not found")
    return evaluate_leave_request(db, leave)
