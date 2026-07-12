# Golden: yosemite_backup

Prompt: Yosemite wingsuit — Clouds Rest → Tunnel View (**30s**)  
Style: **first-person / POV** (wingsuit along path; steady descent)

## Your drop-in

- `route.kmz` — present locally (gitignored). Parsed into committed `route.json` subsample.
- `Yosemite.esp` — local Earth Studio project (gitignored).

## Pack contents

| Asset | Status |
|-------|--------|
| `route.kmz` | local (you) |
| `Yosemite.esp` | local (you) |
| `route.json` | 24-point subsample from Tour LookAts |
| `research.md` | fixture |
| `elevation_profile.json` | synthetic (KMZ altitudes were 0) |
| `camera_plan.yaml` | 30s first-person shot list |
| `reviews/*` | mid ~80 |
| `earthstudio/` | docs; ESP often at pack root |
| `render/final.mp4` | local only |

## Live Holo

See `scripts/yosemite_live_holo.md` and `guidelines/yosemite_fpv_studio.md`.
Demo: zoom to trail → **last then first** on-path targets (1400→2975; wait for slow UI) →
path targets → keep full timeline (never 1 frame) → ≤5 FPV align → save.
Lab applies compiled keyframes.

## Note

Source KMZ is a `gx:Tour`, not a LineString. LookAt `altitude` values are 0 — treat elevation as missing and use the synthetic profile / later DEM.
