# NemoClaw validation (Prompt 6) — Docker-free path

## Why not full sandbox here?

NVIDIA NemoClaw's OpenShell sandbox typically needs **Docker** (and on Windows, WSL2).
Windows 11 **Home** often cannot run Docker Desktop the same way as Pro.

GeoWave therefore ships a **NemoClaw-shaped ValidationPort**:

1. Demo allowlist policy — `guidelines/validation_demo_policy.yaml`
2. Optional **NVIDIA Build** inference (`NVIDIA_API_KEY`) for ambiguous actions
3. Else OpenAI, else local allowlist fallback

Talk track: “Irreversible actions pass NemoClaw validation (policy + NVIDIA inference); sandbox is the hardening path when Docker is available.”

Full product later: https://github.com/NVIDIA/NemoClaw  
Docs: https://docs.nvidia.com/nemoclaw/user-guide/openclaw/get-started/quickstart

## Demonstrate approval (no Docker)

```powershell
uv run geowave validate execute_demo
uv run geowave validate delete_project
uv run geowave execute project\2026-07-12-cycling-downtown --mode demo
```

Look for `VALIDATION APPROVE` and `logs/last_validation.json`.

## Optional free NVIDIA key

1. Create a key at https://build.nvidia.com (Integrate API)
2. In `.env`:
   ```env
   NVIDIA_API_KEY=nvapi-...
   NEMOCLAW_USE_INFERENCE=1
   VALIDATION_PREFERRED=nemoclaw
   ```
3. Ambiguous actions can be decided by NVIDIA chat; Demo allowlisted actions still Auto Approve without calling the API.

## Install NemoClaw globally or in this project?

**Neither is required for Phase 1a Demo on Windows Home.**

| Approach | When |
|----------|------|
| **In-repo policy (what we use now)** | Always — Demo works offline |
| **Global `nemoclaw` CLI (WSL/Linux + Docker)** | Later, when you have Docker — install **outside** the GeoWave venv (system/WSL), not as a GeoWave package dependency |
| **Inside this project's `.venv`** | Not recommended for the full OpenShell stack |

If you later get Docker + WSL: install NemoClaw **globally in WSL**, then point GeoWave at it via env — do not vendor the whole sandbox inside `uv sync`.
