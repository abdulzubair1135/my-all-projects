import os
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from fastapi.middleware.cors import CORSMiddleware
from pathlib import Path

from core.config import settings
from core.logger import logger
from core.database import init_db
from core.init_data import seed_defaults
from core.orchestrator import orchestrator
from core.scheduler import scheduler_manager

# Import API routers
from web.routes.campaigns import router as campaigns_router
from web.routes.clips import router as clips_router
from web.routes.rendering import router as rendering_router
from web.routes.stickman import router as stickman_router
from web.routes.publishing import router as publishing_router
from web.routes.analytics import router as analytics_router
from web.routes.tasks import router as tasks_router
from web.routes.settings import router as settings_router
from web.routes.logs import router as logs_router

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    logger.info("Starting ClipForge AI Platform...")
    settings.init_directories()
    seed_defaults()
    orchestrator.recover_interrupted_tasks()
    scheduler_manager.start()
    logger.info("ClipForge AI Platform initialized and ready for automated clipping.")
    yield
    # Shutdown
    logger.info("Shutting down ClipForge AI Platform...")
    scheduler_manager.shutdown()

app = FastAPI(
    title="ClipForge AI",
    description="Autonomous AI Clipping, Creator Campaign & YouTube Publishing Platform",
    version="1.0.0",
    lifespan=lifespan
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register API Routers
app.include_router(campaigns_router)
app.include_router(clips_router)
app.include_router(rendering_router)
app.include_router(stickman_router)
app.include_router(publishing_router)
app.include_router(analytics_router)
app.include_router(tasks_router)
app.include_router(settings_router)
app.include_router(logs_router)

# Mount Static Files & Single Page Dashboard
STATIC_DIR = Path(__file__).resolve().parent / "static"
STATIC_DIR.mkdir(parents=True, exist_ok=True)
app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")

@app.get("/")
def serve_dashboard():
    index_path = STATIC_DIR / "index.html"
    if index_path.exists():
        return FileResponse(index_path)
    return {"message": "ClipForge AI backend running. Dashboard initializing..."}

@app.get("/health")
def health():
    return {
        "status": "healthy",
        "app": settings.APP_NAME,
        "scheduler_running": scheduler_manager.is_running
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("web.app:app", host=settings.HOST, port=settings.PORT, reload=settings.DEBUG)
