from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.database import Base, engine, SessionLocal
from app.seed_data import seed_if_empty
from app.services.attrition_service import attrition_model

from app.routers import (
    attrition, attendance_anomaly, leave_forecast,
    smart_approval, chatbot, integrations, webhooks,
)

app = FastAPI(
    title=settings.app_name,
    description="Integration + AI/Workforce Intelligence module for the Dayflow HRMS.",
    version="1.0.0",
)

# Allow the static dashboard (opened via file:// or a simple http server) to call the API.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(attrition.router)
app.include_router(attendance_anomaly.router)
app.include_router(leave_forecast.router)
app.include_router(smart_approval.router)
app.include_router(chatbot.router)
app.include_router(integrations.router)
app.include_router(webhooks.router)


@app.on_event("startup")
def on_startup():
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        seed_if_empty(db)
        attrition_model.train(db)
    finally:
        db.close()


@app.get("/", tags=["Health"])
def root():
    return {
        "service": settings.app_name,
        "status": "running",
        "demo_mode": settings.demo_mode,
        "docs": "/docs",
    }
