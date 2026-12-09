import httpx
from . import config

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
        body = {"model": model, "messages": [{"role": "user", "content": prompt}]}
        async with httpx.AsyncClient(timeout=180) as client:
            r = await client.post(base.rstrip("/") + "/chat/completions", headers=headers, json=body)
            r.raise_for_status()
            return r.json()["choices"][0]["message"]["content"]
    if provider == "gemini":
        if not config.GEMINI_API_KEY:
            raise ValueError("Chưa cấu hình GEMINI_API_KEY.")
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{config.GEMINI_MODEL}:generateContent"
        async with httpx.AsyncClient(timeout=180) as client:
            r = await client.post(url, params={"key": config.GEMINI_API_KEY},
                json={"contents": [{"parts": [{"text": prompt}]}]})
            r.raise_for_status()
            return r.json()["candidates"][0]["content"]["parts"][0]["text"]
    raise ValueError("Nhà cung cấp không được hỗ trợ.")
