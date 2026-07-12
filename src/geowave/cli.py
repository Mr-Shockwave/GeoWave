from __future__ import annotations

from enum import Enum
from pathlib import Path
from typing import Optional

import typer
from rich import print

from geowave.config import get_settings
from geowave.models.common import RunMode, ScenarioId
from geowave.project.init import init_project

app = typer.Typer(help="GeoWave CLI", no_args_is_help=True)


class ScenarioOption(str, Enum):
    cycling_downtown = "cycling_downtown"
    yosemite_backup = "yosemite_backup"
    lab = "lab"


class ModeOption(str, Enum):
    demo = "demo"
    lab = "lab"
    product = "product"


@app.command("init")
def init_cmd(
    scenario: ScenarioOption = typer.Option(
        ScenarioOption.cycling_downtown,
        help="Golden / lab scenario id",
    ),
    mode: ModeOption = typer.Option(ModeOption.demo, help="Demo / Lab / Product"),
    title: Optional[str] = typer.Option(None, help="Override project title"),
    prompt: Optional[str] = typer.Option(None, help="Override user prompt"),
    root: Optional[Path] = typer.Option(None, help="Projects root (default: project/)"),
) -> None:
    """Create a versioned project folder and project_config artifact."""
    settings = get_settings()
    project_root = root or settings.geowave_project_root
    project_dir, config = init_project(
        project_root,
        scenario_id=ScenarioId(scenario.value),
        mode=RunMode(mode.value),
        title=title,
        prompt=prompt,
    )
    print(f"[green]Initialized[/green] {project_dir}")
    print(f"  scenario={config.scenario_id.value} mode={config.mode.value}")
    print(f"  prompt={config.prompt}")


@app.command("plan")
def plan_cmd(
    project: Path = typer.Argument(..., help="Path to project directory from geowave init"),
    fixture: bool = typer.Option(
        False,
        "--fixture",
        help="Force golden fixtures (ignore live keys)",
    ),
    live: bool = typer.Option(
        False,
        "--live",
        help="Force live agents (requires OPENAI_API_KEY or HCOMPANY_BASE_URL)",
    ),
) -> None:
    """Research → Route → Elevation → Camera → Keyframes. Live by default when LLM keys exist."""
    from geowave.agents.pipeline import run_plan

    if fixture and live:
        raise typer.BadParameter("Use only one of --fixture or --live")

    result = run_plan(project, force_fixture=fixture, force_live=live)
    mode = "LIVE" if result.live else "FIXTURE"
    print(f"[green]Plan complete[/green] ({mode})" + (f" llm={result.llm_name}" if result.llm_name else ""))
    print(f"  research:   {result.research_path}")
    print(f"  route:      {result.route_path}")
    print(f"  elevation:  {result.elevation_path}")
    print(f"  camera:     {result.camera_path}")
    print(f"  keyframes:  {result.keyframes_path}")
    print(f"  studio_ops: {result.studio_ops_path}")
    t = result.timeline_review
    v = result.video_review
    print(
        f"  timeline:   {result.timeline_review_path} "
        f"score={t.overall_score:.1f} [{t.gate_label}] (≥80 DEMO_PRESENT)"
    )
    print(
        f"  video:      {result.video_review_path} "
        f"score={v.overall_score:.1f} [{v.gate_label}]"
    )


@app.command("review")
def review_cmd(
    project: Path = typer.Argument(..., help="Path to project directory"),
    fixture: bool = typer.Option(
        False,
        "--fixture",
        help="Force heuristic scoring (no LLM)",
    ),
) -> None:
    """Score timeline + video (LLM preferred; soft numeric thresholds)."""
    from geowave.agents.review import run_review

    t_path, v_path, timeline, video = run_review(project, prefer_llm=not fixture)
    print("[green]Review complete[/green]")
    print(
        f"  timeline: {t_path}  overall={timeline.overall_score:.1f} "
        f"gate={timeline.gate_label}  retry={timeline.retry_recommended}"
    )
    print(
        f"  video:    {v_path}  overall={video.overall_score:.1f} "
        f"gate={video.gate_label}"
    )
    if timeline.problems:
        print("  problems:")
        for p in timeline.problems[:5]:
            print(f"    - {p}")
    if timeline.suggestions:
        print("  suggestions:")
        for s in timeline.suggestions[:5]:
            print(f"    - {s}")


