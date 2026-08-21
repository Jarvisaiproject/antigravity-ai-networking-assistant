import os
from fastapi import FastAPI, Request
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse, FileResponse
from fastapi.middleware.cors import CORSMiddleware

from src.config import settings
from src.database.seed import seed_database
from src.api.auth import router as auth_router
from src.api.onboarding import router as onboarding_router
from src.api.candidates import router as candidates_router
from src.api.messages import router as messages_router
from src.api.conversations import router as conversations_router
from src.api.followups import router as followups_router
from src.api.automation import router as automation_router
from src.api.imports import router as imports_router
from src.api.integrations import router as integrations_router
from src.api.analytics import router as analytics_router
from src.api.posts import router as posts_router

app = FastAPI(
    title=settings.APP_NAME,
    version="1.0.0",
    description="Production-Ready AI Networking Assistant — ANTIGRAVITY"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.on_event("startup")
def on_startup():
    seed_database()

# Include Routers
app.include_router(auth_router)
app.include_router(onboarding_router)
app.include_router(candidates_router)
app.include_router(messages_router)
app.include_router(conversations_router)
app.include_router(followups_router)
app.include_router(automation_router)
app.include_router(imports_router)
app.include_router(integrations_router)
app.include_router(analytics_router)
app.include_router(posts_router)

# Mount Static directory
static_dir = os.path.join(os.path.dirname(__file__), "static")
if os.path.exists(static_dir):
    app.mount("/static", StaticFiles(directory=static_dir), name="static")

@app.get("/", response_class=HTMLResponse)
def read_root():
    html_path = os.path.join(os.path.dirname(__file__), "static", "index.html")
    if os.path.exists(html_path):
        return FileResponse(html_path)
    return "<h1>ANTIGRAVITY AI Networking Assistant API Ready</h1>"

@app.get("/health")
def health_check():
    return {"status": "ok", "app": settings.APP_NAME, "version": "1.0.0"}
