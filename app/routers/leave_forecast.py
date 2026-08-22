from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.services.forecast_service import forecast_leave_by_department

router = APIRouter(prefix="/ai/forecast", tags=["AI - Leave Forecasting"])


@router.get("/leave")
def get_leave_forecast(db: Session = Depends(get_db)):
    """4-week-ahead predicted leave headcount per department."""
    return forecast_leave_by_department(db)
