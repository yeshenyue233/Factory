from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from backend.core.database import get_db
from backend.models import ProductionRecord
from backend.schemas import ProductionAnalyzeRequest, ProductionAnalyzeResponse
from backend.tools.anomaly import analyze_production_metrics

router = APIRouter(prefix="/api/v1/production", tags=["production"])


@router.post("/analyze", response_model=ProductionAnalyzeResponse)
def analyze(req: ProductionAnalyzeRequest, db: Session = Depends(get_db)):
    metrics = req.raw.copy()
    for key in ["mk", "melt_temperature", "cupola_level", "centrifuge_speed", "slag_moisture"]:
        value = getattr(req, key)
        if value is not None:
            metrics[key] = value

    result = analyze_production_metrics(metrics)

    row = ProductionRecord(
        metrics=metrics,
        anomaly_score=result["anomaly_score"],
        risk_level=result["risk_level"],
        analysis="；".join(result["findings"] + result["advice"]),
    )
    db.add(row)
    db.commit()
    return result


@router.get("/records")
def records(db: Session = Depends(get_db)):
    rows = db.query(ProductionRecord).order_by(ProductionRecord.created_at.desc()).limit(50).all()
    return [
        {
            "id": r.id,
            "metrics": r.metrics,
            "anomaly_score": r.anomaly_score,
            "risk_level": r.risk_level,
            "analysis": r.analysis,
            "created_at": r.created_at.isoformat(),
        }
        for r in rows
    ]
