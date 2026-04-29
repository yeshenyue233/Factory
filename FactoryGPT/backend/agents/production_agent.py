from sqlalchemy.orm import Session

from backend.agents.base import AgentContext, BaseAgent
from backend.agents.supervisor import extract_metric
from backend.models import ProductionRecord
from backend.tools.anomaly import analyze_production_metrics


class ProductionAgent(BaseAgent):
    name = "production_agent"

    async def run(self, message: str, context: AgentContext, db: Session) -> dict:
        metrics = dict(context.get("metrics") or {})
        metrics.setdefault("mk", extract_metric(message, ["mk", "MK", "酸度系数"]))
        metrics.setdefault("melt_temperature", extract_metric(message, ["熔体温度", "温度"]))
        metrics.setdefault("cupola_level", extract_metric(message, ["液位", "冲天炉液位"]))
        metrics.setdefault("centrifuge_speed", extract_metric(message, ["离心机转速", "转速"]))
        metrics.setdefault("slag_moisture", extract_metric(message, ["水渣含水率", "含水率"]))

        analysis = analyze_production_metrics(metrics)
        row = ProductionRecord(
            metrics=metrics,
            anomaly_score=analysis["anomaly_score"],
            risk_level=analysis["risk_level"],
            analysis="；".join(analysis["findings"] + analysis["advice"]),
        )
        db.add(row)
        db.commit()
        db.refresh(row)
        analysis["record_id"] = row.id

        answer = (
            f"生产异常分析完成：风险等级={analysis['risk_level']}，异常分={analysis['anomaly_score']}。"
            f"发现：{'；'.join(analysis['findings'])} 建议：{'；'.join(analysis['advice'])}"
        )
        return {"agent": self.name, "answer": answer, "data": analysis}
