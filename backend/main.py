"""ClaimGraph — AI Source Verification Agent"""
import os
from contextlib import asynccontextmanager
from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

load_dotenv()

from routes.articles import router as articles_router
from routes.claims import router as claims_router
from routes.graph import router as graph_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup: verify API keys
    required = ["OPENAI_API_KEY"]
    missing = [k for k in required if not os.getenv(k)]
    if missing:
        print(f"⚠  Missing env vars: {', '.join(missing)}")
    else:
        print("✓ Core API keys loaded")

    optional = ["YUTORI_API_KEY", "FASTINO_API_KEY", "REKA_API_KEY",
                 "TAVILY_API_KEY", "NEO4J_URI"]
    present = [k for k in optional if os.getenv(k)]
    print(f"✓ Optional services: {', '.join(present) or 'none'}")

    yield
    # Shutdown
    from services.neo4j_service import close_driver
    close_driver()


app = FastAPI(
    title="ClaimGraph",
    description="AI Source Verification Agent",
    version="0.1.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(articles_router, prefix="/api")
app.include_router(claims_router, prefix="/api")
app.include_router(graph_router, prefix="/api")


@app.get("/health")
async def health():
    return {"status": "ok", "service": "claimgraph"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=int(os.getenv("PORT", 8000)),
                reload=True)
