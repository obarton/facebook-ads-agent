#!/usr/bin/env python3
"""Facebook Ads Manager Agent CLI."""

import os
import sys
import typer
from dotenv import load_dotenv
from rich.console import Console

load_dotenv()

app = typer.Typer(
    name="fbads",
    help="Facebook Ads Manager Agent powered by Claude claude-sonnet-4-6.",
    add_completion=False,
)
console = Console()


def _check_env() -> None:
    required = [
        "ANTHROPIC_API_KEY",
        "META_APP_ID",
        "META_APP_SECRET",
        "META_ACCESS_TOKEN",
        "META_AD_ACCOUNT_ID",
    ]
    missing = [k for k in required if not os.environ.get(k)]
    if missing:
        console.print(
            f"[bold red]Missing required environment variables:[/bold red] {', '.join(missing)}\n"
            "Copy [cyan].env.example[/cyan] to [cyan].env[/cyan] and fill in the values."
        )
        raise typer.Exit(code=1)


@app.command()
def run(
    goal: str = typer.Argument(..., help="Natural language goal for the agent."),
    quiet: bool = typer.Option(
        False, "--quiet", "-q", help="Suppress intermediate tool call output."
    ),
) -> None:
    """Run the Facebook Ads agent with a natural language goal.

    Examples:

    \b
        python cli.py run "Pause any campaigns with CPC above $5 today"
        python cli.py run "Give me a performance report for the last 7 days"
        python cli.py run "Increase the budget on our top campaign by 20%"
    """
    _check_env()

    from agent.agent import run_agent

    try:
        run_agent(goal, verbose=not quiet)
    except KeyboardInterrupt:
        console.print("\n[yellow]Interrupted.[/yellow]")
        raise typer.Exit(code=0)
    except Exception as exc:
        console.print(f"[bold red]Error:[/bold red] {exc}")
        raise typer.Exit(code=1)


@app.command()
def interactive() -> None:
    """Start an interactive session where you can enter goals one at a time."""
    _check_env()

    from agent.agent import run_agent

    console.print(
        "[bold blue]Facebook Ads Manager Agent[/bold blue] — interactive mode.\n"
        "Type your goal and press Enter. Type [bold]exit[/bold] or [bold]quit[/bold] to stop.\n"
    )

    while True:
        try:
            goal = console.input("[bold cyan]Goal:[/bold cyan] ").strip()
        except (EOFError, KeyboardInterrupt):
            console.print("\n[yellow]Goodbye.[/yellow]")
            break

        if not goal:
            continue
        if goal.lower() in {"exit", "quit"}:
            console.print("[yellow]Goodbye.[/yellow]")
            break

        try:
            run_agent(goal)
        except Exception as exc:
            console.print(f"[bold red]Error:[/bold red] {exc}")


if __name__ == "__main__":
    app()
