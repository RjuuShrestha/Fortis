# Troubleshooting log

Machine: Windows laptop, AMD Ryzen 5 4600H, 7 GB RAM, NVIDIA GTX 1650 Ti. Python 3.13 in a virtual environment.
Date of entries: 2026-12-15.

## Problems found

| # | Symptom | Cause / action | Status |
|---|---------|----------------|--------|
| 1 | `setup.ps1` stopped at line 76 with `NativeCommandError` after a pip warning ("Skipping llama_cpp_python as it is not installed"). | Script was run in Windows PowerShell. Re-running with PowerShell 7 (`pwsh`) got past it. | Worked around |
| 2 | CUDA build of the engine failed, so setup fell back to the CPU build. | Not yet investigated. | Open |
| 3 | Setup self-test: 10 failed, 229 passed (all report-related). The same tests run by hand: 239 passed. | Cause unknown. | Open |
| 4 | App window showed "Fortis Server Failed to Start: Health check failed after retries" with a blank error. | Server worked when started directly. Cause not confirmed. | Open |
| 5 | Chat gave "network error". Server log showed `OSError 0xE06D7363` in `llama_backend_init()`. | Isolated: `llama_backend_init()` alone fails with `0xC000001D` (illegal instruction) on llama-cpp-python 0.3.38. Version 0.3.36 starts correctly. Only 0.3.36 was tried, not the other versions. Pinned 0.3.36 in `setup.ps1` (commit 7f339b3). | Fixed on Windows |
| 6 | Active model was Qwen2.5-Coder-1.5B, not the Qwen3.5 2B I had chosen. The 2B model had not downloaded. | Downloaded 2B from the Model menu. Why the coder model was active is unknown. | Open |
| 7 | Server log: `Torch not compiled with CUDA enabled` while loading the search model. | Installed PyTorch is CPU-only. Fortis fell back to CPU and carried on. | Open |
| 8 | Server process stopped with no visible reason. | Log ended after model load with no error. Cause unknown. | Open |
| 9 | Server contacts huggingface.co on every start, although the README says nothing is sent anywhere. | Requests look like metadata checks. Contents not verified. | To check |

## Baseline (CPU only, llama-cpp-python 0.3.36)

Question: "Explain the OWASP Top 10 for a new web app". Same question each time.

| Run | Model | First words | Full answer |
|-----|-------|-------------|-------------|
| Earlier | Qwen2.5-Coder 1.5B (not the intended model) | 50 sec | 2 min 2 sec |
| 1 (cold) | Qwen3.5 2B | 27 sec | 2 min 30 sec |
| 2 (warm) | Qwen3.5 2B | 7 sec | 2 min 9 sec |

Answer quality note: the end of the answer refers to "four risks" but lists three actions. Not yet checked against the real OWASP list.

## Not yet done

- `setup.sh` (macOS/Linux) still installs the unpinned engine.
- CUDA engine and CUDA PyTorch not investigated.
