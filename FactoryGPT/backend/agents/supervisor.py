import re
from typing import Dict, List


class SupervisorAgent:
    """工业场景意图识别与 Agent 路由器。生产版可替换为 LLM JSON 分类。"""

    def classify(self, message: str) -> Dict:
        text = message.lower()
        route: List[str] = []
        intent = "general"

        if any(k in text for k in ["配方", "mk", "酸度", "飞灰", "玄武岩", "水渣", "煤矸石", "验算"]):
            intent = "formula"
            route.append("formula_agent")

        if any(k in text for k in ["sop", "制度", "规范", "文档", "知识库", "怎么处理", "流程"]):
            if intent == "general":
                intent = "knowledge"
            route.append("rag_agent")

        if any(k in text for k in ["异常", "报警", "温度", "液位", "离心机", "炉况", "生产"]):
            if intent == "general":
                intent = "production"
            route.append("production_agent")

        if any(k in text for k in ["设备", "维护", "巡检", "检修", "保养", "故障"]):
            if intent == "general":
                intent = "maintenance"
            route.append("maintenance_agent")

        if any(k in text for k in ["安全", "环保", "风险", "合规", "粉尘", "危害"]):
            if intent == "general":
                intent = "safety"
            route.append("safety_agent")

        if any(k in text for k in ["报告", "日报", "周报", "总结", "生成"]):
            route.append("report_agent")

        if not route:
            route = ["rag_agent", "report_agent"]

        return {"intent": intent, "route": route}


def extract_material_weights(message: str) -> Dict[str, float]:
    """从自然语言里提取常见原料重量，如：飞灰960，玄武岩745。"""
    aliases = ["飞灰", "造粒飞灰", "玄武岩", "水渣", "矿渣", "煤矸石", "白云石", "废棉"]
    result: Dict[str, float] = {}
    for name in aliases:
        pattern = rf"{name}[：:，,\s]*([0-9]+(?:\.[0-9]+)?)"
        m = re.search(pattern, message)
        if m:
            normalized_name = "水渣" if name == "矿渣" else name
            normalized_name = "飞灰" if name == "造粒飞灰" else normalized_name
            result[normalized_name] = float(m.group(1))
    return result


def extract_metric(message: str, names: list[str]) -> float | None:
    for name in names:
        m = re.search(rf"{name}[：:，,\s]*([0-9]+(?:\.[0-9]+)?)", message)
        if m:
            return float(m.group(1))
    return None
