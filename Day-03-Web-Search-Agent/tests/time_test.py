import time
from src.pipeline.search_pipeline import SearchPipeline
from src.synthesis.synthesizer import ResearchSynthesizer

t = time.time()
results = SearchPipeline().run("Latest developments in AI", 5)
print("search+extract:", round(time.time() - t, 1), "s")

t = time.time()
ResearchSynthesizer().synthesize("Latest developments in AI", results)
print("LLM:", round(time.time() - t, 1), "s")