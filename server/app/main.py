import uuid
from fastapi import FastAPI, Depends, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field
from .security import require_token
from . import config
from .ai import ask
from .ppt_master_adapter import create_demo_deck

app = FastAPI(title="DUY KHÁNH PPT MASTER API", version="1.0.0")

class CreateRequest(BaseModel):
    topic: str = Field(min_length=3, max_length=5000)
    provider: str = Field(default="openai")
    model_hint: str = Field(default="", max_length=120)

@app.get("/api/health")
async def health():
    return {"ok": True, "app": "DUY KHÁNH PPT MASTER"}

@app.get("/api/providers")
async def providers(_: None = Depends(require_token)):
    return {"providers": ["openai", "gemini", "compatible"]}

@app.post("/api/decks")
async def create_deck(req: CreateRequest, _: None = Depends(require_token)):
    try:
        prompt = (
            "Hãy lập dàn ý bài thuyết trình PowerPoint rõ ràng bằng tiếng Việt. "
            "Mỗi dòng là tiêu đề một slide, tối đa 12 dòng. Chủ đề: " + req.topic
        )
        outline = await ask(req.provider, prompt)
        deck_id = uuid.uuid4().hex
        path = config.EXPORT_DIR / f"{deck_id}.pptx"
        await create_demo_deck(req.topic, outline, path)
        return {"id": deck_id, "file": f"/api/decks/{deck_id}/download", "outline": outline}
    except Exception as e:
        raise HTTPException(400, str(e))

@app.get("/api/decks/{deck_id}/download")
async def download_deck(deck_id: str, _: None = Depends(require_token)):
    if not deck_id.isalnum() or len(deck_id) != 32:
        raise HTTPException(404, "Không tìm thấy tệp")
    path = config.EXPORT_DIR / f"{deck_id}.pptx"
    if not path.is_file():
        raise HTTPException(404, "Không tìm thấy tệp")
    return FileResponse(path, filename=f"DUY_KHANH_{deck_id[:8]}.pptx",
        media_type="application/vnd.openxmlformats-officedocument.presentationml.presentation")
