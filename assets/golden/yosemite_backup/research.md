# Yosemite wingsuit — Research Report (golden fixture)

Scenario: `yosemite_backup`  
Mode: Demo golden pack  
Source geometry: `route.kmz` (gx:Tour LookAt playlist; altitudes in file are 0 → treat as missing)

## Story

Backup judging path: wingsuit-style flight from the Clouds Rest ridge area toward Yosemite Valley entrance / Tunnel View corridor. Dramatic valley reveal; Follow Trail + F1-drone relative camera language.

Cinematic references:

1. **F1 race drone** — target along path; camera bearing switches (rear chase → CW front → high reverse → optional CCW).
2. **First-person** — referenced style for a possible POV insert; golden 30s plan stays third-person drone-led.

## Path summary (from KMZ subsample)

| | Lat | Lon |
|--|-----|-----|
| Start (LookAt 0) | 37.76795 | -119.48957 |
| Mid | ~37.7479 | ~-119.5875 |
| End (LookAt last) | 37.71776 | -119.68056 |

KMZ tour wall-clock in source is much longer than 30s; golden camera plan **compresses** the story to **30 seconds**.

## Risks

- Steep granite / cliff proximity → clearance must use elevation fixture / DEM before any Studio apply.
- LookAt altitude=0 in KMZ → do not trust as MSL; use `elevation_profile.json` synthetic / later DEM.

## Duration

Target animation: **30 seconds**.
