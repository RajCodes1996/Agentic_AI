import os, requests
from dotenv import load_dotenv

load_dotenv()
model = os.getenv("OLLAMA_MODEL", "qwen2.5:0.5b")
r = requests.post("http://127.0.0.1:11434/api/generate", json={
    "model": model, "prompt": "Review this resume: Python developer. " * 100,
    "stream": False, "options": {"num_ctx": 3072, "num_predict": 100}
}, timeout=600).json()

print("model:", model)
for k in ("load_duration", "prompt_eval_duration", "eval_duration", "total_duration"):
    print(k, round(r.get(k, 0) / 1e9, 1), "s")
print("tokens/s:", round(r["eval_count"] / (r["eval_duration"] / 1e9), 1))