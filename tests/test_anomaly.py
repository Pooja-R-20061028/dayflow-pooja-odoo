import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.database import Base
from app.seed_data import seed_if_empty
from app.services.anomaly_service import detect_buddy_punching, detect_all_anomalies


def _fresh_session():
    engine = create_engine("sqlite:///:memory:", connect_args={"check_same_thread": False})
    Base.metadata.create_all(bind=engine)
    Session = sessionmaker(bind=engine)
    return Session()


def test_buddy_punching_is_detected():
    """seed_data.py deliberately injects one buddy-punching pair — verify we catch it."""
    db = _fresh_session()
    seed_if_empty(db, num_employees=20, days_back=60)
    results = detect_buddy_punching(db)
    assert len(results) >= 1
    assert results[0]["anomaly_type"] == "Possible buddy punching"


def test_all_anomalies_have_required_fields():
    db = _fresh_session()
    seed_if_empty(db, num_employees=20, days_back=60)
    results = detect_all_anomalies(db)
    for r in results:
        assert set(r.keys()) >= {"employee_id", "name", "date", "anomaly_type", "severity", "detail"}
        assert r["severity"] in ("Low", "Medium", "High")
