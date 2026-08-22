"""
HR Chatbot
-----------
A lightweight intent-matching chatbot that answers natural-language questions
about an employee's OWN leave balance, attendance, and common HR policy FAQs —
without needing an external LLM API key, so it works fully offline in a demo.

Design note: `answer()` is structured so that swapping in a real LLM later
(e.g. calling Claude/OpenAI with the same `context` dict as grounding) is a
one-function change — see the commented `_call_llm_fallback` stub at the bottom.
"""
import re
from datetime import date, timedelta

from sqlalchemy.orm import Session

from app.models import Employee, LeaveRequest, Attendance

POLICY_FAQ = {
    "sick": "Sick leave requires a remark and is auto-flagged for HR review if it exceeds 3 consecutive days.",
    "unpaid": "Unpaid leave is deducted from salary on a per-day basis and should be requested at least 1 day in advance where possible.",
    "paid": "Paid leave accrues at a standard rate set by HR; check your profile for your current balance.",
    "notice": "Standard notice period for planned leave is at least 2 working days, except for sick leave.",
}

LEAVE_TYPES_QUOTA = {"Paid": 18, "Sick": 10, "Unpaid": None}


def _leave_balance(db: Session, employee_id: int) -> dict:
    year_start = date(date.today().year, 1, 1)
    used = {"Paid": 0, "Sick": 0, "Unpaid": 0}
    leaves = (
        db.query(LeaveRequest)
        .filter(LeaveRequest.employee_id == employee_id, LeaveRequest.status == "Approved")
        .filter(LeaveRequest.start_date >= year_start)
        .all()
    )
    for l in leaves:
        days = (l.end_date - l.start_date).days + 1
        used[l.leave_type] = used.get(l.leave_type, 0) + days

    balance = {}
    for lt, quota in LEAVE_TYPES_QUOTA.items():
        balance[lt] = {
            "used": used.get(lt, 0),
            "remaining": (quota - used.get(lt, 0)) if quota is not None else None,
        }
    return balance


def _recent_attendance_summary(db: Session, employee_id: int, days: int = 30) -> dict:
    since = date.today() - timedelta(days=days)
    rows = (
        db.query(Attendance)
        .filter(Attendance.employee_id == employee_id, Attendance.date >= since)
        .all()
    )
    total = len(rows)
    present = sum(1 for r in rows if r.status == "Present")
    absent = sum(1 for r in rows if r.status == "Absent")
    return {"total_days": total, "present": present, "absent": absent,
            "attendance_rate": round(present / total, 2) if total else 0.0}


def _classify_intent(message: str) -> str:
    m = message.lower()
    if re.search(r"leave balance|how many.*leaves?\b|leaves? left|remaining leave", m):
        return "leave_balance"
    if re.search(r"\b(attendance|present|absent|check.?in)\b", m):
        return "attendance_summary"
    if re.search(r"\bsick\b", m):
        return "policy_sick"
    if re.search(r"\bunpaid\b", m):
        return "policy_unpaid"
    if re.search(r"\bpaid leave\b", m):
        return "policy_paid"
    if re.search(r"\bnotice\b", m):
        return "policy_notice"
    if re.search(r"\b(hi|hello|hey)\b", m):
        return "greeting"
    return "unknown"


def answer(db: Session, employee_id: int, message: str) -> dict:
    employee = db.query(Employee).get(employee_id)
    intent = _classify_intent(message)

    if not employee:
        return {"reply": "I couldn't find your employee record. Please check your employee ID.", "intent": "error"}

    if intent == "greeting":
        return {"reply": f"Hi {employee.name.split()[0]}! I can help with your leave balance, "
                          f"attendance summary, or HR policy questions.", "intent": intent}

    if intent == "leave_balance":
        balance = _leave_balance(db, employee_id)
        parts = []
        for lt, info in balance.items():
            if info["remaining"] is not None:
                parts.append(f"{lt}: {info['remaining']} remaining ({info['used']} used)")
            else:
                parts.append(f"{lt}: {info['used']} taken this year")
        return {"reply": "Here's your leave balance — " + "; ".join(parts) + ".", "intent": intent}

    if intent == "attendance_summary":
        summary = _recent_attendance_summary(db, employee_id)
        return {
            "reply": f"In the last 30 days: {summary['present']} present, {summary['absent']} absent "
                     f"out of {summary['total_days']} working days logged "
                     f"({int(summary['attendance_rate'] * 100)}% attendance rate).",
            "intent": intent,
        }

    if intent.startswith("policy_"):
        key = intent.split("_")[1]
        return {"reply": POLICY_FAQ.get(key, "I don't have that policy on file yet — please check with HR."),
                "intent": intent}

    return {
        "reply": "I can help with: leave balance, attendance summary, or policy questions about "
                 "sick/unpaid/paid leave and notice periods. Try asking 'how many leaves do I have left?'",
        "intent": "unknown",
    }


# --- Optional real-LLM upgrade path (not required for the hackathon demo) ---
# def _call_llm_fallback(context: dict, message: str) -> str:
#     """
#     If intent matching misses, you can route to a real LLM using the same
#     `context` (leave balance + attendance summary) as grounding, so it can't
#     hallucinate numbers. See anthropic_api_in_artifacts pattern for the call shape.
#     """
#     raise NotImplementedError
