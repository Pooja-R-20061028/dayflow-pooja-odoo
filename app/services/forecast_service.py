"""
Leave Demand Forecasting
-------------------------
Forecasts, per department, how many people are likely to be on leave in each
of the next 4 weeks. Uses a simple but effective approach for a hackathon:
weighted moving average of historical weekly leave headcount, with slightly
higher weight on recent weeks (captures trend without overfitting on sparse data).

This is intentionally NOT a black box — the confidence label is derived
directly from how much historical data + variance we had, so it's easy to
explain to judges.
"""
from collections import defaultdict
from datetime import date, timedelta
from typing import List

import numpy as np
from sqlalchemy.orm import Session

from app.models import LeaveRequest, Employee


def _week_start(d: date) -> date:
    return d - timedelta(days=d.weekday())


def forecast_leave_by_department(db: Session, weeks_back: int = 12, weeks_forward: int = 4) -> List[dict]:
    since = date.today() - timedelta(weeks=weeks_back)
    leaves = (
        db.query(LeaveRequest, Employee)
        .join(Employee, LeaveRequest.employee_id == Employee.id)
        .filter(LeaveRequest.status.in_(["Approved", "Pending"]))
        .filter(LeaveRequest.start_date >= since)
        .all()
    )

    # weekly headcount on leave, per department
    weekly = defaultdict(lambda: defaultdict(int))  # dept -> week_start -> headcount
    for leave, emp in leaves:
        cursor = leave.start_date
        while cursor <= leave.end_date:
            weekly[emp.department][_week_start(cursor)] += 1
            cursor += timedelta(days=1)

    today_week = _week_start(date.today())
    results = []
    for dept, week_counts in weekly.items():
        weeks_sorted = sorted(week_counts.keys())
        values = [week_counts[w] for w in weeks_sorted]
        if not values:
            continue

        n = len(values)
        weights = np.linspace(1, 2, n)  # recent weeks weighted ~2x older weeks
        weighted_avg = float(np.average(values, weights=weights))
        variance = float(np.var(values)) if n > 1 else 0.0

        if n >= 8 and variance < 2:
            confidence = "High"
        elif n >= 4:
            confidence = "Medium"
        else:
            confidence = "Low"

        for i in range(1, weeks_forward + 1):
            future_week = today_week + timedelta(weeks=i)
            # slight upward damp toward the trailing 3-week average to react to recent spikes
            trailing = float(np.mean(values[-3:])) if n >= 3 else weighted_avg
            predicted = round(0.6 * weighted_avg + 0.4 * trailing, 1)
            results.append({
                "week_start": future_week,
                "department": dept,
                "predicted_leave_headcount": predicted,
                "confidence": confidence,
            })

    results.sort(key=lambda r: (r["week_start"], r["department"]))
    return results
