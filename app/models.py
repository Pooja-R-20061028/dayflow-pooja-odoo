from datetime import datetime

from sqlalchemy import (
    Column, Integer, String, Float, Date, DateTime, Boolean, ForeignKey, Text
)
from sqlalchemy.orm import relationship

from app.database import Base


class Employee(Base):
    __tablename__ = "employees"

    id = Column(Integer, primary_key=True, index=True)
    employee_code = Column(String, unique=True, index=True)
    name = Column(String, nullable=False)
    email = Column(String, unique=True, index=True)
    department = Column(String, index=True)
    role = Column(String, default="Employee")  # Employee / HR
    date_joined = Column(Date)
    base_salary = Column(Float)

    attendance_records = relationship("Attendance", back_populates="employee")
    leave_requests = relationship("LeaveRequest", back_populates="employee")


class Attendance(Base):
    __tablename__ = "attendance"

    id = Column(Integer, primary_key=True, index=True)
    employee_id = Column(Integer, ForeignKey("employees.id"))
    date = Column(Date, index=True)
    check_in = Column(DateTime, nullable=True)
    check_out = Column(DateTime, nullable=True)
    status = Column(String)  # Present / Absent / Half-day / Leave
    device_ip = Column(String, nullable=True)   # used for buddy-punching detection
    device_id = Column(String, nullable=True)

    employee = relationship("Employee", back_populates="attendance_records")


class LeaveRequest(Base):
    __tablename__ = "leave_requests"

    id = Column(Integer, primary_key=True, index=True)
    employee_id = Column(Integer, ForeignKey("employees.id"))
    leave_type = Column(String)  # Paid / Sick / Unpaid
    start_date = Column(Date)
    end_date = Column(Date)
    remarks = Column(Text, nullable=True)
    status = Column(String, default="Pending")  # Pending / Approved / Rejected
    ai_recommendation = Column(String, nullable=True)   # Approve / Reject / Review
    ai_reason = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    employee = relationship("Employee", back_populates="leave_requests")


class IntegrationEventLog(Base):
    """Audit log of every outbound integration action (email/slack/webhook/export)."""
    __tablename__ = "integration_event_log"

    id = Column(Integer, primary_key=True, index=True)
    channel = Column(String)      # email / slack / webhook / calendar / export
    event_type = Column(String)   # e.g. leave_approved, anomaly_detected
    target = Column(String)       # recipient / URL
    payload_summary = Column(Text)
    success = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)


class RegisteredWebhook(Base):
    """Other systems (Slack app, payroll tool, etc.) register here to receive events."""
    __tablename__ = "registered_webhooks"

    id = Column(Integer, primary_key=True, index=True)
    url = Column(String)
    event_types = Column(String)  # comma-separated
    active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
