from __future__ import annotations

from pathlib import Path

import typer
from rich.console import Console
from rich.table import Table

from smm_ai.agents import Orchestrator
from smm_ai.reporters import to_json, to_markdown

app = typer.Typer(add_completion=False, help="Social Media Manager with AI")
console = Console()


@app.command()
def trends(
    region: str = typer.Option("global", "--region"),
    top_k: int = typer.Option(5, "--top-k"),
    output: str = typer.Option("table", "--output", "-o"),
) -> None:
    """Show top trends from the configured trend plugin."""
    items = Orchestrator().trend_agent.top(region=region, top_k=top_k)
    if output == "json":
        print(to_json(items))
        return
    if output == "markdown":
        print(to_markdown(items))
        return
    t = Table(title=f"Top trends ({len(items)})")
    t.add_column("Score"); t.add_column("Title", overflow="fold"); t.add_column("Source"); t.add_column("Keywords", overflow="fold")
    for tr in items:
        t.add_row(f"{tr.score:.2f}", tr.title, tr.source, ", ".join(tr.keywords))
    console.print(t)


@app.command("run")
def auto_run(
    platforms: list[str] = typer.Option(["twitter", "instagram", "linkedin"], "--platform", "-p"),
    region: str = typer.Option("global", "--region"),
    top_trends: int = typer.Option(3, "--top-trends"),
    n_per_platform: int = typer.Option(1, "--per-platform"),
    output: str = typer.Option("markdown", "--output", "-o"),
    out_file: Path = typer.Option(None, "--out-file"),
) -> None:
    """End-to-end: pull trends, draft posts, moderate, schedule, publish (dry-run by default)."""
    orch = Orchestrator()
    result = orch.auto_run(
        platforms=platforms, region=region,
        top_trends=top_trends, n_per_platform=n_per_platform,
    )
    rendered = to_json(result) if output == "json" else to_markdown(result)
    if out_file:
        out_file.write_text(rendered, encoding="utf-8")
        console.print(f"[green]wrote[/green] {out_file}")
    else:
        print(rendered)
    if result.get("dry_run"):
        console.print("[yellow]Note:[/yellow] dry-run mode — nothing was actually posted.")


@app.command()
def analytics(
    output: str = typer.Option("table", "--output", "-o"),
) -> None:
    """Pull metrics from the analytics plugin."""
    rows = Orchestrator().collect_metrics()
    if output == "json":
        print(to_json(rows))
        return
    t = Table(title=f"Metrics ({len(rows)})")
    t.add_column("Post"); t.add_column("Platform"); t.add_column("Impr."); t.add_column("Likes"); t.add_column("Eng. rate")
    for r in rows:
        er = (r.likes + r.comments + r.shares + r.saves) / max(r.impressions, 1)
        t.add_row(r.post_id, r.platform, str(r.impressions), str(r.likes), f"{er:.3f}")
    console.print(t)


@app.command("plugins")
def list_plugins_cmd() -> None:
    """List every plugin available per category."""
    from smm_ai.plugins import list_plugins

    for cat in ("llm", "trends", "audio", "publisher", "moderation", "analytics"):
        console.print(f"[bold]{cat}[/bold]: " + ", ".join(list_plugins(cat)))


if __name__ == "__main__":
    app()
