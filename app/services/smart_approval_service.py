"""
Smart Leave Approval Assistant
--------------------------------
Doesn't auto-approve/reject anything (HR keeps final say) — instead gives the
approver a clear recommendation + reasoning, based on:

  1. Team coverage conflict: how many other people in the SAME department are
     already on approved leave during the requested date range.
  2. Requester's own leave pattern: frequent short unpaid leaves clustered
     around weekends can indicate abuse (flag for "Review", never auto-reject).
  3. Notice period: leave requested with very little advance notice.
"""
from datetime import date, timedelta
from typing import Optional

from sqlalchemy.orm import Session

from app.models import LeaveRequest, Employee


def _overlaps(a_start, a_end, b_start, b_end) -> bool:
    return a_start <= b_end and b_start <= a_end


def evaluate_leave_request(db: Session, leave: LeaveRequest) -> dict:
    employee = db.query(Employee).get(leave.employee_id)
    if not employee:
        return {"leave_request_id": leave.id, "recommendation": "Review",
                "reason": "Employee record not found.", "conflicting_team_members_on_leave": 0}

    # 1. Team coverage conflict
    dept_colleagues = (
        db.query(Employee).filter(Employee.department == employee.department, Employee.id != employee.id).all()
    )
    colleague_ids = [c.id for c in dept_colleagues]
    conflicting = 0
    if colleague_ids:
        overlapping_leaves = (
            db.query(LeaveRequest)
            .filter(LeaveRequest.employee_id.in_(colleague_ids))
            .filter(LeaveRequest.status == "Approved")
            .all()
        )
        conflicting = sum(
            1 for ol in overlapping_leaves
            if _overlaps(leave.start_date, leave.end_date, ol.start_date, ol.end_date)
        )

    team_size = max(len(dept_colleagues) + 1, 1)
    coverage_ratio = conflicting / team_size

    # 2. Requester's pattern: short unpaid leaves near weekends, in the last 90 days
    ninety_days_ago = date.today() - timedelta(days=90)
    recent_leaves = [
        l for l in employee.leave_requests
        if l.start_date >= ninety_days_ago and l.leave_type == "Unpaid"
    ]
    weekend_adjacent = sum(
        1 for l in recent_leaves
        if l.start_date.weekday() in (0, 4) and (l.end_date - l.start_date).days <= 1
    )

    # 3. Notice period
    notice_days = (leave.start_date - leave.created_at.date()).days if leave.created_at else 999

    reasons = []
    recommendation = "Approve"

    if coverage_ratio >= 0.4:
        recommendation = "Review"
        reasons.append(
            f"{conflicting} of {team_size} people in {employee.department} are already approved "
            f"for overlapping dates — coverage risk."
        )

    if weekend_adjacent >= 2:
        recommendation = "Review"
        reasons.append(
            f"{weekend_adjacent} short unpaid leaves adjacent to weekends in the last 90 days "
            f"— possible pattern worth a conversation."
        )

    if notice_days < 1 and leave.leave_type != "Sick":
        recommendation = "Review" if recommendation == "Approve" else recommendation
        reasons.append("Requested with less than 1 day's notice for a non-sick leave.")

    if not reasons:
        reasons.append("No conflicts or concerning patterns detected — safe to approve.")

    return {
        "leave_request_id": leave.id,
        "recommendation": recommendation,
        "reason": " ".join(reasons),
        "conflicting_team_members_on_leave": conflicting,
    }
