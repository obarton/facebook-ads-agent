import os
import anthropic
from rich.console import Console
from rich.panel import Panel
from rich.markdown import Markdown
from rich.table import Table
from rich import box

from agent.tools import TOOL_DEFINITIONS, execute_tool
from agent.meta_client import init_meta_client

MODEL = "claude-sonnet-4-6"

SYSTEM_PROMPT = """You are a Facebook Ads Manager AI agent. You have access to tools that connect \
directly to the Meta Ads API. Your job is to help the user manage their ad campaigns efficiently.

Guidelines:
- Always fetch current data before making decisions (don't assume metrics).
- For budget adjustments, state the current budget and the new budget clearly.
- For pause/resume actions, confirm which campaigns/ad sets you are affecting and why.
- When creating campaigns, default status to PAUSED unless the user explicitly says to activate.
- Summarize your actions and findings clearly at the end of each task.
- Use ISO dates (YYYY-MM-DD). "Today" means the current date; infer dates from context when the \
user says "last 7 days", "this month", etc.
- If a tool returns an error, explain what went wrong and suggest how to fix it.
"""

console = Console()


def _print_tool_call(tool_name: str, tool_input: dict) -> None:
    table = Table(box=box.SIMPLE, show_header=False, padding=(0, 1))
    table.add_column("Key", style="cyan")
    table.add_column("Value", style="white")
    for k, v in tool_input.items():
        table.add_row(str(k), str(v))
    console.print(
        Panel(
            table,
            title=f"[bold yellow]Tool call → {tool_name}[/bold yellow]",
            border_style="yellow",
            expand=False,
        )
    )


def _print_tool_result(tool_name: str, result: str) -> None:
    console.print(
        Panel(
            result[:1000] + ("…" if len(result) > 1000 else ""),
            title=f"[bold green]Result ← {tool_name}[/bold green]",
            border_style="green",
            expand=False,
        )
    )


def run_agent(goal: str, verbose: bool = True) -> str:
    """Run the agent loop for a given goal. Returns the final assistant response."""
    ad_account_id = init_meta_client()

    client = anthropic.Anthropic(api_key=os.environ["ANTHROPIC_API_KEY"])

    messages: list[dict] = [{"role": "user", "content": goal}]

    if verbose:
        console.print(
            Panel(
                f"[bold white]{goal}[/bold white]",
                title="[bold blue]Goal[/bold blue]",
                border_style="blue",
            )
        )

    final_response = ""

    while True:
        response = client.messages.create(
            model=MODEL,
            max_tokens=4096,
            system=SYSTEM_PROMPT,
            tools=TOOL_DEFINITIONS,
            messages=messages,
        )

        # Collect assistant message content blocks
        assistant_content = []

        for block in response.content:
            if block.type == "text":
                assistant_content.append({"type": "text", "text": block.text})
                if verbose and block.text.strip():
                    console.print(
                        Panel(
                            Markdown(block.text),
                            title="[bold magenta]Claude[/bold magenta]",
                            border_style="magenta",
                        )
                    )
                final_response = block.text

            elif block.type == "tool_use":
                assistant_content.append(
                    {
                        "type": "tool_use",
                        "id": block.id,
                        "name": block.name,
                        "input": block.input,
                    }
                )

        # Append the full assistant turn
        messages.append({"role": "assistant", "content": assistant_content})

        if response.stop_reason == "end_turn":
            break

        # Execute all tool calls and collect results
        tool_results = []
        for block in response.content:
            if block.type == "tool_use":
                if verbose:
                    _print_tool_call(block.name, block.input)

                result = execute_tool(block.name, block.input, ad_account_id)

                if verbose:
                    _print_tool_result(block.name, result)

                tool_results.append(
                    {
                        "type": "tool_result",
                        "tool_use_id": block.id,
                        "content": result,
                    }
                )

        if tool_results:
            messages.append({"role": "user", "content": tool_results})
        else:
            # No tool calls and stop_reason isn't end_turn — safety exit
            break

    return final_response
