from __future__ import annotations

from typing import Dict, List
from sqlalchemy.orm import Session

from backend.agents.base import AgentContext
from backend.agents.formula_agent import FormulaAgent
from backend.agents.maintenance_agent import MaintenanceAgent
from backend.agents.production_agent import ProductionAgent
from backend.agents.rag_agent import RAGAgent
from backend.agents.report_agent import ReportAgent
from backend.agents.safety_agent import SafetyAgent
from backend.agents.supervisor import SupervisorAgent
from backend.models import AgentRun


class FactoryGPTOrchestrator:
    """多智能体调度器。

    当前版本使用轻量 Python 编排，保证无外部依赖、可直接运行。
    生产版本可将这里替换为 LangGraph StateGraph。
    """

    def __init__(self):
        self.supervisor = SupervisorAgent()
        self.agents = {
            "formula_agent": FormulaAgent(),
            "rag_agent": RAGAgent(),
            "production_agent": ProductionAgent(),
            "maintenance_agent": MaintenanceAgent(),
            "safety_agent": SafetyAgent(),
            "report_agent": ReportAgent(),
        }

    async def run(
        self,
        message: str,
        db: Session,
        user_id: str = "default",
        session_id: str = "default",
        context: Dict | None = None,
    ) -> Dict:
        context = AgentContext(context or {})
        decision = self.supervisor.classify(message)
        route: List[str] = decision["route"]
        intent = decision["intent"]

        results = []
        traces = []
        merged_data = {}

        for agent_name in route:
            agent = self.agents[agent_name]
            if agent_name == "report_agent":
                context["previous_results"] = results

            result = await agent.run(message, context, db)
            results.append(result)
            traces.append({
                "agent": agent_name,
                "thought": f"Supervisor routed task to {agent_name}",
                "result": result.get("data", {}),
            })
            merged_data[agent_name] = result.get("data", {})

        answer = self._merge_answers(results)

        run = AgentRun(
            user_id=user_id,
            session_id=session_id,
            message=message,
            intent=intent,
            route=route,
            response={"answer": answer, "data": merged_data, "traces": traces},
        )
        db.add(run)
        db.commit()

        return {
            "intent": intent,
            "answer": answer,
            "route": route,
            "data": merged_data,
            "traces": traces,
        }

    def _merge_answers(self, results: List[Dict]) -> str:
        chunks = []
        for r in results:
            answer = r.get("answer")
            if answer:
                chunks.append(answer)
        return "\n\n".join(chunks)
