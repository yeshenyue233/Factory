from datetime import datetime
from sqlalchemy.orm import Session

from backend.agents.base import AgentContext, BaseAgent


class ReportAgent(BaseAgent):
    name = "report_agent"

    async def run(self, message: str, context: AgentContext, db: Session) -> dict:
        previous_results = context.get("previous_results", [])
        sections = []
        for item in previous_results:
            sections.append(f"## {item.get('agent')}\n{item.get('answer')}")

        if not sections:
            sections.append("## 总结\n当前任务已记录，但没有可汇总的专业 Agent 输出。")

        report = (
            f"# FactoryGPT 工业智能分析报告\n\n"
            f"- 生成时间：{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n"
            f"- 用户任务：{message}\n\n"
            + "\n\n".join(sections)
            + "\n\n## 后续动作\n1. 复核原始数据来源。\n2. 对异常指标进行现场确认。\n3. 将最终处置结果回写系统，形成闭环。"
        )
        return {"agent": self.name, "answer": "报告已生成。", "data": {"report": report}}
