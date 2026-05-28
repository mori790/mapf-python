from __future__ import annotations

import pygame

from .collision import collisions_by_timestep, detect_collisions
from .models import Scenario
from .renderer import Renderer


class VisualizerApp:
    def __init__(self, scenario: Scenario, window_size: tuple[int, int] = (960, 720)) -> None:
        pygame.init()
        pygame.display.set_caption("MAPF Visualizer")
        self.screen = pygame.display.set_mode(window_size, pygame.RESIZABLE)
        self.clock = pygame.time.Clock()
        self.scenario = scenario
        self.renderer = Renderer(scenario, window_size)
        self.collisions = collisions_by_timestep(detect_collisions(scenario.agents))

        self.timestep = 0
        self.playing = False
        self.speed = 2.0
        self._accumulator = 0.0

    def run(self) -> None:
        running = True
        while running:
            delta_seconds = self.clock.tick(60) / 1000.0
            running = self._handle_events()
            self._advance(delta_seconds)
            self.renderer.draw(
                self.screen,
                self.timestep,
                self.playing,
                self.speed,
                self.collisions.get(self.timestep, []),
            )
            pygame.display.flip()

        pygame.quit()

    def _handle_events(self) -> bool:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False
            if event.type == pygame.VIDEORESIZE:
                self.screen = pygame.display.set_mode(event.size, pygame.RESIZABLE)
                self.renderer.resize(event.size)
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    return False
                if event.key == pygame.K_SPACE:
                    self.playing = not self.playing
                elif event.key == pygame.K_RIGHT:
                    self.step(1)
                elif event.key == pygame.K_LEFT:
                    self.step(-1)
                elif event.key == pygame.K_UP:
                    self.speed = min(20.0, self.speed + 0.5)
                elif event.key == pygame.K_DOWN:
                    self.speed = max(0.5, self.speed - 0.5)
                elif event.key == pygame.K_r:
                    self.timestep = 0
                    self.playing = False
                    self._accumulator = 0.0
        return True

    def _advance(self, delta_seconds: float) -> None:
        if not self.playing:
            return
        self._accumulator += delta_seconds * self.speed
        while self._accumulator >= 1.0:
            self._accumulator -= 1.0
            if self.timestep >= self.scenario.makespan:
                self.playing = False
                break
            self.step(1)

    def step(self, direction: int) -> None:
        self.timestep = max(0, min(self.scenario.makespan, self.timestep + direction))
        self._accumulator = 0.0
