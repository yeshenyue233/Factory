from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any, Dict
from sqlalchemy.orm import Session


class AgentContext(Dict[str, Any]):
    pass


class BaseAgent(ABC):
    name: str = "base"

    @abstractmethod
    async def run(self, message: str, context: AgentContext, db: Session) -> Dict[str, Any]:
        raise NotImplementedError
