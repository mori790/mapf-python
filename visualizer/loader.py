from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from .models import Agent, GridMap, Path as AgentPath, Scenario, normalize_position


FREE_CHARS = {".", " ", "S", "G", "A", "0", "1", "2", "3", "4", "5", "6", "7", "8", "9"}
OBSTACLE_CHARS = {"#", "@", "T"}


def load_map(path: str | Path) -> GridMap:
    map_path = Path(path)
    rows = [line.rstrip("\n") for line in map_path.read_text(encoding="utf-8").splitlines()]
    rows = [row for row in rows if row]
    if not rows:
        raise ValueError(f"map file {map_path} is empty")

    width = max(len(row) for row in rows)
    obstacles: set[tuple[int, int]] = set()

    for y, row in enumerate(rows):
        if len(row) != width:
            raise ValueError("map rows must all have the same width")
        for x, char in enumerate(row):
            if char in OBSTACLE_CHARS:
                obstacles.add((x, y))
            elif char not in FREE_CHARS:
                raise ValueError(f"unsupported map character {char!r} at {(x, y)}")

    return GridMap(width=width, height=len(rows), obstacles=frozenset(obstacles))


def load_solution(path: str | Path, grid: GridMap) -> tuple[Agent, ...]:
    solution_path = Path(path)
    data = json.loads(solution_path.read_text(encoding="utf-8"))
    raw_agents = _extract_agents(data)
    agents: list[Agent] = []

    for index, raw in enumerate(raw_agents):
        if not isinstance(raw, dict):
            raise ValueError(f"agent entry {index} must be an object")

        name = str(raw.get("name", f"agent-{index}"))
        raw_path = raw.get("path")
        if not isinstance(raw_path, list):
            raise ValueError(f"{name} path must be a list")

        positions = tuple(
            normalize_position(item, f"{name} path[{step}]") for step, item in enumerate(raw_path)
        )
        path_obj = AgentPath(positions)
        start = normalize_position(raw.get("start", positions[0]), f"{name} start")
        goal = normalize_position(raw.get("goal", positions[-1]), f"{name} goal")

        if path_obj.positions[0] != start:
            raise ValueError(f"{name} path must begin at start {start}")

        for step, pos in enumerate(path_obj.positions):
            grid.validate_position(pos, f"{name} path[{step}]")
        grid.validate_position(start, f"{name} start")
        grid.validate_position(goal, f"{name} goal")

        agents.append(Agent(name=name, start=start, goal=goal, path=path_obj))

    if not agents:
        raise ValueError("solution must contain at least one agent")

    return tuple(agents)


def load_scenario(map_path: str | Path, solution_path: str | Path) -> Scenario:
    grid = load_map(map_path)
    agents = load_solution(solution_path, grid)
    return Scenario(grid=grid, agents=agents)


def _extract_agents(data: Any) -> list[Any]:
    if isinstance(data, dict):
        agents = data.get("agents")
        if isinstance(agents, list):
            return agents
    if isinstance(data, list):
        return data
    raise ValueError("solution JSON must be a list or an object with an 'agents' list")
