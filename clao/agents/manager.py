from crewai import Agent, Crew, Process
from ..tools.basic_tools import *
from pathlib import Path
import json

class AgentManager:
    def __init__(self):
        self.config_path = Path.home() / ".config" / "clao" / "agents.json"
        self.config = self.load_config()

    def load_config(self):
        if not self.config_path.exists():
            # Copy default on first run (called by init)
            default = Path(__file__).parent / "default_agents.json"
            self.config_path.parent.mkdir(parents=True, exist_ok=True)
            self.config_path.write_text(default.read_text())
        return json.loads(self.config_path.read_text())

    def build_crew(self, crew_name: str):
        agents = {}
        for conf in self.config["agents"]:
            tools = [globals()[t] for t in conf.get("tools", []) if t in globals()]
            agents[conf["name"]] = Agent(
                role=conf["role"],
                goal=conf["goal"],
                backstory=conf.get("backstory", ""),
                tools=tools,
                verbose=True,
                allow_delegation=conf.get("allow_delegation", True)
            )

        crew_agents = [agents[name] for name in self.config["crews"][crew_name]]
        # Simple sequential process for now
        return Crew(agents=crew_agents, tasks=[], process=Process.sequential, verbose=2)
