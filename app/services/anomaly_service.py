"""
Attendance Anomaly Detection
-----------------------------
Two complementary detectors, both explainable (important for a hackathon demo —
judges can see exactly why something was flagged):

1. Statistical outlier detection (z-score) on check-in time per employee,
   catching days where someone checks in unusually late/early relative to
   their own normal pattern.

2. Buddy-punching detection: flags cases where two DIFFERENT employees check
   in from the SAME device/IP within a short time window on the same day —
   a classic attendance-fraud pattern in HRMS systems.
"""
from collections import defaultdict
from datetime import date, timedelta
from typing import List

import numpy as np
from sqlalchemy.orm import Session

from app.models import Attendance, Employee

BUDDY_PUNCH_WINDOW_SECONDS = 60
Z_SCORE_THRESHOLD = 2.0


def detect_late_checkin_outliers(db: Session, lookback_days: int = 60) -> List[dict]:
    since = date.today() - timedelta(days=lookback_days)
    rows = (
        db.query(Attendance)
        .filter(Attendance.date >= since, Attendance.check_in.isnot(None))
        .all()
    )

    by_employee = defaultdict(list)
    for r in rows:
        minutes = r.check_in.hour * 60 + r.check_in.minute
        by_employee[r.employee_id].append((r, minutes))

    results = []
    for emp_id, records in by_employee.items():
        minutes_arr = np.array([m for _, m in records], dtype=float)
        if len(minutes_arr) < 5:
            continue
        mean, std = minutes_arr.mean(), minutes_arr.std()
        if std == 0:
            continue
        for (record, minutes) in records:
            z = (minutes - mean) / std
            if z > Z_SCORE_THRESHOLD:
                emp = db.query(Employee).get(emp_id)
                results.append({
                    "employee_id": emp_id,
                    "name": emp.name if emp else "Unknown",
                    "date": record.date,
                    "anomaly_type": "Late check-in outlier",
                    "severity": "High" if z > 3 else "Medium",
                    "detail": f"Checked in {int(minutes - mean)} min later than their own 60-day average "
                              f"(z-score {z:.1f}).",
                })
    return results


def detect_buddy_punching(db: Session, lookback_days: int = 30) -> List[dict]:
    since = date.today() - timedelta(days=lookback_days)
    rows = (
        db.query(Attendance)
        .filter(Attendance.date >= since, Attendance.check_in.isnot(None), Attendance.device_ip.isnot(None))
        .all()
    )

    by_ip_day = defaultdict(list)
    for r in rows:
        by_ip_day[(r.device_ip, r.date)].append(r)

    results = []
    seen_pairs = set()
    for (ip, day), records in by_ip_day.items():
        if len(records) < 2:
            continue
        records.sort(key=lambda r: r.check_in)
        for i in range(len(records) - 1):
            a, b = records[i], records[i + 1]
            if a.employee_id == b.employee_id:
                continue
            delta = (b.check_in - a.check_in).total_seconds()
            if 0 <= delta <= BUDDY_PUNCH_WINDOW_SECONDS:
                pair_key = tuple(sorted([a.employee_id, b.employee_id])) + (day,)
                if pair_key in seen_pairs:
                    continue
                seen_pairs.add(pair_key)
                emp_a = db.query(Employee).get(a.employee_id)
                emp_b = db.query(Employee).get(b.employee_id)
                results.append({
                    "employee_id": a.employee_id,
                    "name": f"{emp_a.name if emp_a else a.employee_id} & {emp_b.name if emp_b else b.employee_id}",
                    "date": day,
                    "anomaly_type": "Possible buddy punching",
                    "severity": "High",
                    "detail": f"Two different employees checked in from the same device/IP ({ip}) "
                              f"within {int(delta)}s of each other.",
                })
    return results


def detect_all_anomalies(db: Session) -> List[dict]:
    anomalies = detect_late_checkin_outliers(db) + detect_buddy_punching(db)
    anomalies.sort(key=lambda a: (a["severity"] != "High", a["date"]), reverse=False)
    return anomalies
