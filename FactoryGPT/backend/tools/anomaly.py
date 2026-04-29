from typing import Any, Dict, List, Tuple


def analyze_production_metrics(metrics: Dict[str, Any]) -> Dict[str, Any]:
    """基于规则的生产异常分析。后续可替换为时序模型/预测模型。"""
    findings: List[str] = []
    advice: List[str] = []
    score = 0.0

    mk = _to_float(metrics.get("mk"))
    if mk is not None:
        if mk < 1.75:
            score += 0.35
            findings.append(f"酸度系数 MK={mk} 明显偏低，可能导致成分偏碱、耐久性不足。")
            advice.append("复核 CaO/MgO 来源，适当提高 SiO2/Al2O3 原料比例。")
        elif mk > 1.92:
            score += 0.35
            findings.append(f"酸度系数 MK={mk} 明显偏高，熔体黏度和纤维化稳定性风险升高。")
            advice.append("检查高硅铝原料比例，适当提高 CaO/MgO 来源或降低煤矸石/玄武岩比例。")
        elif not (1.80 <= mk <= 1.85):
            score += 0.15
            findings.append(f"酸度系数 MK={mk} 偏离目标区间 1.80-1.85。")
            advice.append("短期先小幅调配，避免一次性大改造成熔化波动。")

    melt_temperature = _to_float(metrics.get("melt_temperature"))
    if melt_temperature is not None:
        if melt_temperature < 1450:
            score += 0.2
            findings.append(f"熔体温度 {melt_temperature}℃ 偏低，可能影响熔化和成纤。")
            advice.append("检查燃烧状态、焦比、风量和原料粒度。")
        elif melt_temperature > 1530:
            score += 0.2
            findings.append(f"熔体温度 {melt_temperature}℃ 偏高，需关注能耗和炉体耐材。")
            advice.append("排查风焦比、下料节奏和炉况波动。")

    cupola_level = _to_float(metrics.get("cupola_level"))
    if cupola_level is not None:
        if cupola_level < 35:
            score += 0.15
            findings.append(f"冲天炉液位 {cupola_level} 偏低，可能造成供料不稳。")
            advice.append("检查五口下料频率、原料堵塞、炉内架桥风险。")
        elif cupola_level > 85:
            score += 0.15
            findings.append(f"冲天炉液位 {cupola_level} 偏高，存在溢流或波动风险。")
            advice.append("降低上料节奏，观察出料流量和液位回落速度。")

    centrifuge_speed = _to_float(metrics.get("centrifuge_speed"))
    if centrifuge_speed is not None:
        if centrifuge_speed < 5000:
            score += 0.1
            findings.append(f"离心机转速 {centrifuge_speed} 偏低，可能影响纤维细度。")
            advice.append("检查离心机电机、皮带、变频器和轮毂状态。")

    slag_moisture = _to_float(metrics.get("slag_moisture"))
    if slag_moisture is not None:
        if slag_moisture > 10:
            score += 0.15
            findings.append(f"水渣含水率 {slag_moisture}% 偏高，影响有效料重和炉况稳定。")
            advice.append("重新检测含水率，配方计算必须扣水；必要时调整水渣湿料投加量。")

    if not findings:
        findings.append("未发现明显异常，当前指标整体稳定。")
        advice.append("保持当前配方和生产节奏，继续关注化验滞后数据。")

    score = min(1.0, round(score, 3))
    risk_level = "normal"
    if score >= 0.6:
        risk_level = "high"
    elif score >= 0.3:
        risk_level = "warning"

    return {
        "risk_level": risk_level,
        "anomaly_score": score,
        "findings": findings,
        "advice": advice,
    }


def _to_float(value) -> float | None:
    if value is None:
        return None
    try:
        return float(value)
    except Exception:
        return None
