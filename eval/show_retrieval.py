import sys
sys.path.insert(0, ".")
sys.stdout.reconfigure(encoding="utf-8")
from core.config import settings
from core import vectorstore
from core.rerank import rerank

q = " ".join(sys.argv[1:]) or "Which OWASP Top 10:2025 category is ranked number 1?"
print("QUESTION:", q)
print("rag_level:", settings.rag_level, "| top_k_framework:", settings.top_k_framework, "| candidate multiplier:", settings.rerank_candidate_multiplier)
if settings.rag_level == "basic":
    hits = vectorstore.query_frameworks(q, settings.top_k_framework)
else:
    hits = vectorstore.query_frameworks_hybrid(q, settings.top_k_framework, settings.rerank_candidate_multiplier)
    print("candidates before rerank:", len(hits))
    hits = rerank(q, hits, settings.top_k_framework)
print("hits sent to the model:", len(hits))
for i, h in enumerate(hits, 1):
    m = h["metadata"]
    print(f"{i}. {m.get('framework')} {m.get('control_id')} ({m.get('version')})")
    print("    ", h["text"][:200].replace("\n", " "))
