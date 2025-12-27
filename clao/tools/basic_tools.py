from crewai_tools import tool
import os
from pathlib import Path
from typer import confirm

@tool("List files in directory")
def list_files(directory: str = ".") -> str:
    """List files and directories in the given path (relative to current repo)."""
    path = Path(directory).resolve()
    files = [p.name + (" (dir)" if p.is_dir() else "") for p in path.iterdir()]
    return "\n".join(files)

@tool("Read file content")
def read_file(filepath: str) -> str:
    """Safely read and return the content of a file."""
    path = Path(filepath).resolve()
    return path.read_text(encoding="utf-8")

@tool("Write file with confirmation")
def write_file_with_confirmation(filepath: str, content: str) -> str:
    """Propose writing content to file, ask user for confirmation before writing."""
    print(f"\nProposed change to {filepath}:\n{content}")
    if confirm("Apply this change?", default=False):
        Path(filepath).write_text(content, encoding="utf-8")
        return "File written successfully."
    return "Change rejected by user."

@tool("Run shell command")
def run_command(command: str) -> str:
    """Execute a shell command in the current directory and return output."""
    if confirm(f"Run command: {command}?", default=False):
        result = os.system(command)
        return f"Command executed with exit code {result}"
    return "Command rejected by user."
