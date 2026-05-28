from __future__ import annotations

from dataclasses import dataclass
from itertools import combinations

from .models import Agent, Position


@dataclass(frozen=True)
class Collision:
    timestep: int
    kind: str
    agents: tuple[str, str]
    position: Position | None = None
    edge: tuple[Position, Position] | None = None


def detect_collisions(agents: tuple[Agent, ...]) -> list[Collision]:
    horizon = max((len(agent.path.positions) for agent in agents), default=0)
    collisions: list[Collision] = []

    for timestep in range(horizon):
        positions: dict[Position, list[str]] = {}
        for agent in agents:
            positions.setdefault(agent.path.at(timestep), []).append(agent.name)

        for pos, names in positions.items():
            if len(names) > 1:
                for first, second in combinations(sorted(names), 2):
                    collisions.append(
                        Collision(
                            timestep=timestep,
                            kind="vertex",
                            agents=(first, second),
                            position=pos,
                        )
                    )

        if timestep == 0:
            continue

        for first, second in combinations(agents, 2):
            first_prev = first.path.at(timestep - 1)
            first_now = first.path.at(timestep)
            second_prev = second.path.at(timestep - 1)
            second_now = second.path.at(timestep)
            if first_prev == second_now and first_now == second_prev:
                collisions.append(
                    Collision(
                        timestep=timestep,
                        kind="edge",
                        agents=tuple(sorted((first.name, second.name))),
                        edge=(first_prev, first_now),
                    )
                )

    return collisions


def collisions_by_timestep(collisions: list[Collision]) -> dict[int, list[Collision]]:
    by_time: dict[int, list[Collision]] = {}
    for collision in collisions:
        by_time.setdefault(collision.timestep, []).append(collision)
    return by_time
