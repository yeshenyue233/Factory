# FactoryGPT —— 面向传统制造业的全链路工业多智能体操作系统

> 这是一个可直接运行的工业 AI Agent MVP。它不是 PPT 概念，而是一个后端 API + 多智能体调度 + 岩棉配方验算 + 知识库检索 + 生产异常分析 + 报告生成 + 简单前端的完整工程骨架。

## 1. 项目定位

FactoryGPT 适合用于传统制造业的内部智能化改造，尤其适合岩棉、建材、冶金、化工、环保等场景。

核心目标：

- 数据不出厂：默认支持本地数据库、本地知识库、本地规则推理。
- 业务可落地：不是单纯聊天，而是围绕“配方、生产、设备、安全、报表”协作。
- 多智能体协同：由 Supervisor 识别意图，再路由到 Formula / RAG / Production / Maintenance / Safety / Report 等专业 Agent。
- 可演示、可扩展：第一版能跑，后续可以接 Dify、LangGraph、Qdrant、DeepSeek/OpenAI、PLC/SCADA/MES/ERP。

## 2. 功能模块

| 模块 | 说明 |
|---|---|
| Chat API | 统一对话入口，支持自然语言调用多 Agent |
| Formula Agent | 岩棉配方验算、酸度系数 MK、氧化物归一化 |
| RAG Agent | 本地知识库检索，支持 SOP/制度/工艺文档问答 |
| Production Agent | 生产过程异常分析、风险评级、建议动作 |
| Maintenance Agent | 设备维护建议与巡检建议 |
| Safety Agent | 安全规范、环保风险、合规提示 |
| Report Agent | 生成结构化报告，可用于日报/配方报告 |
| Seed API | 初始化示例原料、配方、知识文档 |
| Web UI | 一个轻量前端页面，用于演示系统能力 |

## 3. 快速启动：本地 Python 方式

### 3.1 创建环境

```bash
cd FactoryGPT
python -m venv .venv

# Windows PowerShell
.\.venv\Scripts\Activate.ps1

# macOS/Linux
source .venv/bin/activate
```

### 3.2 安装依赖

```bash
pip install -r requirements.txt
```

### 3.3 配置环境变量

复制 `.env.example` 为 `.env`：

```bash
cp .env.example .env
```

Windows PowerShell：

```powershell
Copy-Item .env.example .env
```

### 3.4 启动

```bash
uvicorn backend.main:app --reload --host 0.0.0.0 --port 8000
```

打开：

- 前端演示页：http://127.0.0.1:8000
- API 文档：http://127.0.0.1:8000/docs
- 健康检查：http://127.0.0.1:8000/health

### 3.5 初始化演示数据

```bash
curl -X POST http://127.0.0.1:8000/api/v1/seed
```

Windows PowerShell：

```powershell
Invoke-RestMethod -Method Post http://127.0.0.1:8000/api/v1/seed
```

## 4. 快速启动：Docker Compose 方式

```bash
cd FactoryGPT
docker compose up --build
```

默认会启动：

- factorygpt-api：http://127.0.0.1:8000
- factorygpt-postgres：5432

## 5. 示例请求

### 5.1 聊天入口

```bash
curl -X POST http://127.0.0.1:8000/api/v1/chat \
  -H "Content-Type: application/json" \
  -d "{\"message\":\"帮我验算这个岩棉配方：飞灰960，玄武岩745，水渣415，煤矸石880，看看MK和风险\"}"
```

### 5.2 直接验算配方

```bash
curl -X POST http://127.0.0.1:8000/api/v1/formula/calculate \
  -H "Content-Type: application/json" \
  -d "{\"materials\":{\"飞灰\":960,\"玄武岩\":745,\"水渣\":415,\"煤矸石\":880}}"
```

### 5.3 知识库搜索

```bash
curl "http://127.0.0.1:8000/api/v1/knowledge/search?q=冲天炉液位异常怎么办"
```

### 5.4 生产异常分析

```bash
curl -X POST http://127.0.0.1:8000/api/v1/production/analyze \
  -H "Content-Type: application/json" \
  -d "{\"mk\":1.91,\"melt_temperature\":1480,\"cupola_level\":28,\"centrifuge_speed\":5400,\"slag_moisture\":8.5}"
```

## 6. 代码结构

```text
FactoryGPT/
├── backend/
│   ├── main.py
│   ├── models.py
│   ├── schemas.py
│   ├── core/
│   │   ├── config.py
│   │   ├── database.py
│   │   └── llm.py
│   ├── agents/
│   │   ├── base.py
│   │   ├── supervisor.py
│   │   ├── formula_agent.py
│   │   ├── rag_agent.py
│   │   ├── production_agent.py
│   │   ├── maintenance_agent.py
│   │   ├── safety_agent.py
│   │   ├── report_agent.py
│   │   └── orchestrator.py
│   ├── routers/
│   ├── services/
│   ├── tools/
│   └── static/
├── data/
│   └── knowledge/
├── tests/
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
└── .env.example
```

## 7. 下一步工程化升级建议

第一版跑通以后，建议按这个路线升级：

1. 将 `backend/tools/search.py` 的轻量 TF-IDF 检索替换为 Qdrant/Milvus 向量库。
2. 将 `backend/agents/orchestrator.py` 升级为 LangGraph 状态图。
3. 将 `backend/core/llm.py` 接入本地大模型、DeepSeek、OpenAI、Gemini 或企业私有模型。
4. 将 SQLite/PostgreSQL 中的示例数据替换成真实生产数据。
5. 增加权限系统、审计日志、数据看板、告警推送。
6. 对接 Dify HTTP 节点，让 Dify 只调用 FactoryGPT API，不直接碰数据库。
