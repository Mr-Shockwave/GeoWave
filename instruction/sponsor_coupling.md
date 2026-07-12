# Sponsor Coupling Analysis

Version: Phase 1a

Status: Discussion + engineering policy

---

# The problem

The original vision names three sponsors as **core architecture**:

| Sponsor | Proposed role |
|---|---|
| H Company | Computer Use / desktop execution |
| NVIDIA NemoClaw | Validation / irreversible-action gating |
| Gradium | Phase 2 voice / live directing |

**Sponsor coupling** means the product’s types, control flow, and demo success become inseparable from a vendor’s SDK, agent, or policy service.

That is dangerous when:

1. APIs change or are unavailable on demo day
2. Debugging requires their runtime
3. Local dry-runs are impossible
4. Design decisions optimize for sponsor checkboxes instead of the Milton flythrough

---

# What good coupling looks like

Sponsors should be **adapters behind stable interfaces**, not the ontology of the system.

```text
Camera Plan
   ↓
Constraint Engine          ← our code (terrain, envelopes)
   ↓
DesktopExecutor port       ← interface we own
   ├── HCompanyAdapter     ← sponsor implementation
   └── MockExecutor        ← screenshots + fixtures for CI/demo backup
   ↓
Evidence pack

ValidationPort
   ├── LocalAllowlistGate  ← Phase 1a default
   └── NemoClawAdapter     ← optional upgrade
```

If H Company vanished tomorrow, Milton demo should still run on `MockExecutor` + prerecorded capture, and a second adapter could replace CUA later.

---

# H Company — necessary capability, avoidable lock-in

## Must use (capability)
Someone must operate Earth Studio: import KMZ, edit keyframes, save, optionally render.

## Must not bake in
- Prompt text that says “ask H agent to improvise”
- Artifacts that store H-specific trace formats as the only truth
- Orchestrator states named after their product concepts
- Pixel-level plans only their agent understands

## Policy
- Our Layer A ops (`CAMERA_GOTO`, …) are the contract
- H Company executes Layer B/C behind `DesktopExecutor`
- Every run stores **our** `execution_trace.json` (op, args, evidence paths, error codes)
- Demo backup path does not require live H Company

## Coupling risk level
**Medium-high capability dependence, low design lock-in if port exists.**

---

# NemoClaw — valuable later, overweight for Phase 1a

## What it’s good for
Central policy for irreversible actions, audit, auto-approval regimes — strong story for judges.

## Why deep coupling is bad early
- Validation needs are simple for Milton: don’t render/delete without approve; don’t fly illegal poses
- Constraint engine already blocks the dangerous *creative* actions
- If NemoClaw is unreachable, a coupled orchestrator freezes the whole demo

## Policy for Phase 1a (updated)

- Implement `ValidationPort` with:
  - **`NemoClawAdapter` — mandatory** (https://github.com/NVIDIA/NemoClaw); advanced policy strongly recommended
  - **`LocalAllowlistGate` — always present** as fallback when NemoClaw is unreachable
  - irreversible list: recording start, file overwrite, delete, KMZ import, render/export
  - auto vs human from config
- Do **not** let a NemoClaw outage kill Demo Done — fall back to local allowlist, keep adapter wired and preferred
- Talk track still names NemoClaw as the validation sponsor

## Coupling risk level
**Medium if adapter mandatory + fallback present; high if live NemoClaw is the only gate.**

---

# Gradium — correctly deferred, keep it that way

Phase 2 only. No types, states, or frontend dependencies in Phase 1a.

---

# Demo-day coupling matrix

| Dependency | Live demo | Backup replay | CI dry-run |
|---|---|---|---|
| Our orchestrator + artifacts | required | required | required |
| Constraint + terrain | required | required (replay audit) | required (unit tests) |
| H Company live CUA | best | optional | mocked |
| NemoClaw | required adapter (preferred live) | local allowlist fallback | mocked + adapter unit tests |
| Earth Studio | best | optional (recording) | mocked screenshots / fixture ESP |
| Network research | best | cached Milton research fixture | fixture |

**Rule:** a judge-facing failure mode must never be “sponsor X was down.”

---

# Product vs narrative tension

Hackathon narrative wants:

> H Company operates desktop; NemoClaw validates; we learn and approve.

Engineering reality for Milton MVP wants:

> Constraints + Earth Studio keyframes + modify/blend; sponsors as plug-ins.

Both can be true if the **talk track** names sponsors and the **code path** can run without them.

Recommended talk track:

1. Show Cycling downtown flythrough magic
2. Show constraint rejection of a suicidal hill skim
3. Show artifact trail
4. Then: “Execution via H Company adapter; policy via NemoClaw (local allowlist fallback)”

Not: “The system is H Company.”

---

# Concrete construction rules

1. No sponsor SDKs imported from `orchestrator/` core
2. `tools/hcompany/` and `tools/nemoclaw/` are adapters only
3. Schemas never require sponsor trace IDs (optional metadata allowed)
4. `DRY_RUN=1` executes cycling_downtown path with fixtures
5. Phase 1a Definition of Done **includes** “NemoClaw adapter wired behind ValidationPort”
6. Phase 1a Definition of Done does **not** require advanced NemoClaw features on stage
7. Phase 1a Definition of Done does include “illegal terrain move blocked in unit test”
8. Phase 1a Definition of Done does include “local allowlist fallback keeps Demo alive if NemoClaw is down”

---

# Decision summary

| Question | Answer |
|---|---|
| Do we need desktop CU capability? | Yes |
| Must that capability be H-branded in core? | No — adapter |
| Do we need irreversible-action gating? | Yes |
| Must that be NemoClaw on day one? | **Adapter mandatory**; live advanced policy strongly recommended; local allowlist fallback required |
| Is sponsor coupling the main technical risk? | No — Earth Studio keyframe control + terrain constraints are |
| Is sponsor coupling the main *demo reliability* risk? | Yes, if live-path hard-requires them |