@app.command("compile")
def compile_cmd(
    project: Path = typer.Argument(..., help="Path to project directory"),
) -> None:
    """Compile latest camera/route/elevation into keyframes.json + studio_ops."""
    from geowave.agents.compile import run_compile

    keyframes_path, ops_path = run_compile(project)
    print("[green]Compile complete[/green]")
    print(f"  keyframes:  {keyframes_path}")
    print(f"  studio_ops: {ops_path}")


@app.command("validate")
def validate_cmd(
    action: str = typer.Argument(..., help="Action id, e.g. execute_demo / delete_project"),
    reason: str = typer.Option("", help="Optional reason"),
) -> None:
    """Demonstrate NemoClaw-shaped ValidationPort (approve / reject / escalate)."""
    from geowave.ports import ValidationRequest
    from geowave.validation import build_validation_port

    result = build_validation_port().evaluate(
        ValidationRequest(action=action, reason=reason, irreversible=True)
    )
    color = {
        "approve": "green",
        "reject": "red",
        "escalate": "yellow",
    }.get(result.decision.value, "white")
    print(f"[{color}]VALIDATION {result.decision.value.upper()}[/{color}]")
    print(f"  adapter:  {result.adapter}")
    print(f"  fallback: {result.fallback_used}")
    print(f"  message:  {result.message}")


@app.command("execute")
def execute_cmd(
    project: Path = typer.Argument(..., help="Path to project directory"),
    mode: str = typer.Option(
        "demo",
        "--mode",
        help="demo = My Maps/KMZ import+play+save; lab = apply compiled keyframes",
    ),
    live_desktop: bool = typer.Option(
        False,
        "--live-desktop",
        help="Force real HoloDesktop (ignores DRY_RUN=1). Requires `holo` on PATH + login.",
    ),
) -> None:
    """Validate (NemoClaw-shaped) then run HoloDesktop against Earth Studio."""
    from geowave.agents.desktop import run_execute

    if mode not in {"demo", "lab"}:
        raise typer.BadParameter("mode must be demo or lab")

    result = run_execute(
        project,
        execute_mode=mode,
        force_dry_run=False if live_desktop else None,
    )
    v = result.validation
    vcolor = {"approve": "green", "reject": "red", "escalate": "yellow"}.get(
        v.decision.value, "white"
    )
    print(f"[{vcolor}]VALIDATION {v.decision.value.upper()}[/{vcolor}] — {v.message}")
    print(f"  validation log: {result.validation_path}")
    if result.blocked:
        print("[red]Execute blocked by validation[/red]")
        raise typer.Exit(code=2)

    status = "DRY_RUN/MOCK" if result.dry_run else "LIVE_HOLO"
    print(f"[green]Execute complete[/green] ({status}) mode={result.mode}")
    print(f"  holo_on_path: {result.holo_found}")
    print(f"  esp:          {result.esp_path}")
    print(f"  task:         {result.task_path}")
    print(f"  trace:        {result.trace_path}")
    if result.dry_run and live_desktop and not result.holo_found:
        print("[yellow]holo not found on PATH — install HoloDesktop CLI and re-run[/yellow]")


