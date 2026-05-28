from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable


Position = tuple[int, int]


@dataclass(frozen=True)
class GridMap:
    width: int
    height: int
    obstacles: frozenset[Position]

    def in_bounds(self, pos: Position) -> bool:
        x, y = pos
        return 0 <= x < self.width and 0 <= y < self.height

    def passable(self, pos: Position) -> bool:
        return pos not in self.obstacles

    def validate_position(self, pos: Position, label: str) -> None:
        if not self.in_bounds(pos):
            raise ValueError(f"{label} {pos} is outside map bounds")
        if not self.passable(pos):
            raise ValueError(f"{label} {pos} is on an obstacle")


@dataclass(frozen=True)
class Path:
    positions: tuple[Position, ...]

    def __post_init__(self) -> None:
        if not self.positions:
            raise ValueError("path must contain at least one position")

    def at(self, timestep: int) -> Position:
        if timestep < len(self.positions):
            return self.positions[timestep]
        return self.positions[-1]

    @property
    def cost(self) -> int:
        return max(0, len(self.positions) - 1)


@dataclass(frozen=True)
class Agent:
    name: str
    start: Position
    goal: Position
    path: Path


@dataclass(frozen=True)
class Scenario:
    grid: GridMap
    agents: tuple[Agent, ...]

    @property
    def makespan(self) -> int:
        return max((agent.path.cost for agent in self.agents), default=0)

    @property
    def total_cost(self) -> int:
        return sum(agent.path.cost for agent in self.agents)

    @property
    def max_timesteps(self) -> int:
        return self.makespan + 1


def normalize_position(raw: Iterable[int], label: str) -> Position:
    coords = tuple(raw)
    if len(coords) != 2:
        raise ValueError(f"{label} must contain exactly two coordinates")
    x, y = coords
    if not isinstance(x, int) or not isinstance(y, int):
        raise ValueError(f"{label} coordinates must be integers")
    return x, y
