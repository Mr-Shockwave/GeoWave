# Golden: yosemite_backup

Prompt: Yosemite wingsuit — Clouds Rest → Tunnel View (**30s**)  
Styles: **F1 race drone** (primary), **first-person** (referenced)

## Your drop-in

- `route.kmz` — present locally (gitignored). Parsed into committed `route.json` subsample.

## Pack contents

| Asset | Status |
|-------|--------|
| `route.kmz` | local (you) |
| `route.json` | 24-point subsample from Tour LookAts |
| `research.md` | fixture |
| `elevation_profile.json` | synthetic (KMZ altitudes were 0) |
| `camera_plan.yaml` | 30s F1-drone shot list |
| `reviews/*` | mid ~80 |
| `earthstudio/*.esp` | local only |
| `render/final.mp4` | local only |

## Note

Source KMZ is a `gx:Tour`, not a LineString. LookAt `altitude` values are 0 — treat elevation as missing and use the synthetic profile / later DEM.
