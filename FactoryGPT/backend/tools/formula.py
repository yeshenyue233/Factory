from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, Tuple


OXIDE_KEYS = ["Fe2O3", "MgO", "CaO", "Al2O3", "SiO2", "Na2O", "K2O", "TiO2"]


@dataclass
class MaterialChemistry:
    name: str
    oxides: Dict[str, float]
    moisture: float = 0.0
    loi: float = 0.0
    residual_factor: float | None = None

    def effective_factor(self) -> float:
        """湿料扣水、扣烧失后的有效残留系数。输入百分比按 0-100 处理。"""
        if self.residual_factor is not None:
            return self.residual_factor
        return max(0.0, (1 - self.moisture / 100.0) * (1 - self.loi / 100.0))


def calculate_rockwool_formula(
    material_weights: Dict[str, float],
    chemistries: Dict[str, MaterialChemistry],
    target_mk_min: float = 1.80,
    target_mk_max: float = 1.85,
) -> Dict:
    """计算岩棉配方的有效料重、氧化物带入量、归一化成分和酸度系数 MK。

    标准口径：
    1. 输入为湿料重量。
    2. 有效重量 = 湿料重量 × residual_factor。
    3. 氧化物带入量 = 有效重量 × 氧化物百分比 / 100。
    4. 对全部氧化物带入量求和后归一化。
    5. MK = (SiO2 + Al2O3) / (CaO + MgO)。
    """
    effective_weights: Dict[str, float] = {}
    oxide_totals = {k: 0.0 for k in OXIDE_KEYS}

    for material_name, wet_weight in material_weights.items():
        if material_name not in chemistries:
            raise ValueError(f"找不到原料化学数据：{material_name}")

        chemistry = chemistries[material_name]
        effective_weight = float(wet_weight) * chemistry.effective_factor()
        effective_weights[material_name] = round(effective_weight, 6)

        for oxide in OXIDE_KEYS:
            oxide_pct = float(chemistry.oxides.get(oxide, 0.0))
            oxide_totals[oxide] += effective_weight * oxide_pct / 100.0

    total_oxide_mass = sum(oxide_totals.values())
    if total_oxide_mass <= 0:
        raise ValueError("氧化物总量为 0，无法计算。")

    normalized_oxides = {
        oxide: round(mass / total_oxide_mass * 100.0, 4)
        for oxide, mass in oxide_totals.items()
    }

    denominator = normalized_oxides.get("CaO", 0.0) + normalized_oxides.get("MgO", 0.0)
    if denominator <= 0:
        mk = 0.0
    else:
        mk = round(
            (normalized_oxides.get("SiO2", 0.0) + normalized_oxides.get("Al2O3", 0.0)) / denominator,
            4,
        )

    risk_level, advice = evaluate_mk(mk, target_mk_min, target_mk_max)

    return {
        "material_weights": {k: float(v) for k, v in material_weights.items()},
        "effective_weights": effective_weights,
        "oxide_totals": {k: round(v, 6) for k, v in oxide_totals.items()},
        "normalized_oxides": normalized_oxides,
        "mk": mk,
        "risk_level": risk_level,
        "advice": advice,
    }


def evaluate_mk(mk: float, target_mk_min: float = 1.80, target_mk_max: float = 1.85) -> Tuple[str, str]:
    if target_mk_min <= mk <= target_mk_max:
        return "normal", f"MK={mk}，处于目标区间 {target_mk_min}-{target_mk_max}，配方酸度系数合格。"
    if mk < target_mk_min:
        return "low", f"MK={mk}，低于目标区间，配方偏碱性。建议提高 SiO2/Al2O3 来源，或降低 CaO/MgO 来源。"
    if mk <= target_mk_max + 0.08:
        return "warning", f"MK={mk}，略高于目标区间，需关注熔体黏度、纤维化稳定性和后续成品指标。"
    return "high", f"MK={mk}，明显高于目标区间，配方偏酸性。建议降低高硅铝原料比例，或提高 CaO/MgO 来源。"


def suggest_adjustment(result: Dict) -> Dict:
    """给出非常朴素的一阶调配建议，后续可替换为线性规划/成本优化。"""
    mk = result["mk"]
    normalized = result["normalized_oxides"]
    suggestions = []

    if mk > 1.85:
        suggestions.append("MK偏高：优先检查煤矸石、玄武岩等高 SiO2/Al2O3 原料比例是否偏高。")
        suggestions.append("可尝试小幅增加水渣/含 CaO-MgO 原料，或减少煤矸石。")
    elif mk < 1.80:
        suggestions.append("MK偏低：优先检查高 CaO/MgO 原料是否偏高。")
        suggestions.append("可尝试小幅增加玄武岩/煤矸石等高 SiO2/Al2O3 原料。")
    else:
        suggestions.append("MK合格：建议继续对比实际熔体化验值，观察 Fe2O3、MgO、CaO 波动。")

    if normalized.get("MgO", 0) > 10:
        suggestions.append("MgO较高：需关注熔体黏度和析晶风险。")
    if normalized.get("Fe2O3", 0) > 8:
        suggestions.append("Fe2O3较高：需关注颜色、熔化状态和设备耐材影响。")

    return {"suggestions": suggestions}
