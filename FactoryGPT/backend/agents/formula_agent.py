from typing import Dict
from sqlalchemy.orm import Session

from backend.agents.base import AgentContext, BaseAgent
from backend.agents.supervisor import extract_material_weights
from backend.services.material_service import get_material_map
from backend.services.recipe_service import save_recipe
from backend.tools.formula import calculate_rockwool_formula, suggest_adjustment


class FormulaAgent(BaseAgent):
    name = "formula_agent"

    async def run(self, message: str, context: AgentContext, db: Session) -> Dict:
        weights: Dict[str, float] = context.get("material_weights") or extract_material_weights(message)
        if not weights:
            return {
                "agent": self.name,
                "answer": "我没有识别到完整原料重量。请按“飞灰960，玄武岩745，水渣415，煤矸石880”的格式输入。",
                "data": {},
            }

        chemistries = get_material_map(db)
        missing = [name for name in weights if name not in chemistries]
        if missing:
            return {
                "agent": self.name,
                "answer": f"缺少这些原料的化学成分数据：{missing}。请先在原料库录入。",
                "data": {"missing_materials": missing},
            }

        result = calculate_rockwool_formula(
            material_weights=weights,
            chemistries=chemistries,
            target_mk_min=float(context.get("target_mk_min", 1.80)),
            target_mk_max=float(context.get("target_mk_max", 1.85)),
        )
        result["adjustment"] = suggest_adjustment(result)

        if context.get("save_recipe", True):
            recipe = save_recipe(db, context.get("recipe_name", "自然语言验算配方"), result)
            result["recipe_id"] = recipe.id

        answer = (
            f"配方验算完成：MK={result['mk']}，风险等级={result['risk_level']}。"
            f"{result['advice']} "
            f"建议：{'；'.join(result['adjustment']['suggestions'])}"
        )
        return {"agent": self.name, "answer": answer, "data": result}
