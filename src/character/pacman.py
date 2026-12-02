from __future__ import annotations
from typing import TYPE_CHECKING
from src.character.character import Character
from src.data.enums import Speed, Direction, GhostMode
import pygame as pg

if TYPE_CHECKING:
    from src.data.datas import LevelState

class PacMan(Character):
    def update(self, dt: float, level: LevelState):
        self.next_dir = self._get_next_dir(level)
        self._move(dt, level)

    def _get_spawn_point(self) -> tuple[int, int]:
        x = self.config.width // 2
        y = self.config.height // 2
        return (x, y)

    def _get_speed(self, level: LevelState) -> int:
        if level.ghost_mode == GhostMode.FRIGHTEN:
            return Speed.PACMAN_HIGH
        else:
            return Speed.PACMAN_NORMAL

    def _get_next_dir(self, level: LevelState) -> Direction:
        keys = level.current_keys

        if keys is None:
            return Direction.RIGHT
        elif keys[pg.K_UP] or keys[pg.K_w]:
            return Direction.UP
        elif keys[pg.K_DOWN] or keys[pg.K_s]:
            return Direction.DOWN
        elif keys[pg.K_RIGHT] or keys[pg.K_d]:
            return Direction.RIGHT
        elif keys[pg.K_LEFT] or keys[pg.K_a]:
            return Direction.LEFT
        else:
            return self.next_dir