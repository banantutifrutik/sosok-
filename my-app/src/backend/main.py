from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from config import settings
from routers import tasks, users, uploads, ws, progress

app = FastAPI(title=settings.app_name, debug=settings.debug)

# CORS из .env
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# статика
app.mount("/static", StaticFiles(directory=settings.upload_path), name="static")

# роутеры
app.include_router(tasks.router)
app.include_router(users.router)
app.include_router(uploads.router)
app.include_router(ws.router)
app.include_router(progress.router)


@app.get("/health")
def health():
    return {"status": "ok", "app": settings.app_name}