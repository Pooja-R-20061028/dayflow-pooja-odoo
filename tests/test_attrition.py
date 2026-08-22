"""
Run with: pytest tests/ -v
Uses a fresh in-memory SQLite DB per test run, seeded with synthetic data,
so tests are fully self-contained (no dependency on a running server).
"""
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.database import Base
from app.seed_data import seed_if_empty
from app.services.attrition_service import AttritionModel


def _fresh_session():
    engine = create_engine("sqlite:///:memory:", connect_args={"check_same_thread": False})
    Base.metadata.create_all(bind=engine)
    Session = sessionmaker(bind=engine)
    return Session()


def test_seed_creates_employees():
    db = _fresh_session()
    seed_if_empty(db, num_employees=20, days_back=60)
    from app.models import Employee
    assert db.query(Employee).count() == 20


def test_attrition_model_trains_and_scores():
    db = _fresh_session()
    seed_if_empty(db, num_employees=20, days_back=60)
    model = AttritionModel()
    model.train(db)
    assert model.fitted is True

    results = model.predict_all(db)
    assert len(results) == 20
    for r in results:
        assert 0.0 <= r["risk_score"] <= 1.0
        assert r["risk_band"] in ("Low", "Medium", "High")
        assert isinstance(r["top_factors"], list) and len(r["top_factors"]) > 0

    # Should be sorted highest risk first
    scores = [r["risk_score"] for r in results]
    assert scores == sorted(scores, reverse=True)
