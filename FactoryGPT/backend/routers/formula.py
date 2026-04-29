from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from backend.core.database import get_db
from backend.schemas import FormulaCalculateRequest, FormulaCalculateResponse
from backend.services.material_service import get_material_map
from backend.services.recipe_service import save_recipe
from backend.tools.formula import calculate_rockwool_formula, suggest_adjustment

router = APIRouter(prefix="/api/v1/formula", tags=["formula"])


@router.post("/calculate", response_model=FormulaCalculateResponse)
def calculate(req: FormulaCalculateRequest, db: Session = Depends(get_db)):
    chemistries = get_material_map(db)
    missing = [name for name in req.materials if name not in chemistries]
    if missing:
        raise HTTPException(status_code=400, detail=f"缺少原料化学数据：{missing}")

    result = calculate_rockwool_formula(
        material_weights=req.materials,
        chemistries=chemistries,
        target_mk_min=req.target_mk_min,
        target_mk_max=req.target_mk_max,
    )
    result["adjustment"] = suggest_adjustment(result)

    if req.save_recipe:
        save_recipe(db, req.recipe_name, result)

    return result
