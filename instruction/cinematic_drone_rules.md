# Cinematic Drone Rules (Phase 1a static guidelines)

Version: Phase 1a

Status: Seed file — replace/expand with citations from authoritative manuals before demo freeze

---

# How this file is used

1. Injected into Camera Planner system prompt
2. Mapped into numeric envelopes in the constraint engine
3. Never auto-edited during a run

If prompt and code disagree, **code wins**.

---

# Safety / terrain

- Never plan camera altitude below terrain elevation + clearance floor
- Default clearance floor: 10m AGL (raise in mountains / dense elevation error)
- Sample terrain along path segments, not only endpoints
- Do not skim ridges for drama
- If unsure of elevation quality, go higher — not lower

---

# Motion envelopes (initial numeric targets)

These are starting points to encode in code:

- `MIN_CLEARANCE_M = 10`
- `MAX_TILT_DEG = 80`
- `MAX_HEADING_DELTA_PER_POSE_DEG = 45` (demo pose spacing)
- `MAX_ALT_DELTA_PER_POSE_M = 800`
- Prefer 3–6 poses for Milton demo, not 20

Tune after first real Pro flights.

---

# Cinematic principles (prompt-facing)

- Reveal before detail: establish gulf/overview before landfall close-up
- One intention per move: approach, orbit, or reveal — not all at once
- Hold altitude during orbit samples
- Ease implied by pose spacing; no whip pans
- Keep subject (track / coastline / landfall zone) readable in frame
- End on a stable, readable frame

Yosemite FPV (`yosemite_backup`) — see `guidelines/yosemite_fpv_studio.md`:

- Close trail view at Clouds Rest before authoring points (not distant zoom-only framing)
- Track points on trail; create **last** camera target (Tunnel View ~1400 m) **before** **first** (Clouds Rest ~2975 m); target UI is slow — wait
- Never shrink timeline / video view to 1 frame (preview must remain possible)
- Path-following / turn targets; camera must not coincide with its look-at target
- Align loop ≤5 until FPV matches the path

---

# Sources to incorporate next

Replace this seed with distilled rules + citations from:

- FAA / drone safety summaries relevant to cinematic flight distances (adapt as *virtual camera* envelopes, not legal drone ops)
- Standard aerial cinematography references (establishing shot, orbit, reveal, parallax)
- Any internal hackathon-chosen “authoritative online manuals” list

Add a `sources:` section with URLs when locked.
