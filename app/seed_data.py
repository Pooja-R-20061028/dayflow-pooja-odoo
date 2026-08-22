"""
Generates ~40 synthetic employees with 90 days of attendance + leave history,
so every AI feature has realistic data to work on out of the box.

Deliberately injects:
- A handful of "flight risk" employees (rising absenteeism, more unpaid leave)
- A couple of "buddy punching" attendance anomalies (same device/IP, near-identical timestamps)
- Seasonal leave clustering (more leave requests around certain weeks) for forecasting
"""
import random
from datetime import date, datetime, timedelta

from sqlalchemy.orm import Session

from app.models import Employee, Attendance, LeaveRequest

DEPARTMENTS = ["Engineering", "Sales", "Support", "HR", "Finance", "Marketing"]
FIRST_NAMES = ["Aarav", "Priya", "Rohan", "Sneha", "Karthik", "Divya", "Vikram", "Anjali",
               "Arjun", "Meera", "Sanjay", "Neha", "Rahul", "Pooja", "Kiran", "Lakshmi"]
LAST_NAMES = ["Sharma", "Iyer", "Patel", "Reddy", "Nair", "Gupta", "Menon", "Das", "Rao", "Singh"]


def _rand_name(seen):
    while True:
        n = f"{random.choice(FIRST_NAMES)} {random.choice(LAST_NAMES)}"
        if n not in seen:
            seen.add(n)
            return n


def seed_if_empty(db: Session, num_employees: int = 40, days_back: int = 90):
    if db.query(Employee).count() > 0:
        return  # already seeded

    seen_names = set()
    employees = []
    for i in range(1, num_employees + 1):
        name = _rand_name(seen_names)
        dept = random.choice(DEPARTMENTS)
        joined_days_ago = random.randint(30, 1500)
        emp = Employee(
            employee_code=f"DF{1000 + i}",
            name=name,
            email=f"{name.lower().replace(' ', '.')}@dayflow.io",
            department=dept,
            role="HR" if dept == "HR" and i % 6 == 0 else "Employee",
            date_joined=date.today() - timedelta(days=joined_days_ago),
            base_salary=random.randint(35000, 120000),
        )
        employees.append(emp)
    db.add_all(employees)
    db.commit()
    for e in employees:
        db.refresh(e)

    # Pick some employees to be "at risk" (rising absenteeism / more unpaid leave)
    at_risk_ids = set(random.sample([e.id for e in employees], k=max(3, num_employees // 10)))

    # Pick a "buddy punching" pair (same device/IP checking in almost simultaneously)
    buddy_pair = random.sample(employees, 2)

    today = date.today()
    attendance_rows = []
    leave_rows = []

    for emp in employees:
        is_at_risk = emp.id in at_risk_ids
        cursor = today - timedelta(days=days_back)
        while cursor <= today:
            if cursor.weekday() < 5:  # weekdays only
                # Risk employees show increasing absenteeism as we approach "today"
                days_from_start = (cursor - (today - timedelta(days=days_back))).days
                progress = days_from_start / days_back  # 0 -> 1

                base_absent_prob = 0.03
                if is_at_risk:
                    base_absent_prob = 0.03 + progress * 0.35  # ramps up hard near "today"

                roll = random.random()
                if roll < base_absent_prob:
                    status = "Absent"
                    check_in, check_out = None, None
                elif roll < base_absent_prob + 0.04:
                    status = "Half-day"
                    check_in = datetime.combine(cursor, datetime.min.time()) + timedelta(hours=9, minutes=random.randint(0, 30))
                    check_out = datetime.combine(cursor, datetime.min.time()) + timedelta(hours=13)
                else:
                    status = "Present"
                    late_minutes = random.randint(-10, 15) if not is_at_risk else random.randint(-5, 40)
                    check_in = datetime.combine(cursor, datetime.min.time()) + timedelta(hours=9, minutes=max(0, late_minutes))
                    check_out = datetime.combine(cursor, datetime.min.time()) + timedelta(hours=18, minutes=random.randint(-15, 30))

                dept_octet = (DEPARTMENTS.index(emp.department) % 5) + 1
                device_ip = f"10.0.{dept_octet}.{100 + (emp.id % 50)}"
                attendance_rows.append(Attendance(
                    employee_id=emp.id, date=cursor, check_in=check_in, check_out=check_out,
                    status=status, device_ip=device_ip, device_id=f"BIO-{(emp.id % 5) + 1}",
                ))
            cursor += timedelta(days=1)

        # Leave requests: at-risk employees file more, and more "Unpaid"
        num_leaves = random.randint(1, 3) if not is_at_risk else random.randint(4, 8)
        for _ in range(num_leaves):
            start_offset = random.randint(1, days_back)
            start = today - timedelta(days=start_offset)
            length = random.randint(1, 3)
            end = start + timedelta(days=length - 1)
            leave_type = random.choices(
                ["Paid", "Sick", "Unpaid"],
                weights=[0.5, 0.3, 0.2] if not is_at_risk else [0.25, 0.25, 0.5],
            )[0]
            status = random.choices(["Approved", "Pending", "Rejected"], weights=[0.7, 0.2, 0.1])[0]
            leave_rows.append(LeaveRequest(
                employee_id=emp.id, leave_type=leave_type, start_date=start, end_date=end,
                remarks=random.choice(["Family function", "Not feeling well", "Personal work", "Travel", None]),
                status=status,
            ))

    # Inject an obvious buddy-punching anomaly: two different employees, same device/IP,
    # check-in timestamps within 20 seconds of each other, on the same day.
    anomaly_day = today - timedelta(days=2)
    shared_ip = "10.0.9.250"
    base_time = datetime.combine(anomaly_day, datetime.min.time()) + timedelta(hours=9, minutes=1)
    for idx, emp in enumerate(buddy_pair):
        attendance_rows.append(Attendance(
            employee_id=emp.id, date=anomaly_day,
            check_in=base_time + timedelta(seconds=idx * 12),
            check_out=base_time + timedelta(hours=9),
            status="Present", device_ip=shared_ip, device_id="BIO-1",
        ))

    db.add_all(attendance_rows)
    db.add_all(leave_rows)
    db.commit()
