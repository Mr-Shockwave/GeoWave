# Demo E2E dry-run (Prompt 9)

Stable judging rehearsal — **no live Holo required**.

## Offline fixture path (acceptance)

```bash
uv run geowave demo --scenario cycling_downtown --mode demo --fixture
```

Defaults:

| Flag | Default | Meaning |
|------|---------|---------|
| `--fixture` | on | Golden planning (offline) |
| `--live-desktop` | off | Mock/dry-run desktop + validation flash |
| `--mode demo` | demo | Soft gates + golden fallback if CU/validation flakes |
| `--reuse-latest` | on | Reuse latest matching project folder |

Expect:

- `final_stage=COMPLETE`
- `logs/orchestrator.log` + `logs/orchestrator.jsonl`
- NemoClaw-shaped validation approve (allowlist)
- `dry_run=true`

Yosemite backup:

```bash
uv run geowave demo --scenario yosemite_backup --mode demo --fixture
```

## Live planning (optional)

```bash
uv run geowave demo --live-plan
```

Uses LLM when `OPENAI_API_KEY` / H Company URL is configured; still dry-run desktop unless `--live-desktop`.

## Live desktop (optional, not required for Prompt 9 done)

Warm Earth Studio, then:

```bash
uv run geowave demo --fixture --live-desktop
```

Requires `holo` on PATH + login. See `scripts/holo_warm_session_runbook.md`.

## Modes

| Mode | Behavior |
|------|----------|
| `demo` | Import/My Maps path; soft review; golden fallback |
| `lab` | Keyframe apply path; no golden fallback; 1 plan retry |
| `product` | Plan + `artifacts/product_brief.json`; skip desktop |

## UI

Prompt 8 **Run golden primary** still hits `POST /runs`, which now calls the same orchestrator. No UI changes required for Prompt 9.
