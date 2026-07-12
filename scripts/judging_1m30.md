# Judging script — GeoWave (~1:30 preferred, ≤2:00 hard)

Judges care about: **demo · video · repo**.  
Philosophy: magic first, architecture last. Modify/blend = **skip** (not shipped).

Authority: choreography here; product truth in `instruction/phase1a_demo_scope.md`.

---

## Pre-flight (T−10 min)

| Check | Command / action |
|-------|------------------|
| Offline spine | `uv run geowave demo --scenario cycling_downtown --fixture` → `COMPLETE` |
| UI (optional) | `uv run geowave serve` + `cd frontend && npm run dev` |
| Golden video | `assets/golden/cycling_downtown/render/final.mp4` on disk |
| Golden ESP | `assets/golden/cycling_downtown/earthstudio/` or `Cycling downtown.esp` |
| Holo warm? | Earth Studio open on primary display; `holo doctor` if attempting live |
| Backup recording | Folder ready: `assets/recordings/` (see README there) |
| Repo tour tab | GitHub / local tree: `src/geowave/`, `assets/golden/`, `project/` |

**Decision at T−5:** live Holo if warm (**A/C**); else dry-run + open ESP + play MP4 + cut to recording if needed — **no apology**.

---

## Talk track (~1:30)

| Time | Say / show | Fallback |
|------|------------|----------|
| **0:00** | One-click: UI **Run golden primary** *or* `geowave demo --fixture` | Pre-run project already open |
| **0:10** | Artifacts appear: research → route → elevation | Golden pack in `assets/golden/cycling_downtown/` |
| **0:20** | “Terrain clearance keeps the drone legal” — show keyframes / clearance | Point at `MIN_CLEARANCE_M` in compile log |
| **0:25** | Validation flash (NemoClaw-shaped / allowlist) | `logs/last_validation.json` |
| **0:35** | Camera: **F1 race drone**, 15s locked — briefly show shot list | `camera_plan.yaml` in project or golden |
| **0:45** | **Studio beat:** live KMZ/import *or* open golden ESP + scrub | Cut to `assets/recordings/` |
| **1:05** | Timeline score (≥80 soft **DEMO_PRESENT**) | Reviews tab / `timeline_review.json` |
| **1:10** | **Play cool MP4** (primary visual) | Same file from golden render |
| **1:20** | **Repo:** Decision agents → compiler → Holo adapter → ValidationPort | `src/geowave/` tree |
| **1:25** | Closer (pick one line below) | — |
| **1:30** | Stop. Leave ESP + MP4 on screen | If running long, hard stop by **2:00** |

### Skip (honest)

- Interactive modify → blend (**not built** — Phase 1a stretch)
- Live cold Google login / cold render
- Dense Lab keyframe apply unless already rehearsed

---

## Architecture closers (use both if time)

**Short:**  
“Decision plans the shot. Terrain constraints keep it legal. H Company drives Earth Studio. Validation gates irreversible actions.”

**Repo-shaped:**  
“Artifacts in `project/` — research, route, elevation, camera, keyframes, reviews — then DesktopExecutor + ValidationPort. ESP is the product; MP4 is the proof.”

---

## Camera fine-tune (before stage, not during)

Research / route already good — iterate camera + compiler only:

```bash
# denser keyframes + slight altitude lift, then re-review
uv run geowave retune project\2026-07-12-cycling-downtown --dense --altitude-boost 5

# Lab dry-run apply path (still mock unless --live-desktop)
uv run geowave execute project\2026-07-12-cycling-downtown --mode lab
```

See also `scripts/demo_e2e.md`, `scripts/holo_warm_session_runbook.md`.

---

## If something breaks mid-demo

| Failure | Do this |
|---------|---------|
| Plan/API error | Open pre-baked `project/…` artifacts; keep talking |
| Validation escalate | Show allowlist story; Demo fallback attaches golden ESP/MP4 |
| Holo flakes | Open golden ESP + play MP4; or play `assets/recordings/` |
| UI down | Terminal `geowave demo` is enough for spine |

Never burn time on retries during judging.
