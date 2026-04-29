from sqlalchemy.orm import Session

from backend.agents.base import AgentContext, BaseAgent


class MaintenanceAgent(BaseAgent):
    name = "maintenance_agent"

    async def run(self, message: str, context: AgentContext, db: Session) -> dict:
        suggestions = [
            "建立设备点检表：离心机、电机、变频器、皮带、轴承、风机、上料系统每日巡检。",
            "对高频异常设备建立台账：记录异常时间、指标、处置动作和复发周期。",
            "如果离心机转速波动，优先检查变频器、电机温升、皮带松紧和轮毂磨损。",
            "如果冲天炉液位频繁波动，优先检查五口下料、原料粒度、水分和炉内架桥。",
        ]
        return {
            "agent": self.name,
            "answer": "设备维护建议：" + "；".join(suggestions),
            "data": {"suggestions": suggestions},
        }
