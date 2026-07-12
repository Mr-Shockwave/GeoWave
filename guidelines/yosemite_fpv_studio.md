# Yosemite FPV Studio workflow (H Company CU)

Version: Phase 1a — seeded from live Holo feedback (round 2)  
Scenario: `yosemite_backup` (Clouds Rest Peak → Tunnel View)  
Status: Read-only guideline; inject into Holo Demo/Lab tasks

---

## Why this exists

Live runs often produced:

- a distant zoom-in instead of true first-person / FPV
- track / keyframe points off the trail
- very long stalls while opening / creating camera targets (especially first and last)
- collapsing the timeline / video view to **1 frame**, which makes preview impossible

This workflow forces: locate the trail closely → create **last** camera target before **first** → path-following targets → keep full-duration timeline for preview → short FPV align loop.

---

## Fixed story endpoints

| Role | Place | Camera altitude (MSL) |
|------|--------|------------------------|
| Start / first point | Clouds Rest / Clouds Rest Peak | **2975 m** |
| Finish / last point | Tunnel View | **1400 m** |

Do not move these places. If UI search fails, retry the same names — never substitute a different peak or overlook.

---

## Camera-target UX (critical)

Earth Studio camera-target controls are **slow**. Expect long waits when:

- opening the camera-target UI
- creating the **last** target (often slowest)
- creating the **first** target

Do **not** spam clicks, reopen the panel repeatedly, or abandon the step. Wait for each create to finish before starting the next.

### Creation order (mandatory)

1. Create the **LAST** camera target first (Tunnel View, ~1400 m).
2. Only after that target exists, create the **FIRST** camera target (Clouds Rest / Clouds Rest Peak, ~2975 m).

**The first camera target must be created after the last camera target was created.** Reversing this order has caused long stalls and broken setup.

---

## Timeline / preview (critical)

- Keep the project / timeline duration near the full demo length (~**30 s**).
- **Never** drag, shrink, or set the video / timeline view down to **1 frame**.
- A 1-frame timeline makes Play/preview impossible — leave enough span to scrub and watch the flight.

---

## Workflow (Studio CU)

### 1) Zoom into the trail start

- Search / navigate to **Clouds Rest** or **Clouds Rest Peak**.
- Zoom until the trail / ridge path is clearly readable (close trail view, not a regional overview).
- Confirm the imported KMZ path is visible and aligns with terrain features.

### 2) Place last, then first camera targets (on trail)

Order matters — **last before first**:

1. **Last target / point:** on the trail at Tunnel View, altitude **1400 m**. Wait until create finishes.
2. **First target / point:** on the trail at Clouds Rest / Clouds Rest Peak, altitude **2975 m**. Wait until create finishes.

Both must sit **on the trail / path**, not floating beside it. Travel direction is downhill toward Tunnel View.

### 3) Fit the real path (not a straight line)

The flight is a curved wingsuit line. Prefer one of:

- a **moving camera target** that advances along the imported path, or
- **extra targets / track points at midpoints and major turns** along the path

Rules:

- Track points stay **on the trail** (snap to path / KMZ), never off-trail shortcuts.
- Camera **position** stays on (or very slightly above) the path looking forward.
- Camera **view must never coincide with a camera target** — target stays ahead on the path; camera does not sit on top of its look-at point.
- No orbit / chase-drone / top-down map spin. FPV only.

### 4) Align loop (max 5 iterations)

Until FPV is mostly aligned with the path, or 5 passes are used:

1. Play or scrub the **full** timeline (not a 1-frame stub).
2. Note segments where heading leaves the trail, points sit off-path, or the view is only a zoom-in (not POV).
3. Nudge on-trail points / forward targets / mild pitch; keep altitudes descending ~2975 → ~1400.
4. Re-check: path ahead readable, fluent descent, camera ≠ target.

Stop when motion reads as first-person along the trail, or after 5 iterations (save best so far).

---

## Pass criteria (demo)

- Start recognizable as Clouds Rest area; end toward Tunnel View / valley entrance
- Points and motion follow the trail curvature (not a straight chord)
- Feels FPV / wingsuit, not a distant zoom or side chase
- Steady altitude descent; no snap jumps
- Camera never sits on its target
- Last camera target created before first; timeline still ~full duration (previewable)

---

## Related

- Holo task text: `src/geowave/tools_hcompany/tasks.py` → `demo_task_yosemite_import`
- Live checklist: `scripts/yosemite_live_holo.md`
- Universal cinematic seed: `instruction/cinematic_drone_rules.md`
