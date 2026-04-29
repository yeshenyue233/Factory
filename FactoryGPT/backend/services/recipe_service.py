from sqlalchemy.orm import Session
from backend.models import ProductionRecipe


def save_recipe(db: Session, name: str, result: dict) -> ProductionRecipe:
    recipe = ProductionRecipe(
        name=name,
        material_weights=result.get("material_weights", {}),
        normalized_oxides=result.get("normalized_oxides", {}),
        mk=float(result.get("mk", 0)),
        risk_level=result.get("risk_level", "unknown"),
        advice=result.get("advice", ""),
    )
    db.add(recipe)
    db.commit()
    db.refresh(recipe)
    return recipe
