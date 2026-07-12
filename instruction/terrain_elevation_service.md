# Terrain Elevation Service

Version: Phase 1a.1

Authority: `phase1a_demo_scope.md`

---

# Purpose

Provide authoritative ground elevation so GeoStory can:

1. Build an elevation profile along routes and camera paths
2. Enforce `MIN_CLEARANCE_M` (default 10m) before Studio applies keyframes
3. Understand terrain **shape** (slope, peaks, valleys) for smarter altitude planning and repairs
4. Re-validate after interactive modifications (patch + blend windows)

This service is **our backend geometry**, not something H Company invents while clicking.

---

# Recommendation (opinion summarized)

**Use MapLibre-compatible DEM tiles as the data source; do not require a full MapLibre GL JS map instance inside the constraint engine.**

| Layer | Best tool |
|---|---|
| Elevation queries for constraints | Dedicated elevation sampler over Terrarium / Mapterhorn (or similar) raster-DEM tiles |
| Path profile + slope stats | Same sampler + polyline densification (e.g. Turf) |
| Optional UI preview of terrain corridor | MapLibre GL JS in the frontend with `raster-dem` + `queryTerrainElevation` |
| Fallback / sparse checks | Open-Meteo Elevation API or Open-TopoData (lower control, fine as backup) |

MapLibre is excellent for **seeing** terrain. For **illegal-move prevention**, prefer a small headless DEM client that:

- fetches tiles by z/x/y
- decodes Terrarium RGB → meters
- bilinear-samples arbitrary lon/lat
- batches points along a path

That avoids headless-browser/WebGL complexity and zoom/pitch quirks of `map.queryTerrainElevation` in a non-visual backend.

If the team already standardizes on MapLibre server-side, a thin wrapper around DEM source APIs is fine — the contract below matters more than the library.

---

# Service contract

## `sample_elevation(points[]) → samples[]`

```yaml
request:
  points:
    - { lon: -82.65, lat: 27.52 }
  options:
    min_zoom: 10
    max_zoom: 14
    include_uncertainty: true

response:
  samples:
    - { lon, lat, elev_m, zoom_used, source, uncertainty_m? }
```

## `profile_polyline(line, spacing_m) → profile`

Densify line every N meters → sample → return:

- `elev_m[]`
- `slope_deg[]` / rise-run
- `min_elev`, `max_elev`
- `peak_indices`
- `clearance_violations[]` given a camera path

## `validate_camera_path(keyframes[], min_clearance_m) → report`

For each keyframe and each segment subsample:

- ground elev
- clearance
- illegal flags
- suggested `safe_altitude_m = elev_m + min_clearance_m + margin`

---

# Artifact: `elevation_profile.json`

Produced in state `ELEVATION_PROFILE`:

```yaml
route_id: route@v1
spacing_m: 50
source: mapterhorn-terrarium
samples: [...]
stats:
  min_elev_m: ...
  max_elev_m: ...
  max_slope_deg: ...
corridor_width_m: 300   # optional lateral samples for orbit/approach
```

Camera Planner consumes this. Constraint engine consumes this + proposed keyframes.

---

# Integration points

```text
ROUTE → ELEVATION_PROFILE → CAMERA_PLAN
                ↓
         CONSTRAINT_CHECK ← also after MOD_BLEND
                ↓
         DESKTOP_APPLY_KEYFRAMES (Studio)
```

Frontend (optional): MapLibre map shows route + colored clearance corridor for the demo.

---

# Clearance rule

```text
clearance(p) = camera_alt_msl(p) - terrain_elev_m(p)
illegal if clearance(p) < MIN_CLEARANCE_M
```

Also subsample segments (not only keyframes). Mountains between two “safe” keyframes are a classic failure mode.

Default `MIN_CLEARANCE_M = 10`. Increase when:

- DEM zoom is coarse
- uncertainty_m is high
- terrain slope is steep

---

# Source choices (Phase 1a)

Preferred order:

1. **Mapterhorn / Terrarium-compatible DEM tiles** (good open raster-dem story with MapLibre)
2. MapTiler / Mapbox terrain-RGB if keys already available
3. Open-Meteo elevation API as fallback for sparse points (not ideal for dense segment collision)

Store `source` + `zoom_used` on every sample for reproducibility.

---

# Failure behavior

| Problem | Behavior |
|---|---|
| Tile fetch fail | retry; then `TERRAIN_SAMPLE_FAIL` |
| Null elevation | treat as unknown → raise altitude margin or needs_human |
| Coarse zoom only | inflate clearance margin |
| Service down on demo day | use cached Milton elevation fixture |

Never silently assume elev=0.

---

# Non-goals

- Photoreal terrain mesh for rendering (Studio already renders Earth)
- Replacing Studio altitude with MapLibre visuals
- Using exaggerated terrain preview values as true MSL (always sample with exaggeration off / raw DEM)
