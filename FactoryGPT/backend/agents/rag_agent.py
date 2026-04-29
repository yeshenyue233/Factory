from sqlalchemy.orm import Session

from backend.agents.base import AgentContext, BaseAgent
from backend.services.knowledge_service import search_knowledge


class RAGAgent(BaseAgent):
    name = "rag_agent"

    async def run(self, message: str, context: AgentContext, db: Session) -> dict:
        hits = search_knowledge(db, message, top_k=5)
        if not hits:
            return {
                "agent": self.name,
                "answer": "知识库没有检索到强相关内容。建议先导入 SOP、工艺制度、设备说明书或历史事故案例。",
                "data": {"hits": []},
            }

        top = hits[0]
        answer = (
            f"知识库命中《{top['title']}》，相关度 {top['score']}。"
            f"要点：{top['content'][:240]}..."
        )
        return {"agent": self.name, "answer": answer, "data": {"hits": hits}}
