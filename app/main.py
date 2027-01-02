from fastapi import FastAPI
from app.core.config import get_settings
from app.api.routes import router

cfg = get_settings()
app = FastAPI(title=cfg.app_name, version="1.0.0",
              description="Conversational recommendations grounded in a product catalogue.")
app.include_router(router)

@app.get("/")
def root():
    return {"app": cfg.app_name, "status": "running", "docs": "/docs", "health": "/api/v1/health"}
