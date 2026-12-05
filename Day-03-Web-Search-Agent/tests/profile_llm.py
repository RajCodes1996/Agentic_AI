import ollama

from config.settings import settings
from src.pipeline.search_pipeline import SearchPipeline
from src.synthesis.synthesizer import ResearchSynthesizer

QUERY = "Latest developments in AI"

results = SearchPipeline().run(QUERY, 3)

synth = ResearchSynthesizer()
captured = {}
original = synth.llm_client.generate


def spy(prompt, **kwargs):
    captured["prompt"] = prompt
    return original(prompt, **kwargs)


synth.llm_client.generate = spy
synth.synthesize(QUERY, results)

r = ollama.generate(
    model=settings.OLLAMA_MODEL,
    prompt=captured["prompt"],
    options={"num_ctx": 2048, "num_predict": 350, "num_thread": 2},
)

print("load:          ", round(r["load_duration"] / 1e9, 1), "s")
print("prompt tokens: ", r["prompt_eval_count"], "->",
      round(r["prompt_eval_duration"] / 1e9, 1), "s")
print("output tokens: ", r["eval_count"], "->",
      round(r["eval_duration"] / 1e9, 1), "s")