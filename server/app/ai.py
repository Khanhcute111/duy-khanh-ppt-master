import json
import re
import httpx
from . import config

SYSTEM_INSTRUCTION = """Bạn là chuyên gia thiết kế bài thuyết trình PowerPoint chuyên nghiệp.
Chỉ trả về JSON hợp lệ, không Markdown, theo cấu trúc:
{"title":"...","subtitle":"...","slides":[{"title":"...","bullets":["..."],"notes":"..."}]}
Viết bằng tiếng Việt tự nhiên. Mỗi slide có 2-5 ý ngắn, có số liệu thì không bịa số liệu; nếu thiếu dữ liệu hãy ghi rõ là nhận định/ước tính hoặc bỏ qua. Tạo mở bài, nội dung có logic, ví dụ/ứng dụng và kết luận. Không tạo slide trống."""

async def ask(provider: str, prompt: str) -> str:
    provider = provider.lower()
    if provider in ("openai", "compatible"):
        if provider == "openai":
            key, base, model = config.OPENAI_API_KEY, "https://api.openai.com/v1", config.OPENAI_MODEL
        else:
            key, base, model = config.COMPAT_API_KEY, config.COMPAT_BASE_URL, config.COMPAT_MODEL
        if not key or not base or not model:
            raise ValueError("Chưa cấu hình API key/base URL/model cho nhà cung cấp này.")
        headers = {"Authorization": f"Bearer {key}"}
        body = {"model": model, "messages": [{"role": "system", "content": SYSTEM_INSTRUCTION}, {"role": "user", "content": prompt}], "temperature": 0.7}
        async with httpx.AsyncClient(timeout=180) as client:
            r = await client.post(base.rstrip("/") + "/chat/completions", headers=headers, json=body)
            r.raise_for_status()
            return r.json()["choices"][0]["message"]["content"]
    if provider == "gemini":
        if not config.GEMINI_API_KEY:
            raise ValueError("Chưa cấu hình GEMINI_API_KEY trên Render.")
        # Gemini 2.5 Flash is no longer available to some new API users;\n        # transparently upgrade the legacy default to the currently suggested model.\n        model = config.GEMINI_MODEL.strip()\n        if model in ("", "gemini-2.5-flash"):\n            model = "gemini-3.5-flash-lite"\n        url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
        payload = {"systemInstruction": {"parts": [{"text": SYSTEM_INSTRUCTION}]}, "contents": [{"parts": [{"text": prompt}]}], "generationConfig": {"temperature": 0.7, "responseMimeType": "application/json"}}
        async with httpx.AsyncClient(timeout=180) as client:
            r = await client.post(url, params={"key": config.GEMINI_API_KEY}, json=payload)
            r.raise_for_status()
            return r.json()["candidates"][0]["content"]["parts"][0]["text"]
    raise ValueError("Nhà cung cấp không được hỗ trợ.")

def parse_deck(raw: str, topic: str, slide_count: int) -> dict:
    text = raw.strip()
    text = re.sub(r"^\`\`\`(?:json)?\s*|\s*\`\`\`$", "", text, flags=re.I)
    data = json.loads(text)
    slides = data.get("slides")
    if not isinstance(slides, list) or not slides:
        raise ValueError("AI không trả về danh sách slide hợp lệ.")
    cleaned = []
    for item in slides[:slide_count]:
        if not isinstance(item, dict):
            continue
        title = str(item.get("title", "")).strip()[:180]
        bullets = item.get("bullets", [])
        if not title:
            continue
        if not isinstance(bullets, list):
            bullets = [str(bullets)]
        cleaned.append({"title": title, "bullets": [str(x).strip()[:500] for x in bullets[:5] if str(x).strip()], "notes": str(item.get("notes", ""))[:2000]})
    if not cleaned:
        raise ValueError("Không có slide nào hợp lệ.")
    return {"title": str(data.get("title") or topic)[:180], "subtitle": str(data.get("subtitle") or "Tạo bởi DUY KHÁNH PPT MASTER")[:240], "slides": cleaned}
