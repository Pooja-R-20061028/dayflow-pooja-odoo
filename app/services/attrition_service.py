"""
Attrition Risk Scoring
-----------------------
Trains a small, explainable logistic regression model in-memory at startup on
features derived from each employee's last 90 days of attendance + leave data:

  - absence_rate        : % of working days absent in the last 30 days
  - absence_trend       : absence rate (last 30d) - absence rate (30-60d ago) -> is it getting worse?
  - unpaid_leave_ratio  : unpaid leaves / total leaves
  - avg_late_minutes    : average minutes late on check-in
  - tenure_days         : days since joining (very new or very long tenure can both matter)

Since we don't have real historical "did they quit" labels in a hackathon demo,
we bootstrap weak-supervision labels: an employee is treated as a positive
("at risk") example if their absence_trend and unpaid_leave_ratio are both high.
This keeps the *pipeline* fully real (train/predict/explain) while being honest
that the training signal is heuristic in this demo — in production this trains
on actual historical resignations from the core HRMS.
"""
from dataclasses import dataclass
from datetime import date, timedelta
from typing import List

import numpy as np
from sklearn.linear_model import LogisticRegression
from sqlalchemy.orm import Session

from app.models import Employee, Attendance, LeaveRequest


FEATURE_NAMES = ["absence_rate", "absence_trend", "unpaid_leave_ratio", "avg_late_minutes", "tenure_days"]


@dataclass
class EmployeeFeatures:
    employee_id: int
    name: str
    department: str
    vector: np.ndarray


def _compute_features(db: Session, emp: Employee) -> EmployeeFeatures:
    today = date.today()
    last_30_start = today - timedelta(days=30)
    prev_30_start = today - timedelta(days=60)

    recent = [a for a in emp.attendance_records if a.date >= last_30_start]
    prior = [a for a in emp.attendance_records if prev_30_start <= a.date < last_30_start]

    def absence_rate(rows):
        if not rows:
            return 0.0
        absent = sum(1 for r in rows if r.status == "Absent")
        return absent / len(rows)

    recent_rate = absence_rate(recent)
    prior_rate = absence_rate(prior)
    absence_trend = recent_rate - prior_rate

    late_minutes = []
    for r in recent:
        if r.check_in:
            scheduled = r.check_in.replace(hour=9, minute=0, second=0, microsecond=0)
            delta = (r.check_in - scheduled).total_seconds() / 60
            late_minutes.append(max(0, delta))
    avg_late = float(np.mean(late_minutes)) if late_minutes else 0.0

    leaves = emp.leave_requests
    unpaid = sum(1 for l in leaves if l.leave_type == "Unpaid")
    unpaid_ratio = unpaid / len(leaves) if leaves else 0.0

    tenure_days = (today - emp.date_joined).days if emp.date_joined else 0

    vec = np.array([recent_rate, absence_trend, unpaid_ratio, avg_late, tenure_days], dtype=float)
    return EmployeeFeatures(emp.id, emp.name, emp.department, vec)


def _weak_label(vec: np.ndarray) -> int:
    absence_rate, absence_trend, unpaid_ratio, avg_late, tenure_days = vec
    score = (absence_trend > 0.10) + (unpaid_ratio > 0.35) + (absence_rate > 0.15) + (avg_late > 20)
    return 1 if score >= 2 else 0


class AttritionModel:
    def __init__(self):
        self.model = LogisticRegression(max_iter=1000)
        self.fitted = False

    def train(self, db: Session):
        employees = db.query(Employee).all()
        feats = [_compute_features(db, e) for e in employees]
        if len(feats) < 5:
            self.fitted = False
            return

        X = np.vstack([f.vector for f in feats])
        # normalize tenure_days down to a comparable scale
        X[:, 4] = X[:, 4] / 365.0
        y = np.array([_weak_label(f.vector) for f in feats])

        if len(set(y.tolist())) < 2:
            # Guard: logistic regression needs both classes present
            y[0] = 1 - y[0]

        self.model.fit(X, y)
        self.fitted = True

    def predict_all(self, db: Session) -> List[dict]:
        employees = db.query(Employee).all()
        feats = [_compute_features(db, e) for e in employees]
        results = []
        for f in feats:
            x = f.vector.copy()
            x[4] = x[4] / 365.0
            if self.fitted:
                proba = float(self.model.predict_proba(x.reshape(1, -1))[0][1])
            else:
                proba = float(_weak_label(f.vector))  # fallback before training

            band = "High" if proba >= 0.66 else "Medium" if proba >= 0.33 else "Low"

            factors = []
            if f.vector[1] > 0.08:
                factors.append("Rising absenteeism over the last 30 days")
            if f.vector[2] > 0.3:
                factors.append("High proportion of unpaid leave")
            if f.vector[0] > 0.12:
                factors.append("Above-average absence rate")
            if f.vector[3] > 20:
                factors.append("Frequent late check-ins")
            if not factors:
                factors.append("No strong risk signals detected")

            results.append({
                "employee_id": f.employee_id,
                "name": f.name,
                "department": f.department,
                "risk_score": round(proba, 3),
                "risk_band": band,
                "top_factors": factors[:3],
            })
        results.sort(key=lambda r: r["risk_score"], reverse=True)
        return results


# Single shared instance (trained once at app startup, in app/main.py)
attrition_model = AttritionModel()
