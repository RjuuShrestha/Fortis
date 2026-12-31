import sys, json, os
sys.path.insert(0, ".")
sys.stdout.reconfigure(encoding="utf-8")
from core.frameworks import _FILES, _DIR
from core.vectorstore import seed_framework_chunks

for fw, fn in _FILES.items():
    with open(os.path.join(_DIR, fn), encoding="utf-8") as f:
        entries = json.load(f)
    seed_framework_chunks(fw, entries, force=True)
    print("reseeded", fw, len(entries))
