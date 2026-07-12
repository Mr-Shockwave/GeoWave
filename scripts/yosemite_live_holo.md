# Yosemite live Holo test (Prompt: ESP + KMZ → FPV)

Cycling My Maps path is **unchanged** (keep for your research/route demo video).  
This runbook is **Yosemite only**.

## Goal

- **Input:** `Yosemite.esp` + `assets/golden/yosemite_backup/route.kmz`
- **Duration:** ~30s
- **Output:** true FPV wingsuit along the trail (not distant zoom-in), points on-path,
  steady descent Clouds Rest **2975 m** → Tunnel View **1400 m**

**Guideline:** `guidelines/yosemite_fpv_studio.md`

**Demo mode** = import KMZ + FPV workflow (zoom close → **last then first** targets → path targets → keep full timeline → ≤5 align loops) + play/save.  
**Lab mode** = also try applying compiled keyframes (harder; try after Demo works).

---

## Pre-flight checklist

- [ ] `holo doctor` / `holo whoami` OK in a **new** PowerShell
- [ ] Google Earth Studio open and signed in on the **primary** display
- [ ] Files exist:
  - `assets\golden\yosemite_backup\route.kmz`
  - `assets\golden\yosemite_backup\Yosemite.esp`
- [ ] No sensitive windows on the primary screen
- [ ] Know stop keys: **Esc Esc** or `holo stop`

---

## Commands (from repo root)

### 1) One-time project + offline plan

```powershell
uv run geowave init --scenario yosemite_backup
# note the printed project path, e.g. project\2026-07-12-yosemite-wingsuit

uv run geowave plan project\<your-yosemite-project> --fixture
```

Or reuse via orchestrator:

```powershell
uv run geowave demo --scenario yosemite_backup --mode demo --fixture --plan-only
```

### 2) Dry-run — inspect the exact Holo task (no mouse)

```powershell
uv run geowave execute project\<your-yosemite-project> --mode demo
```

Read:

- `project\<…>\logs\last_holo_task.txt` — full FPV guidelines
- `project\<…>\logs\last_validation.json` — should be approve

### 3) LIVE Demo (recommended first live test)

```powershell
uv run geowave execute project\<your-yosemite-project> --mode demo --live-desktop
```

Watch Studio: open ESP → import `route.kmz` → zoom to Clouds Rest trail →
**last** then **first** on-trail camera targets (1400 then 2975; wait — UI is slow) →
path-following targets (camera ≠ target) → keep full ~30s timeline (never 1 frame) →
≤5 FPV align passes → play → save.

### 4) Optional — denser FPV numbers, then Lab apply

```powershell
uv run geowave retune project\<your-yosemite-project> --dense --altitude-boost 0
uv run geowave execute project\<your-yosemite-project> --mode lab --live-desktop
```

---

## Iterate if motion is jumpy / off-trail / zoom-only

1. Re-read `last_holo_task.txt` — confirm workflow + 2975/1400 altitudes  
2. Check against `guidelines/yosemite_fpv_studio.md` pass criteria  
3. `retune --dense` → more Lab samples  
4. Re-run Demo first (import+FPV workflow), Lab second  
5. Tighten `demo_task_yosemite_import` / Lab FPV block in `tasks.py` if needed

---

## Stop

- Esc Esc, or `holo stop`, or Ctrl+C in the terminal that launched execute
