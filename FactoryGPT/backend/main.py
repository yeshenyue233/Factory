from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles

from backend.core.config import get_settings
from backend.core.database import init_db
from backend.routers import chat, formula, knowledge, materials, production, reports, seed

settings = get_settings()

app = FastAPI(
    title=settings.app_name,
    description="FactoryGPT：面向传统制造业的全链路工业多智能体操作系统",
    version="0.1.0",
)

app.include_router(chat.router)
app.include_router(formula.router)
app.include_router(materials.router)
app.include_router(knowledge.router)
app.include_router(production.router)
app.include_router(reports.router)
app.include_router(seed.router)

app.mount("/static", StaticFiles(directory="backend/static"), name="static")


@app.on_event("startup")
def on_startup():
    init_db()


@app.get("/health")
def health():
    return {"status": "ok", "app": settings.app_name, "env": settings.env}


@app.get("/", response_class=HTMLResponse)
def index():
    with open("backend/static/index.html", "r", encoding="utf-8") as f:
        return f.read()