@app.command("demo")
def demo_cmd(
    scenario: ScenarioOption = typer.Option(
        ScenarioOption.cycling_downtown,
        help="Primary or Yosemite backup",
    ),
    mode: ModeOption = typer.Option(
        ModeOption.demo,
        help="Demo (soft+fallback) / Lab (keyframes) / Product (brief)",
    ),
    fixture: bool = typer.Option(
        True,
        "--fixture/--live-plan",
        help="Fixture planning by default (stable). --live-plan uses LLM when keys exist.",
    ),
    live_desktop: bool = typer.Option(
        False,
        "--live-desktop",
        help="Real HoloDesktop. Default is dry-run/mock for stable rehearsal.",
    ),
    reuse_latest: bool = typer.Option(
        True,
        "--reuse-latest/--new-project",
        help="Reuse latest matching project (default) or always init new",
    ),
    plan_only: bool = typer.Option(
        False,
        "--plan-only",
        help="Skip desktop execute (plan + review only)",
    ),
) -> None:
    """End-to-end orchestrated run (Prompt 9). Stable Demo defaults: fixture + dry-run."""
    from geowave.orchestrator import run_orchestrated

    if scenario == ScenarioOption.lab and mode != ModeOption.lab:
        print("[yellow]scenario=lab usually pairs with --mode lab[/yellow]")

    result = run_orchestrated(
        scenario_id=scenario.value,
        mode=RunMode(mode.value),
        fixture=fixture,
        live_desktop=live_desktop,
        reuse_latest=reuse_latest,
        skip_execute=plan_only,
    )
    color = "green" if result.ok else "red"
    print(f"[{color}]Orchestrator {result.final_stage}[/{color}] ok={result.ok}")
    print(f"  mode={result.mode} scenario={result.scenario_id}")
    print(f"  project={result.project_dir}")
    print(f"  dry_run={result.dry_run} fallback={result.used_fallback}")
    if result.timeline_score is not None:
        print(f"  timeline={result.timeline_score:.1f} [{result.timeline_gate}]")
    if result.validation_decision:
        print(f"  validation={result.validation_decision}")
    print(f"  message={result.message}")
    if result.used_fallback:
        print(
            "[yellow]Demo fallback attached[/yellow] — "
            "open golden ESP / MP4 or assets/recordings/ (see scripts/judging_1m30.md)"
        )
    if result.log_human:
        print(f"  log={result.log_human}")
    if result.log_jsonl:
        print(f"  jsonl={result.log_jsonl}")
    if not result.ok:
        raise typer.Exit(code=1)


@app.command("retune")
def retune_cmd(
    project: Path = typer.Argument(..., help="Path to project directory"),
    dense: bool = typer.Option(
        False,
        "--dense",
        help="Compile dense keyframes (smoother Lab apply; larger ops)",
    ),
    altitude_boost: float = typer.Option(
        0.0,
        "--altitude-boost",
        help="Add meters to every shot altitude before recompile",
    ),
    no_review: bool = typer.Option(
        False,
        "--no-review",
        help="Skip timeline/video re-score",
    ),
) -> None:
    """Fine-tune camera altitudes / density and recompile (no full re-plan)."""
    from geowave.agents.retune import run_retune
    from geowave.orchestrator.errors import friendly_error

    try:
        cam, kf, rev, timeline, _video = run_retune(
            project,
            altitude_boost_m=altitude_boost,
            dense=dense,
            review=not no_review,
        )
    except Exception as exc:  # noqa: BLE001
        print(f"[red]Retune failed[/red] — {friendly_error(exc, stage='RETUNE')}")
        raise typer.Exit(code=1) from exc

    print("[green]Retune complete[/green]")
    print(f"  camera:    {cam}")
    print(f"  keyframes: {kf}")
    if dense:
        print("  density:   dense")
    if altitude_boost:
        print(f"  altitude:  +{altitude_boost} m")
    if timeline is not None:
        print(
            f"  timeline:  {timeline.overall_score:.1f} [{timeline.gate_label}] "
            f"(path={rev})"
        )


@app.command("serve")
def serve_cmd(
    host: str = typer.Option("127.0.0.1", help="Bind host"),
    port: int = typer.Option(8000, help="Bind port"),
) -> None:
    """Run FastAPI for the thin UI (Vite proxies /api → this)."""
    import uvicorn

    print(f"[green]GeoWave API[/green] http://{host}:{port}")
    print("  Frontend: cd frontend && npm run dev  → http://127.0.0.1:5173")
    uvicorn.run("geowave.api.app:app", host=host, port=port, reload=False)


@app.command("version")
def version_cmd() -> None:
    from geowave import __version__

    print(__version__)


if __name__ == "__main__":
    app()
