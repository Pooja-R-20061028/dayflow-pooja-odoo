# API Reference

Base URL (local dev): `http://localhost:8001`
Interactive Swagger docs are auto-generated at `/docs` once the server is running.

## AI / Workforce Intelligence

| Method | Path | Purpose |
|---|---|---|
| GET | `/ai/attrition/scores` | Risk-ranked list of all employees (highest attrition risk first) |
| GET | `/ai/attrition/scores/{employee_id}` | Attrition risk for one employee |
| POST | `/ai/attrition/retrain` | Retrain the model on current data |
| GET | `/ai/anomaly/` | All attendance anomalies (late outliers + buddy punching) |
| GET | `/ai/anomaly/buddy-punching` | Only buddy-punching flags |
| GET | `/ai/anomaly/late-checkins` | Only late check-in statistical outliers |
| GET | `/ai/forecast/leave` | 4-week-ahead predicted leave headcount, per department |
| POST | `/ai/smart-approval/evaluate` | Create a leave request + get an Approve/Reject/Review recommendation with reasoning |
| GET | `/ai/smart-approval/evaluate/{leave_request_id}` | Re-evaluate an existing leave request |
| POST | `/ai/chat` | HR chatbot — body: `{ "employee_id": 1, "message": "..." }` |

## Integrations

| Method | Path | Purpose |
|---|---|---|
| POST | `/integrations/email/send` | Send (or, in demo mode, log) a transactional email |
| POST | `/integrations/slack/send` | Post (or log) a Slack alert |
| POST | `/integrations/calendar/sync-leave/{employee_id}` | Sync approved leave to Google Calendar (stub in demo mode) |
| GET | `/integrations/export/payroll?month=8&year=2026` | Download an `.xlsx` payroll-ready export |

## Webhooks (integration hub)

| Method | Path | Purpose |
|---|---|---|
| POST | `/webhooks/register` | Register an external URL to receive Dayflow events |
| POST | `/webhooks/hrms-event` | **Inbound**: core HRMS modules push attendance/leave events here |

### Event types dispatched outward

- `leave.needs_review` — smart approval flagged a request for human review
- Any event forwarded via `/webhooks/hrms-event` is re-broadcast to matching subscribers

### Example: registering a webhook

```bash
curl -X POST http://localhost:8001/webhooks/register \
  -H "Content-Type: application/json" \
  -d '{"url": "https://your-slack-app.example.com/hook", "event_types": ["leave.needs_review"]}'
```

### Example: core HRMS pushing an event in

```bash
curl -X POST http://localhost:8001/webhooks/hrms-event \
  -H "Content-Type: application/json" \
  -d '{"event_type": "attendance.checked_in", "employee_id": 12, "data": {"status": "Present"}}'
```

### Example: asking the chatbot a question

```bash
curl -X POST http://localhost:8001/ai/chat \
  -H "Content-Type: application/json" \
  -d '{"employee_id": 1, "message": "how many leaves do I have left?"}'
```
