import io
import uuid
from pathlib import Path

from fastapi import APIRouter, File, HTTPException, Request, UploadFile
from fastapi.responses import JSONResponse
from PIL import Image, UnidentifiedImageError

from config import settings
from routers.users import set_avatar
from services.manager import manager, now_iso

router = APIRouter(prefix="/api/upload", tags=["uploads"])

ALLOWED_MIME = {"image/png", "image/jpeg"}
ALLOWED_FORMATS = {"PNG", "JPEG"}


@router.post("/avatar/{username}")
async def upload_avatar(request: Request, username: str, file: UploadFile = File(...)):
    # --- 1. Валидация MIME ---
    if file.content_type not in ALLOWED_MIME:
        raise HTTPException(400, f"Недопустимый тип: {file.content_type}. Только PNG/JPEG.")

    data = await file.read()
    # --- 2. Валидация размера ---
    max_bytes = settings.max_upload_mb * 1024 * 1024
    if len(data) > max_bytes:
        raise HTTPException(400, f"Файл больше {settings.max_upload_mb} МБ")
    if not data:
        raise HTTPException(400, "Пустой файл")

    # --- 3. Валидация Pillow ---
    try:
        img = Image.open(io.BytesIO(data))
        img.verify()
        img = Image.open(io.BytesIO(data))
    except (UnidentifiedImageError, Exception):
        raise HTTPException(400, "Файл не является корректным изображением")

    if img.format not in ALLOWED_FORMATS:
        raise HTTPException(400, f"Формат {img.format} не поддерживается")

    ext = "png" if img.format == "PNG" else "jpg"
    uid = uuid.uuid4().hex
    orig_name = f"{uid}.{ext}"
    thumb_name = f"{uid}_thumb.{ext}"

    upload_path: Path = settings.upload_path
    orig_path = upload_path / "originals" / orig_name
    thumb_path = upload_path / "thumbnails" / thumb_name

    if ext == "jpg" and img.mode not in ("RGB", "L"):
        img = img.convert("RGB")
    img.save(orig_path, format=img.format)

    thumb = img.copy()
    thumb.thumbnail((settings.thumb_size, settings.thumb_size), Image.LANCZOS)
    thumb.save(thumb_path, format=img.format)

    base = str(request.base_url).rstrip("/")
    original_url = f"{base}/static/originals/{orig_name}"
    thumbnail_url = f"{base}/static/thumbnails/{thumb_name}"

    # сохраняем URL в users
    set_avatar(username, thumbnail_url)

    # live-уведомление
    await manager.broadcast({
        "type": "system",
        "text": f"{username} обновил аватар",
        "timestamp": now_iso(),
    })

    return {
        "username": username,
        "original_url": original_url,
        "thumbnail_url": thumbnail_url,
        "width": img.width,
        "height": img.height,
    }