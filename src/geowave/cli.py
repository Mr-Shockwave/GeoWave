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


@app.command("version")
def version_cmd() -> None:
    from geowave import __version__

    print(__version__)


if __name__ == "__main__":
    app()
