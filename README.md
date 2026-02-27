# ClaimGraph — AI Source Verification Agent

Paste any article. AI agents extract every factual claim, verify each against primary sources, and build a live trust graph.

**Green** = verified. **Red** = contradicted. **Yellow** = searching. **Grey** = pending.

## Quick Start

### Backend (Python/FastAPI)

```bash
cd backend
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp ../.env.example ../.env  # fill in API keys
python main.py
```

API runs at `http://localhost:8000`. Health check: `GET /health`.

### Frontend (React/Vite)

```bash
cd frontend
npm install
npm run dev
```

UI at `http://localhost:5173`. Proxies `/api` to backend automatically.

## API Keys Needed

| Service | Env Var | Get it at |
|---|---|---|
| OpenAI | `OPENAI_API_KEY` | platform.openai.com |
| Yutori | `YUTORI_API_KEY` | platform.yutori.com |
| Fastino/GLiNER | `FASTINO_API_KEY` | labs.fastino.ai |
| Reka | `REKA_API_KEY` | platform.reka.ai |
| Tavily | `TAVILY_API_KEY` | tavily.com |
| Neo4j | `NEO4J_URI` + `NEO4J_USERNAME` + `NEO4J_PASSWORD` | neo4j.com/aura |

## Architecture

```
User pastes article
  → GLiNER extracts entities (Fastino API)
  → OpenAI decomposes into atomic claims
  → Reka Vision reads charts/infographics
  → Each claim → Neo4j graph node (GREY)
  → Tavily quick search → node turns YELLOW (1-2s)
  → Yutori Research deep verify → node turns GREEN or RED (30-60s)
  → OpenAI synthesizes verdict
  → Neo4j trust graph builds in real time
```

## Tech Stack

- **Backend:** FastAPI, Python 3.11+
- **Frontend:** React 19, Vite 6, Tailwind CSS
- **AI:** OpenAI (GPT-4o-mini), Yutori Research, Fastino/GLiNER 2, Reka Vision
- **Search:** Tavily
- **Database:** Neo4j Aura (graph)
- **Hosting:** Render

## Key Endpoints

| Method | Path | Description |
|---|---|---|
| POST | `/api/articles` | Submit article URL or text |
| GET | `/api/articles/:id/stream` | SSE stream of verification events |
| GET | `/api/claims/:id` | Full claim detail with evidence |
| GET | `/api/graph/:url` | Neo4j trust graph data |
| POST | `/api/articles/:id/verify-images` | Trigger Reka Vision |

See [spec.md](spec.md) for full hackathon spec, demo script, and implementation timeline.
