# Cycling downtown — Research Report (golden fixture)

Scenario: `cycling_downtown`  
Mode: Demo golden pack  
Confidence: medium (public approximate coordinates; refine with live agent / user override)

## Story

A short downhill bicycle run through the Presidio toward the Richmond edge of San Francisco: start at a Presidio picnic lookout with Pacific / Gate views, finish at the urban junction of Arguello Blvd & Geary Blvd.

Cinematic references for this trail (Phase 1a planner styles):

1. **F1 race drone** — target tracks the rider/path; camera orbits relative bearing (back→front clockwise, top transition front→back, optional counterclockwise).
2. **First-person** — optional later beat; not required in the 15s golden plan.

## Endpoints (agent-testable approximations)

| Waypoint | Lat | Lon | Notes |
|----------|-----|-----|-------|
| Picnic Lookout / Immigrant Point area (Presidio) | 37.7986 | -122.4780 | Start overlook; replace with precise pin when available |
| Arguello Blvd & Geary Blvd | 37.7810 | -122.4585 | End junction |

Override file (optional, later): `endpoints.override.json` with exact user pins.

## Suggested camera targets

- Start reveal: Golden Gate / Marin headlands if visible from lookout
- Mid: Presidio tree canopy + road ribbon
- End: Geary corridor / urban arrival

## Route notes

- Live Demo prefers **H Company** to generate/import the path KMZ.
- This golden pack ships `route.json` as a straight-ish downhill polyline for offline tests only.
- Duration target: **15 seconds**.

## Risks

- Trees / buildings may occlude low AGL moves → keep clearance ≥ `MIN_CLEARANCE_M`.
- Do not skim hillsides on the Presidio descent.
