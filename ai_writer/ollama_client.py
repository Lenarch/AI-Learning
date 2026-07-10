# ollama_client.py
# Ollama REST API istemcisi

import requests
import json
from typing import Generator

OLLAMA_BASE_URL = "http://localhost:11434"
DEFAULT_TIMEOUT  = 5    # saniye (bağlantı kontrolü)
STREAM_TIMEOUT   = 180  # saniye (yanıt üretimi)


def is_ollama_running() -> bool:
    """Ollama sunucusunun çalışıp çalışmadığını kontrol et."""
    try:
        r = requests.get(f"{OLLAMA_BASE_URL}/api/tags", timeout=DEFAULT_TIMEOUT)
        return r.status_code == 200
    except Exception:
        return False


def get_available_models() -> list[str]:
    """İndirilen modellerin listesini döndür."""
    try:
        r = requests.get(f"{OLLAMA_BASE_URL}/api/tags", timeout=DEFAULT_TIMEOUT)
        if r.status_code == 200:
            models = r.json().get("models", [])
            return [m["name"] for m in models]
    except Exception:
        pass
    return []


def chat_stream(
    model: str,
    messages: list[dict],
    temperature: float = 0.7,
    max_tokens: int   = 2048,
) -> Generator[str, None, None]:
    """
    Ollama /api/chat endpoint'ine istek at ve yanıtı token token yield et.
    messages: [{"role": "system"|"user"|"assistant", "content": "..."}]
    """
    url     = f"{OLLAMA_BASE_URL}/api/chat"
    payload = {
        "model":    model,
        "messages": messages,
        "stream":   True,
        "options":  {
            "temperature": temperature,
            "num_predict": max_tokens,
        },
    }

    try:
        with requests.post(url, json=payload, stream=True, timeout=STREAM_TIMEOUT) as resp:
            if resp.status_code != 200:
                yield f"\n\n❌ **Hata {resp.status_code}:** {resp.text}"
                return

            for raw_line in resp.iter_lines():
                if not raw_line:
                    continue
                try:
                    data    = json.loads(raw_line)
                    content = data.get("message", {}).get("content", "")
                    if content:
                        yield content
                    if data.get("done", False):
                        return
                except json.JSONDecodeError:
                    continue

    except requests.exceptions.ConnectionError:
        yield "\n\n❌ **Ollama bağlantısı kurulamadı.** Lütfen Ollama'nın çalıştığından emin olun: `ollama serve`"
    except requests.exceptions.Timeout:
        yield "\n\n⏱️ **Zaman aşımı.** Model yanıt vermedi. Daha küçük bir model veya daha az token deneyin."
    except Exception as exc:
        yield f"\n\n❌ **Beklenmedik hata:** {exc}"


def pull_model(model: str) -> Generator[str, None, None]:
    """Yeni bir model indir (progress stream)."""
    url     = f"{OLLAMA_BASE_URL}/api/pull"
    payload = {"name": model, "stream": True}
    try:
        with requests.post(url, json=payload, stream=True, timeout=600) as resp:
            for raw_line in resp.iter_lines():
                if not raw_line:
                    continue
                try:
                    data = json.loads(raw_line)
                    yield data.get("status", "")
                except json.JSONDecodeError:
                    continue
    except Exception as exc:
        yield f"Hata: {exc}"
