from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field


class ChatRequest(BaseModel):
    message: str = Field(..., examples=["帮我验算配方：飞灰960，玄武岩745，水渣415，煤矸石880"])
    user_id: str = "default"
    session_id: str = "default"
    context: Dict[str, Any] = Field(default_factory=dict)


class AgentTrace(BaseModel):
    agent: str
    thought: str
    result: Dict[str, Any] = Field(default_factory=dict)


class ChatResponse(BaseModel):
    intent: str
    answer: str
    route: List[str]
    data: Dict[str, Any] = Field(default_factory=dict)
    traces: List[AgentTrace] = Field(default_factory=list)


class MaterialUpsert(BaseModel):
    name: str
    category: str = "raw"
    oxides: Dict[str, float]
    moisture: float = 0.0
    loi: float = 0.0
    residual_factor: Optional[float] = None
    unit_cost: float = 0.0
    remark: str = ""


class FormulaCalculateRequest(BaseModel):
    materials: Dict[str, float] = Field(..., examples=[{"飞灰": 960, "玄武岩": 745, "水渣": 415, "煤矸石": 880}])
    target_mk_min: float = 1.80
    target_mk_max: float = 1.85
    save_recipe: bool = True
    recipe_name: str = "FactoryGPT自动验算配方"


class FormulaCalculateResponse(BaseModel):
    material_weights: Dict[str, float]
    effective_weights: Dict[str, float]
    oxide_totals: Dict[str, float]
    normalized_oxides: Dict[str, float]
    mk: float
    risk_level: str
    advice: str


class KnowledgeIngestRequest(BaseModel):
    title: str
    content: str
    source: str = "manual"
    tags: List[str] = Field(default_factory=list)


class KnowledgeSearchResponse(BaseModel):
    title: str
    content: str
    score: float
    source: str
    tags: List[str]


class ProductionAnalyzeRequest(BaseModel):
    mk: Optional[float] = None
    melt_temperature: Optional[float] = None
    cupola_level: Optional[float] = None
    centrifuge_speed: Optional[float] = None
    slag_moisture: Optional[float] = None
    raw: Dict[str, Any] = Field(default_factory=dict)


class ProductionAnalyzeResponse(BaseModel):
    risk_level: str
    anomaly_score: float
    findings: List[str]
    advice: List[str]
