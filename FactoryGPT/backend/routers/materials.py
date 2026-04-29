from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from backend.core.database import get_db
from backend.models import RawMaterial
from backend.schemas import MaterialUpsert
from backend.services.material_service import upsert_material

router = APIRouter(prefix="/api/v1/materials", tags=["materials"])


@router.get("")
def list_materials(db: Session = Depends(get_db)):
    rows = db.query(RawMaterial).order_by(RawMaterial.name).all()
    return [
        {
            "id": r.id,
            "name": r.name,
            "category": r.category,
            "oxides": r.oxides,
            "moisture": r.moisture,
            "loi": r.loi,
            "residual_factor": r.residual_factor,
            "unit_cost": r.unit_cost,
            "remark": r.remark,
            "updated_at": r.updated_at.isoformat(),
        }
        for r in rows
    ]


@router.get("/latest")
def latest_materials(db: Session = Depends(get_db)):
    rows = db.query(RawMaterial).order_by(RawMaterial.updated_at.desc()).all()
    return {r.name: {"oxides": r.oxides, "moisture": r.moisture, "loi": r.loi, "residual_factor": r.residual_factor} for r in rows}


@router.post("")
def upsert(payload: MaterialUpsert, db: Session = Depends(get_db)):
    row = upsert_material(db, payload)
    return {"id": row.id, "name": row.name, "residual_factor": row.residual_factor}
