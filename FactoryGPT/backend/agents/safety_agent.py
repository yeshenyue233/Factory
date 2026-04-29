from sqlalchemy.orm import Session

from backend.agents.base import AgentContext, BaseAgent


class SafetyAgent(BaseAgent):
    name = "safety_agent"

    async def run(self, message: str, context: AgentContext, db: Session) -> dict:
        checks = [
            "粉尘风险：关注上料、破碎、切割、包装环节，佩戴防尘口罩并检查除尘系统。",
            "高温风险：冲天炉、熔体流槽、离心机周边需要隔热、防烫和禁入线。",
            "机械风险：离心机和输送设备运行中禁止伸手处理卡料，必须停机挂牌。",
            "环保风险：飞灰、水渣等物料需关注含水率、扬尘、堆场覆盖和渗滤液。",
        ]
        return {
            "agent": self.name,
            "answer": "安全与环保检查建议：" + "；".join(checks),
            "data": {"checks": checks},
        }
