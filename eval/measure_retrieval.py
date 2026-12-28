import sys, csv
sys.path.insert(0, ".")
sys.stdout.reconfigure(encoding="utf-8")
from core.config import settings
from core import vectorstore
from core.rerank import rerank

KEY = "eval/owasp_questions.csv"
OUT = sys.argv[1] if len(sys.argv) > 1 else "eval/retrieval_results_baseline.csv"

def retrieve(q):
    # Mirrors the framework branch of core/rag.py build_context_block
    k = settings.top_k_framework
    if settings.rag_level == "basic":
        return vectorstore.query_frameworks(q, k)
    hits = vectorstore.query_frameworks_hybrid(q, k, settings.rerank_candidate_multiplier)
    return rerank(q, hits, k)

with open(KEY, encoding="utf-8-sig", newline="") as f:
    rows = list(csv.DictReader(f))

out = []
for r in rows:
    expected = [e.strip() for e in (r.get("expected_ids") or "").split(";") if e.strip()]
    if not expected:
        continue
    hits = retrieve(r["question"])
    owasp = [h["metadata"].get("control_id") for h in hits if h["metadata"].get("framework") == "OWASP_TOP10"]
    found = [e for e in expected if e in owasp]
    out.append({
        "id": r["id"],
        "expected": ";".join(expected),
        "retrieved_owasp": ";".join(owasp),
        "hits_total": len(hits),
        "hits_other_frameworks": len(hits) - len(owasp),
        "recall": round(len(found) / len(expected), 2),
    })

with open(OUT, "w", encoding="utf-8", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(out[0].keys()))
    w.writeheader()
    w.writerows(out)

print("rag_level:", settings.rag_level, "| top_k:", settings.top_k_framework)
for r in out:
    print(r["id"], "expected", r["expected"], "| got", r["retrieved_owasp"] or "none", "| recall", r["recall"], "| other-framework hits", r["hits_other_frameworks"])
n = len(out)
print("questions:", n)
print("mean recall@4:", round(sum(r["recall"] for r in out) / n, 2))
print("full hits (recall = 1):", sum(1 for r in out if r["recall"] == 1), "of", n)
print("share of results from other frameworks:", round(sum(r["hits_other_frameworks"] for r in out) / sum(r["hits_total"] for r in out), 2))
print("saved to", OUT)
