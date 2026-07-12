# GeoWave

AI geographic cinematographer for **Google Earth Studio**.

Phase 1a primary scenario: **Cycling downtown** (Picnic Lookout → Arguello & Geary).  
Backup: **Yosemite wingsuit**. Planning docs: `instruction/00_index.md`.

## Stack

- Python 3.11+ / **uv** / **FastAPI** / **Pydantic** / **pytest**
- React + Vite frontend (thin status UI)
- Sponsor adapters: H Company (`DesktopExecutor`), NemoClaw (`ValidationPort`, mandatory + local fallback)

## Quick start

```bash
uv sync --extra dev
uv run geowave init --scenario cycling_downtown
uv run uvicorn geowave.api.app:app --reload
uv run pytest
```

Frontend (optional stub):

```bash
cd frontend
npm install
npm run dev
```

## Secrets

Copy `.env.example` → `.env`. **No API keys needed for Prompt 1.**  
Add keys when you reach live research/Maps/DEM (~Prompt 3) and H Company / NemoClaw (~Prompts 5–6).

## Layout

See `instruction/repository_structure.md`. Package code lives in `src/geowave/`.
