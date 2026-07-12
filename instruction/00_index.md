# Instruction Index

Version: Phase 1a hybrid (MS-GeoWave)

Start here. This folder is the canonical planning source until promoted into `docs/`.

---

# Doc authority order

When documents disagree, prefer the higher entry:

1. `phase1a_demo_scope.md` — binding MVP construction scope
2. `state_machine.md` — legal states and transitions
3. Runtime contracts (equal peer level):
   - `desktop_execution_contract.md`
   - `interactive_modification.md`
   - `terrain_elevation_service.md`
   - `error_taxonomy.md`
4. Broader Phase 1 docs (`project_vision.md`, `phase1_implementation.md`, agent/tool/artifact specs, …)
5. Demo reliability docs (`demo_strategy.md`, golden packs under `assets/golden/`)
6. Phase 2 docs (`phase2_roadmap.md` — includes Phase 1a harden-beyond-MVP items; Gradium / multi-app directing)

---

# Reading paths

## Build the Cycling downtown Studio path

1. `phase1a_demo_scope.md`
2. `state_machine.md`
3. `terrain_elevation_service.md`
4. `desktop_execution_contract.md`
5. `interactive_modification.md`
6. `error_taxonomy.md`
7. `cinematic_drone_rules.md`
8. `sponsor_coupling.md`

## Judging / demo day

1. `demo_strategy.md`
2. `phase1_implementation.md` (Demo / Lab / Product modes)
3. `project_vision.md`
4. Golden packs: keep live path preferred; backups mandatory

## System shape

1. `system_architecture.md`
2. `repository_structure.md`
3. `agent_specifications.md` / `tool_specifications.md` / `artifact_specifications.md`
4. `frontend_specification.md`
5. `review_engine.md` / `guidelines.md` / `memory_system.md` / `camera_language.md`

---

# Hybrid decisions (this branch)

| Topic | Decision |
|---|---|
| Primary deliverable | **Google Earth Studio project (ESP)** — mandatory |
| Secondary deliverable | Cool **MP4** — important; golden pre-render allowed in Demo mode |
| Demo reliability | Keep golden packs, Yosemite backup, Live-vs-Guaranteed table |
| Validation | `ValidationPort`: **NemoClaw adapter mandatory**; local allowlist fallback if unreachable; advanced NemoClaw usage strongly recommended |
| Primary scenario | `cycling_downtown` — Picnic Lookout → Arguello & Geary; backup `yosemite_backup` |
| Sponsors | Adapters behind ports — see `sponsor_coupling.md` |
| Terrain | Constraint engine + DEM service before any Studio keyframe apply |
