from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from backend.core.database import get_db
from backend.models import ProductionRecipe

router = APIRouter(prefix="/api/v1/reports", tags=["reports"])


@router.get("/recipes/{recipe_id}")
def recipe_report(recipe_id: int, db: Session = Depends(get_db)):
    recipe = db.query(ProductionRecipe).filter(ProductionRecipe.id == recipe_id).first()
    if recipe is None:
        raise HTTPException(status_code=404, detail="配方不存在")

    report = {
        "title": f"岩棉配方智能验算报告 - {recipe.name}",
        "summary": {
            "mk": recipe.mk,
            "risk_level": recipe.risk_level,
            "advice": recipe.advice,
            "created_at": recipe.created_at.isoformat(),
        },
        "material_weights": recipe.material_weights,
        "normalized_oxides": recipe.normalized_oxides,
        "conclusion": "本报告由 FactoryGPT 自动生成，现场使用前应结合实际化验值、炉况和工程师判断复核。",
    }
    return report


@router.get("/recipes")
def list_recipe_reports(db: Session = Depends(get_db)):
    rows = db.query(ProductionRecipe).order_by(ProductionRecipe.created_at.desc()).limit(50).all()
    return [
        {
            "id": r.id,
            "name": r.name,
            "mk": r.mk,
            "risk_level": r.risk_level,
            "created_at": r.created_at.isoformat(),
        }
        for r in rows
    ]
