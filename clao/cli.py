import typer
from rich import print as rprint
from pathlib import Path
import json
from datetime import datetime
from typing import Optional, List
from .logging.logger import LogManager
from .agents.manager import AgentManager

app = typer.Typer(help="Command Line Agent Orchestrator")

log_manager = LogManager()
agent_manager = AgentManager()

@app.command()
def edit_agents():
    """Open the agents config in your editor."""
    config_path = agent_manager.config_path
    editor = os.getenv("EDITOR", "nano")
    typer.launch(str(config_path), editor=editor)

@app.command()
def init(
    save: Optional[str] = typer.Option(None, "--save", "-s", help="Save current session with title"),
    load: Optional[str] = typer.Option(None, "--load", "-l", help="Load session by ID or title"),
    search: Optional[str] = typer.Option(None, "--search", "-r", help="Search saved sessions by title")
):
    """Initialize CLAO config or manage conversation history."""
    config_dir = Path.home() / ".config" / "clao"
    conv_dir = config_dir / "conversations"
    conv_dir.mkdir(parents=True, exist_ok=True)

    if search:
        matches = []
        for file in conv_dir.glob("*.json"):
            data = json.loads(file.read_text())
            if search.lower() in data.get("title", "").lower():
                matches.append((file.stem.split("_")[0], data["title"], file.stem))
        for id_, title, _ in matches:
            rprint(f"[bold]{id_}[/bold]: {title}")
        return

    if save:
        # Placeholder: in real run, grab current log_manager.last_log + crew output
        next_id = max([int(f.stem.split("_")[0]) for f in conv_dir.glob("*.json")], default=0) + 1
        filename = f"{next_id:03d}_{datetime.now().date().isoformat()}_{save.replace(' ', '_')}.json"
        # Save current session data...
        rprint(f"[green]Saved session as {next_id}: {save}[/green]")
        return

    if load:
        # Find and load...
        rprint(f"[cyan]Loading session {load} into context...[/cyan]")
        return

    # Default: ensure config exists
    if not config_dir.exists():
        agent_manager = AgentManager()  # Triggers copy of default
        rprint("[green]CLAO initialized! Config created at ~/.config/clao/[/green]")
    else:
        rprint("[blue]CLAO already initialized.[/blue]")

@app.command(name="logs")
def view_logs(log_id: Optional[int] = None, count: int = 10):
    """List recent logs or view specific log by ID."""
    if log_id:
        log_manager.show_log(log_id)
    else:
        log_manager.list_logs(count=count)

@app.command(name="dev")
def dev_mode(log_id: Optional[int] = None):
    """Developer shortcut: same as 'logs'."""
    view_logs(log_id)

@app.command()
def planner(prompt: str, logs: bool = False, dev: bool = False):
    """Run the planner agent."""
    run_crew(["planner"], prompt, enable_logging=logs or dev)

@app.command(name="default")
def default(prompt: str, logs: bool = False, dev: bool = False):
    """Run the default crew (from config)."""
    run_crew("default_code", prompt, enable_logging=logs or dev)

def run_crew(crew_name: str | List[str], prompt: str, enable_logging: bool = False):
    log_entry = None
    if enable_logging:
        log_entry = log_manager.start_log({
            "command": f"clao {' '.join(sys.argv[1:])}",
            "crew": crew_name,
            "prompt": prompt,
            "timestamp": datetime.utcnow().isoformat()
        })

    try:
        crew = agent_manager.build_crew(crew_name)
        result = crew.kickoff(inputs={"task": prompt})

        if enable_logging and log_entry:
            log_entry["final_result"] = result
            log_entry["conversation"] = crew.chat_history  # or custom capture
            log_manager.save_log(log_entry)

        rprint("\n[bold green]Final Result:[/bold green]")
        rprint(result)
    except Exception as e:
        if enable_logging:
            log_entry["error"] = str(e)
            log_manager.save_log(log_entry)
        raise

@app.callback()
def main(version: bool = typer.Option(False, "--version", "-v")):
    if version:
        rprint("CLAO v0.1.0")
        raise typer.Exit()

if __name__ == "__main__":
    app()
