# 3-Minute Demo Script

Goal: show judges that this isn't just CRUD — it's real intelligence + real
integrations, and it's explainable (not a black box).

## Setup (before judges arrive)

```bash
uvicorn app.main:app --reload --port 8001
```
Open `dashboard/index.html` in a browser tab, and `http://localhost:8001/docs`
in another (as backup / to show the API surface if asked).

## The walkthrough (~3 min)

**0:00 – Frame it**
"Everyone builds attendance and leave forms. We built the layer that makes
Dayflow actually *think* about the workforce — plus the integrations that
connect it to the tools HR already uses."

**0:20 – Attrition Risk**
Point at the dashboard's risk list. "This isn't a static rule — it's a
logistic regression model trained live on attendance and leave patterns:
rising absenteeism, unpaid leave ratio, late check-ins. Click into any
employee and we show *why* they're flagged, not just a score." (Mention the
`top_factors` field — explainability matters to judges.)

**1:00 – Anomaly Detection**
"We seeded a deliberate buddy-punching case — two employees checking in from
the same device within seconds of each other." Point at the anomaly card.
"That's a real fraud pattern in attendance systems, caught with a simple,
explainable rule — not a mystery model."

**1:30 – Leave Forecasting**
"HR shouldn't be surprised by a short-staffed week. We forecast leave
headcount per department, 4 weeks out, from historical patterns." Point at
the forecast bars.

**2:00 – Smart Leave Approval**
Open `/docs`, call `POST /ai/smart-approval/evaluate` live with a leave
request that overlaps a teammate's approved leave. "It doesn't auto-decide —
it tells the approver *why* to think twice: team coverage conflict, pattern
of short leaves, or short notice."

**2:20 – Integration Hub**
"None of this is useful if it stays in a dashboard. We built outbound Slack
alerts, email notifications, a payroll export judges can literally download
right now—" (hit `/integrations/export/payroll?month=8&year=2026` in the
browser to trigger the file download) "—and a webhook system so any other
tool — Slack, an internal Odoo module, whatever — can subscribe to these
events."

**2:45 – Chatbot**
Type "how many leaves do I have left?" into the dashboard chatbot. "Answers
are grounded in real records, not hallucinated — every number comes straight
from the database."

**3:00 – Close**
"Every teammate's module produces data. This module is what turns that data
into decisions — and gets those decisions in front of the right person,
automatically."

## If judges ask "is this really ML or just if/else?"

Be honest and precise:
- Attrition risk **is** a trained scikit-learn LogisticRegression model —
  show `app/services/attrition_service.py` and the `/ai/attrition/retrain`
  endpoint.
- Anomaly detection is intentionally **statistical + rule-based** (z-scores,
  time-window rules) rather than a black box, because attendance fraud
  detection needs to be explainable to HR and legally defensible — that's a
  deliberate design choice, not a limitation.
- Forecasting is a weighted moving average — simple on purpose, given limited
  historical data; the confidence label is derived transparently from sample
  size and variance.
