from __future__ import annotations

import math
from typing import Sequence

import pygame

from .collision import Collision
from .models import Agent, GridMap, Position, Scenario


BACKGROUND = (245, 247, 250)
GRID_LINE = (202, 207, 214)
OBSTACLE = (34, 40, 49)
FREE_CELL = (255, 255, 255)
GOAL_RING = (39, 126, 91)
START_RING = (72, 112, 196)
COLLISION = (222, 55, 62)
TEXT = (28, 32, 38)
MUTED_TEXT = (96, 105, 117)
PANEL = (232, 236, 242)

PALETTE = [
    (42, 123, 186),
    (219, 119, 52),
    (73, 153, 102),
    (181, 82, 138),
    (135, 103, 196),
    (31, 151, 154),
    (194, 70, 74),
    (157, 134, 53),
]


class Renderer:
    def __init__(self, scenario: Scenario, window_size: tuple[int, int]) -> None:
        self.scenario = scenario
        self.font = pygame.font.Font(None, 24)
        self.small_font = pygame.font.Font(None, 20)
        self.resize(window_size)

    def resize(self, window_size: tuple[int, int]) -> None:
        width, height = window_size
        self.margin = 24
        self.hud_height = 94
        available_width = max(120, width - self.margin * 2)
        available_height = max(120, height - self.hud_height - self.margin * 2)
        self.cell_size = max(
            12,
            min(
                available_width // self.scenario.grid.width,
                available_height // self.scenario.grid.height,
            ),
        )
        grid_pixel_width = self.cell_size * self.scenario.grid.width
        grid_pixel_height = self.cell_size * self.scenario.grid.height
        self.origin = ((width - grid_pixel_width) // 2, self.margin)
        self.hud_top = self.origin[1] + grid_pixel_height + 18

    def draw(
        self,
        surface: pygame.Surface,
        timestep: int,
        playing: bool,
        speed: float,
        collisions: Sequence[Collision],
    ) -> None:
        surface.fill(BACKGROUND)
        self._draw_grid(surface, self.scenario.grid)
        self._draw_goals(surface, self.scenario.agents)
        self._draw_paths(surface, self.scenario.agents, timestep)
        self._draw_collisions(surface, collisions)
        self._draw_agents(surface, self.scenario.agents, timestep)
        self._draw_hud(surface, timestep, playing, speed, collisions)

    def _draw_grid(self, surface: pygame.Surface, grid: GridMap) -> None:
        for y in range(grid.height):
            for x in range(grid.width):
                rect = self._cell_rect((x, y))
                color = OBSTACLE if (x, y) in grid.obstacles else FREE_CELL
                pygame.draw.rect(surface, color, rect)
                pygame.draw.rect(surface, GRID_LINE, rect, 1)

    def _draw_goals(self, surface: pygame.Surface, agents: tuple[Agent, ...]) -> None:
        for index, agent in enumerate(agents):
            rect = self._cell_rect(agent.goal).inflate(-8, -8)
            color = self._agent_color(index)
            pygame.draw.rect(surface, color, rect, width=3, border_radius=3)

            start_rect = self._cell_rect(agent.start).inflate(-14, -14)
            pygame.draw.ellipse(surface, START_RING, start_rect, width=2)

    def _draw_paths(self, surface: pygame.Surface, agents: tuple[Agent, ...], timestep: int) -> None:
        for index, agent in enumerate(agents):
            points = [self._cell_center(pos) for pos in agent.path.positions[: timestep + 1]]
            if len(points) >= 2:
                pygame.draw.lines(surface, self._agent_color(index), False, points, 3)

    def _draw_agents(self, surface: pygame.Surface, agents: tuple[Agent, ...], timestep: int) -> None:
        radius = max(6, self.cell_size // 3)
        for index, agent in enumerate(agents):
            center = self._cell_center(agent.path.at(timestep))
            pygame.draw.circle(surface, self._agent_color(index), center, radius)
            pygame.draw.circle(surface, (255, 255, 255), center, radius, 2)

            label = self.small_font.render(str(index + 1), True, (255, 255, 255))
            label_rect = label.get_rect(center=center)
            surface.blit(label, label_rect)

    def _draw_collisions(self, surface: pygame.Surface, collisions: Sequence[Collision]) -> None:
        for collision in collisions:
            if collision.kind == "vertex" and collision.position is not None:
                center = self._cell_center(collision.position)
                pygame.draw.circle(surface, COLLISION, center, max(8, self.cell_size // 2), 4)
            elif collision.kind == "edge" and collision.edge is not None:
                start = self._cell_center(collision.edge[0])
                end = self._cell_center(collision.edge[1])
                pygame.draw.line(surface, COLLISION, start, end, 6)
                pygame.draw.circle(surface, COLLISION, start, 5)
                pygame.draw.circle(surface, COLLISION, end, 5)

    def _draw_hud(
        self,
        surface: pygame.Surface,
        timestep: int,
        playing: bool,
        speed: float,
        collisions: Sequence[Collision],
    ) -> None:
        hud_rect = pygame.Rect(0, self.hud_top, surface.get_width(), surface.get_height() - self.hud_top)
        pygame.draw.rect(surface, PANEL, hud_rect)

        status = "playing" if playing else "paused"
        line_1 = (
            f"t={timestep}/{self.scenario.makespan}  {status}  "
            f"speed={speed:.1f}x  makespan={self.scenario.makespan}  "
            f"cost={self.scenario.total_cost}"
        )
        self._text(surface, line_1, (24, self.hud_top + 14), TEXT, self.font)

        collision_text = "no collisions"
        if collisions:
            summary = ", ".join(
                f"{item.kind}:{item.agents[0]}-{item.agents[1]}" for item in collisions[:3]
            )
            extra = "" if len(collisions) <= 3 else f" +{len(collisions) - 3}"
            collision_text = f"collisions now: {summary}{extra}"
        self._text(surface, collision_text, (24, self.hud_top + 42), COLLISION if collisions else MUTED_TEXT)

        controls = "Space play/pause | Left/Right step | Up/Down speed | R reset | Esc quit"
        self._text(surface, controls, (24, self.hud_top + 66), MUTED_TEXT, self.small_font)

    def _text(
        self,
        surface: pygame.Surface,
        text: str,
        pos: tuple[int, int],
        color: tuple[int, int, int],
        font: pygame.font.Font | None = None,
    ) -> None:
        rendered = (font or self.small_font).render(text, True, color)
        surface.blit(rendered, pos)

    def _cell_rect(self, pos: Position) -> pygame.Rect:
        x, y = pos
        return pygame.Rect(
            self.origin[0] + x * self.cell_size,
            self.origin[1] + y * self.cell_size,
            self.cell_size,
            self.cell_size,
        )

    def _cell_center(self, pos: Position) -> tuple[int, int]:
        rect = self._cell_rect(pos)
        return rect.center

    def _agent_color(self, index: int) -> tuple[int, int, int]:
        if index < len(PALETTE):
            return PALETTE[index]
        hue = (index * 0.61803398875) % 1.0
        return _hsv_to_rgb(hue, 0.68, 0.78)


def _hsv_to_rgb(h: float, s: float, v: float) -> tuple[int, int, int]:
    i = int(math.floor(h * 6))
    f = h * 6 - i
    p = v * (1 - s)
    q = v * (1 - f * s)
    t = v * (1 - (1 - f) * s)
    r, g, b = (
        (v, t, p),
        (q, v, p),
        (p, v, t),
        (p, q, v),
        (t, p, v),
        (v, p, q),
    )[i % 6]
    return int(r * 255), int(g * 255), int(b * 255)
