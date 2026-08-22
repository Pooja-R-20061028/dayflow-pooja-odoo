from datetime import date, datetime
from typing import Optional, List

from pydantic import BaseModel


class EmployeeOut(BaseModel):
    id: int
    employee_code: str
    name: str
    department: str
    role: str

    class Config:
        from_attributes = True


class AttritionRiskOut(BaseModel):
    employee_id: int
    name: str
    department: str
    risk_score: float          # 0.0 - 1.0
    risk_band: str             # Low / Medium / High
    top_factors: List[str]


class AnomalyOut(BaseModel):
    employee_id: int
    name: str
    date: date
    anomaly_type: str
    severity: str               # Low / Medium / High
    detail: str


class ForecastPointOut(BaseModel):
    week_start: date
    department: str
    predicted_leave_headcount: float
    confidence: str


class LeaveRequestIn(BaseModel):
    employee_id: int
    leave_type: str
    start_date: date
    end_date: date
    remarks: Optional[str] = None


class SmartApprovalOut(BaseModel):
    leave_request_id: int
    recommendation: str        # Approve / Reject / Review
    reason: str
    conflicting_team_members_on_leave: int


class ChatRequest(BaseModel):
    employee_id: int
    message: str


class ChatResponse(BaseModel):
    reply: str
    intent: str


class WebhookRegisterIn(BaseModel):
    url: str
    event_types: List[str]


class HRMSEventIn(BaseModel):
    """Inbound event contract from the core HRMS modules (attendance/leave)."""
    event_type: str            # attendance.checked_in / leave.requested / leave.status_changed
    employee_id: int
    data: dict
    occurred_at: Optional[datetime] = None
