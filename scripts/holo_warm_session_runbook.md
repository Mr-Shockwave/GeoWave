# HoloDesktop CLI — warm session runbook (Prompt 5)

## Decision: HoloDesktop CLI (not hosted Computer Use Agents catalog)

- Docs: https://hub.hcompany.ai/holo-desktop-cli
- Embed/Python: https://hub.hcompany.ai/holo-desktop-cli/how-to/embed-with-python
- GeoWave shells out to `holo run "<task>"` via `HoloDesktopExecutor`.

## One-time setup (Windows)

1. Install:
   ```powershell
   irm https://install.hcompany.ai/install.ps1 | iex
   ```
2. New terminal, then:
   ```powershell
   holo --help
   holo login
   holo whoami
   holo doctor
   ```
3. Open **Google Earth Studio** in the browser and sign in.
4. Optional: open **Microsoft Edge** for **Google My Maps** (cycling Demo draws the path here — not Chrome).
5. Keep Studio on the **primary display**.

## Create / refresh Cycling downtown video path

From repo root (after `geowave plan` has run for the project):

```powershell
# Inspect the exact task Holo will receive (also written on dry-run):
uv run geowave execute project\2026-07-12-cycling-downtown --mode demo

# Real desktop control (Studio must be warm):
uv run geowave execute project\2026-07-12-cycling-downtown --mode demo --live-desktop
```

What Demo does for **cycling**:
1. Holo uses **Microsoft Edge** + **Google My Maps** to draw a **cycling** (not car) path Presidio Picnic Lookout → Arguello & Geary (fixed endpoints)
2. Export KMZ
3. Open/overwrite `assets\golden\cycling_downtown\Cycling downtown.esp`
4. Import KMZ (use import-dialog search bar if file not visible), play/scrub, save ESP

Lab (keyframes — may be flaky):

```powershell
uv run geowave execute project\2026-07-12-cycling-downtown --mode lab --live-desktop
```

## Yosemite backup (FPV live test)

Prepared `route.kmz` + `Yosemite.esp`, **first-person** wingsuit, ~30s, steady descent.

**Full checklist:** `scripts/yosemite_live_holo.md`

```powershell
uv run geowave init --scenario yosemite_backup
uv run geowave plan project\<yosemite-project> --fixture
uv run geowave execute project\<yosemite-project> --mode demo
uv run geowave execute project\<yosemite-project> --mode demo --live-desktop
```

Cycling Demo still uses My Maps draw → export → import (unchanged for your research/route video).

## Stop a runaway Holo run

- `Esc` twice quickly, or `holo stop`, or Ctrl+C in the launching terminal.

## Safety

Holo controls the visible desktop. Bound with max-steps/time (GeoWave sets these).
Do not leave sensitive windows open on the primary display during a run.
