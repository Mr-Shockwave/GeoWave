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
uv run geowave plan project/<your-project>          # live if OPENAI_API_KEY set
uv run geowave plan project/<your-project> --fixture
uv run geowave compile project/<your-project>       # recompile keyframes only
uv run geowave demo --scenario cycling_downtown   # Prompt 9 E2E (fixture + dry-run)
uv run geowave serve                                # FastAPI :8000 for the UI
# other terminal:
cd frontend && npm install && npm run dev           # Vite :5173 (proxies /api)
uv run pytest
```

`plan` defaults to **live** when an LLM is configured (`OPENAI_API_KEY`, or `HCOMPANY_BASE_URL` if native chat exists). Use `--fixture` for offline golden packs.

`geowave demo` defaults to **fixture + dry-run** for stable judging rehearsal. See `scripts/demo_e2e.md`.

**Judging (Prompt 10):** timed talk track in `scripts/judging_1m30.md`; drop backup screen recordings in `assets/recordings/`. Camera iterate without full re-plan: `uv run geowave retune <project> --dense --altitude-boost 5`.

### Thin UI (Prompt 8)

Project / Review / Settings tabs. **Run golden primary** calls `POST /runs` (orchestrator plan + execute). Polls `/ui/bootstrap` every 1.5s. Cancel stops between stages. Phase 2 teasers are visible but disabled.

## Elevation (Prompt 3)

**Primary — Terrarium DEM tiles** (default AWS URL, **no key**):

`MAPLIBRE_DEM_URL=https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{z}/{x}/{y}.png`

Fetches z/x/y PNGs, decodes Terrarium RGB → meters, samples each route point.

**Fallback — Open-TopoData** (public API usually **no key**):

```env
OPENTOPODATA_URL=https://api.opentopodata.org/v1/ned10m
OPENTOPODATA_API_KEY=   # only if your hosted instance requires it (sent as ?key=)
```

If both fail, golden `elevation_profile.json` is used.

## Secrets

Copy `.env.example` → `.env`.

- **Prompt 3 live:** `OPENAI_API_KEY` (until H Company native LLM URL is set)
- **Prompt 5 desktop:** install [HoloDesktop CLI](https://hub.hcompany.ai/holo-desktop-cli), `holo login`, see `scripts/holo_warm_session_runbook.md`
- **Prompt 6 validation:** Docker-free NemoClaw-shaped gate — `scripts/nemoclaw_docker_free.md`. Optional free `NVIDIA_API_KEY` from build.nvidia.com
- **Not required for Decision agents:** Google Maps / Search keys (Holo/My Maps in browser)

## Layout

See `instruction/repository_structure.md`. Package code lives in `src/geowave/`.
