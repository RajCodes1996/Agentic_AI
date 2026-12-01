import os

import ollama
from google import genai
from google.genai import types
from dotenv import load_dotenv

load_dotenv()

_CPU = os.cpu_count() or 4
_gemini_client = None


def _get_gemini():
    global _gemini_client
    if _gemini_client is None:
        key = os.getenv("GEMINI_API_KEY")
        if not key:
            raise ValueError("GEMINI_API_KEY is missing from .env")
        _gemini_client = genai.Client(api_key=key)
    return _gemini_client


def _gemini_generate(prompt: str) -> str:
    client = _get_gemini()
    model = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")

    base = {"max_output_tokens": 1500, "temperature": 0.3}

    # Try with thinking disabled (fast); fall back if the model rejects it.
    try:
        config = types.GenerateContentConfig(
            **base,
            thinking_config=types.ThinkingConfig(thinking_budget=0),
        )
        response = client.models.generate_content(
            model=model, contents=prompt, config=config
        )
    except Exception:
        response = client.models.generate_content(
            model=model,
            contents=prompt,
            config=types.GenerateContentConfig(**base),
        )

    if not response.text:
        raise RuntimeError("The cloud model returned an empty response.")
    return response.text


def _ollama_generate(prompt: str) -> str:
    # Threads: configurable via .env (OLLAMA_THREADS), default leaves 2 cores free.
    threads = int(os.getenv("OLLAMA_THREADS", max(1, _CPU - 2)))

    response = ollama.chat(
        model=os.getenv("OLLAMA_MODEL", "qwen2.5:0.5b"),
        messages=[{"role": "user", "content": prompt}],
        keep_alive="30m",
        options={
            "num_thread": threads,
            "num_ctx": 2048,
            "num_predict": 250,
            "temperature": 0.3,
        },
    )
    return response.message.content


def generate_response(prompt: str, provider: str) -> str:
    if provider == "ollama":
        return _ollama_generate(prompt)
    if provider == "gemini":
        return _gemini_generate(prompt)
    raise ValueError(f"Unsupported LLM provider: {provider}")