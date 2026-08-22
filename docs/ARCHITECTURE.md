# Architecture — how this plugs into the rest of Dayflow

## The big picture

```
                     ┌────────────────────────────────────────┐
                     │        Core HRMS (teammates' modules)   │
                     │  Auth · Profiles · Attendance · Leave · │
                     │  Payroll · Admin/HR Dashboard            │
                     └───────────────┬──────────────────────────┘
                                     │
                 events (attendance checked-in, leave requested,
                 leave status changed) pushed via POST, OR this
                 service reads the shared DB directly
                                     │
                                     ▼
                     ┌────────────────────────────────────────┐
                     │   Integration + AI Module (this repo)   │
                     │                                          │
                     │  ┌──────────────┐   ┌─────────────────┐ │
                     │  │ AI Engine     │   │ Integration Hub │ │
                     │  │ - Attrition   │   │ - Email/SMTP    │ │
                     │  │ - Anomaly     │   │ - Slack         │ │
                     │  │ - Forecast    │   │ - Calendar      │ │
                     │  │ - Smart appr. │   │ - Payroll export│ │
                     │  │ - Chatbot     │   │ - Webhooks      │ │
                     │  └──────────────┘   └─────────────────┘ │
                     └───────────────┬──────────────────────────┘
                                     │
                     REST responses (/ai/*) embedded in the core
                     dashboard, + outbound Slack/email/webhooks
                                     │
                                     ▼
                     ┌────────────────────────────────────────┐
                     │   HR / Admin, Employees, external tools │
                     │   (Slack channel, payroll software,     │
                     │    Google Calendar, dashboard UI)        │
                     └────────────────────────────────────────┘
```

## Two ways to connect this to the core HRMS

Pick whichever is easiest given your team's timeline — both are supported.

### Option A — Shared database (fastest for a hackathon)

If the core HRMS team is also using a relational DB, point `DATABASE_URL` in
`.env` at the *same* database and adjust `app/models.py` to match their actual
table/column names (they're intentionally simple here so this is a quick
rename job, not a rewrite). All the AI services just query `Employee`,
`Attendance`, `LeaveRequest` — swap the ORM models, keep the logic.

### Option B — Event-driven (cleaner, more "real")

The core HRMS calls `POST /webhooks/hrms-event` whenever something happens:

```json
{
  "event_type": "leave.requested",
  "employee_id": 12,
  "data": { "leave_type": "Sick", "start_date": "2026-09-01", "end_date": "2026-09-02" }
}
```

This service reacts (e.g., re-evaluates attrition, re-broadcasts to Slack/
webhook subscribers) without needing direct DB access. This is the better
choice if the core team is on a different DB or even different tech stack
(this module doesn't care — it's just HTTP + JSON).

## Where AI insights surface back to the core dashboard

The core Admin/HR Dashboard (built by your teammates, per the PDF's section
3.2.2) can embed this module's output in two ways:

1. **Pull**: call `GET /ai/attrition/scores`, `GET /ai/anomaly/`,
   `GET /ai/forecast/leave` directly from their frontend and render cards
   (this repo's `dashboard/index.html` is a working reference implementation
   you can copy widgets from).
2. **Push**: register their own webhook URL via `POST /webhooks/register` for
   `leave.needs_review` and similar events, so they get notified instead of
   polling.

## Why this is a separate service, not a shared codebase

Keeping AI/Integration as its own FastAPI service (rather than merging into
the core HRMS codebase) means:

- Your team can build in parallel without merge conflicts.
- The AI model retrains and the anomaly detector re-runs independently of the
  core app's request cycle.
- It's a realistic pattern for how AI/ML features actually get bolted onto
  existing enterprise systems in production — a good thing to say out loud to
  judges.
