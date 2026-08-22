from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.services.attrition_service import attrition_model

router = APIRouter(prefix="/ai/attrition", tags=["AI - Attrition Risk"])


@router.get("/scores")
def get_attrition_scores(db: Session = Depends(get_db)):
    """Risk-ranked list of all employees, highest attrition risk first."""
    return attrition_model.predict_all(db)


@router.get("/scores/{employee_id}")
def get_employee_attrition_score(employee_id: int, db: Session = Depends(get_db)):
    all_scores = attrition_model.predict_all(db)
    match = next((s for s in all_scores if s["employee_id"] == employee_id), None)
    return match or {"error": "employee not found"}


@router.post("/retrain")
def retrain_model(db: Session = Depends(get_db)):
    """Retrain the attrition model on current data (call after seeding more data)."""
    attrition_model.train(db)
    return {"status": "retrained", "fitted": attrition_model.fitted}
