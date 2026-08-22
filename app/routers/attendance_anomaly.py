from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.services.anomaly_service import detect_all_anomalies, detect_buddy_punching, detect_late_checkin_outliers

router = APIRouter(prefix="/ai/anomaly", tags=["AI - Attendance Anomaly Detection"])


@router.get("/")
def get_all_anomalies(db: Session = Depends(get_db)):
    return detect_all_anomalies(db)


@router.get("/buddy-punching")
def get_buddy_punching(db: Session = Depends(get_db)):
    return detect_buddy_punching(db)


@router.get("/late-checkins")
def get_late_checkins(db: Session = Depends(get_db)):
    return detect_late_checkin_outliers(db)
