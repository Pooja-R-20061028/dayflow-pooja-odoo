"""
Calendar Integration (Google Calendar) — stub
------------------------------------------------
Real OAuth-based Google Calendar sync needs a registered Google Cloud project,
which usually isn't feasible to set up mid-hackathon. This module defines the
exact integration contract (function signature + return shape) so it's a
drop-in swap for the real Google Calendar API (google-api-python-client) later,
while keeping the demo fully functional today by logging the "event" that
would have been created.
"""
from datetime import date

from sqlalchemy.orm import Session

from app.config import settings
from app.models import IntegrationEventLog


def create_leave_calendar_event(db: Session, employee_email: str, start: date, end: date, title: str) -> dict:
    event_summary = f"{title} for {employee_email}: {start.isoformat()} to {end.isoformat()}"

    if not settings.google_calendar_client_id:
        print(f"[DEMO MODE] Would create Google Calendar event: {event_summary}")
        db.add(IntegrationEventLog(
            channel="calendar", event_type="leave_calendar_sync", target=employee_email,
            payload_summary=event_summary, success=True,
        ))
        db.commit()
        return {"status": "simulated", "summary": event_summary}

    # --- Real integration point ---
    # from googleapiclient.discovery import build
    # service = build("calendar", "v3", credentials=<oauth_credentials>)
    # event = service.events().insert(calendarId="primary", body={...}).execute()
    raise NotImplementedError("Wire up real Google Calendar OAuth credentials in .env to enable this.")
