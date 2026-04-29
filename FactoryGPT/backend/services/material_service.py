from typing import Dict, List
from sqlalchemy.orm import Session

from backend.models import RawMaterial
from backend.tools.formula import MaterialChemistry


def upsert_material(db: Session, payload) -> RawMaterial:
    item = db.query(RawMaterial).filter(RawMaterial.name == payload.name).first()
    residual_factor = payload.residual_factor
    if residual_factor is None:
        residual_factor = max(0.0, (1 - payload.moisture / 100.0) * (1 - payload.loi / 100.0))

    if item is None:
        item = RawMaterial(name=payload.name)

    item.category = payload.category
    item.oxides = payload.oxides
    item.moisture = payload.moisture
    item.loi = payload.loi
    item.residual_factor = residual_factor
    item.unit_cost = payload.unit_cost
    item.remark = payload.remark
    db.add(item)
    db.commit()
    db.refresh(item)
    return item


def get_material_map(db: Session) -> Dict[str, MaterialChemistry]:
    rows: List[RawMaterial] = db.query(RawMaterial).all()
    return {
        row.name: MaterialChemistry(
            name=row.name,
            oxides=row.oxides or {},
            moisture=row.moisture,
            loi=row.loi,
            residual_factor=row.residual_factor,
        )
        for row in rows
    }
