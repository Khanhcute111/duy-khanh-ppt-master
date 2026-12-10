import uuid
from fastapi import FastAPI, Depends, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field
from pathlib import Path
from .security import require_token
from . import config
from .ai import ask, parse_deck
from .ppt_master_adapter import create_demo_deck

app = FastAPI(title="DUY KHÁNH PPT MASTER API", version="1.1.0")

class CreateRequest(BaseModel):
    topic: str = Field(min_length=3, max_length=5000)
    provider: str = Field(default="gemini")
    slide_count: int = Field(default=10, ge=4, le=20)
    style: str = Field(default="modern", max_length=40)
    transition: str = Field(default="morph", pattern="^(morph|fade|push|wipe|split|cover|mixed)$")
    audience: str = Field(default="Phổ thông", max_length=200)

@app.get("/")
async def home():
    return FileResponse(Path(__file__).parent / "static" / "index.html")

@app.get("/api/health")
async def health():
    return {"ok": True, "app": "DUY KHÁNH PPT MASTER", "version": "1.1.0"}

@app.get("/api/providers")
async def providers(_: None = Depends(require_token)):
    return {"providers": ["gemini", "openai", "compatible"], "default": "gemini"}

@app.post("/api/decks")
async def create_deck(req: CreateRequest, _: None = Depends(require_token)):
    try:
        prompt = f"""Tạo bài PowerPoint hoàn chỉnh về chủ đề: {req.topic}
Số lượng: khoảng {req.slide_count} slide (không vượt quá).
Đối tượng: {req.audience}.
Phong cách thiết kế: {req.style}.
Nội dung cần có tiêu đề, các gạch đầu dòng ngắn, ghi chú thuyết trình cho từng slide.
Ưu tiên tính chính xác, mạch lạc, có ví dụ thực tế và phần kết luận."""
        raw = await ask(req.provider, prompt)
        deck = parse_deck(raw, req.topic, req.slide_count)
        deck_id = uuid.uuid4().hex
        path = config.EXPORT_DIR / f"{deck_id}.pptx"
        await create_demo_deck(deck, path, req.style, req.transition)
        return {"id": deck_id, "title": deck["title"], "file": f"/api/decks/{deck_id}/download", "slides": deck["slides"]}
    except Exception as e:
        detail = str(e)
        if hasattr(e, "response") and e.response is not None:
            detail = f"AI provider trả lỗi HTTP {e.response.status_code}: {e.response.text[:600]}"
        raise HTTPException(400, detail)

@app.get("/api/decks/{deck_id}/download")
async def download_deck(deck_id: str, _: None = Depends(require_token)):
    if not deck_id.isalnum() or len(deck_id) != 32:
        raise HTTPException(404, "Không tìm thấy tệp")
    path = config.EXPORT_DIR / f"{deck_id}.pptx"
    if not path.is_file():
        raise HTTPException(404, "Không tìm thấy tệp")
    return FileResponse(path, filename=f"DUY_KHANH_{deck_id[:8]}.pptx",
        media_type="application/vnd.openxmlformats-officedocument.presentationml.presentation")
