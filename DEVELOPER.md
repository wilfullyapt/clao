# CLAO Developer Guide

## Quick Start (Local Development)

1. Clone and enter the repo:
```bash
git clone https://github.com/yourname/clao.git
cd clao
```

2. Install in editable mode: `pip install -e .`

3. Run the CLI:
- `clao --help` for the help
- `clao -al` for agent list
 - `clao planner "Design a CLI tool in Python that does x, y, z"` for agent running

4. Edit agents:
- `clao edit-agents`

5. View logs:
- `clao logs`          # list recent
- `clao logs 3`        # view log ID 3
- `clao dev`           # dev logs / can include int ID

## Development Branching Strategies

1. Start with an up to day branch
2. Delete create a new 
## Development Setup with Virtual Environments

Always work in an isolated venv to avoid polluting your system Python and to test variations cleanly.

```bash
git clone https://github.com/yourname/clao.git
cd clao

# Create a new virtual environment (recommended: uv for speed, or venv)
# Option 1: uv (fastest, install via https://docs.astral.sh/uv/)
uv venv .venv
source .venv/bin/activate  # On Mac/Linux
# .venv\Scripts\activate   # On Windows (later)

# Option 2: standard venv
python -m venv .venv
source .venv/bin/activate  # Mac/Linux

# Install the package in editable mode + dev dependencies
pip install -e ".[dev]"  # Add [dev] extra in pyproject.toml for typer, rich, etc.

# Now you can test different strategies:
# - Branch experimentation: git checkout my-experiment-branch
# - Model switching: export GROQ_API_KEY=... or OPENAI_API_KEY=...
# - Multiple parallel envs: create .venv-grok, .venv-openai, etc.
