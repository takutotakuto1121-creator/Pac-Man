from src.character.character import Character
from src.data.enums import Speed, Direction
from src.data.datas import LevelState
import pygame as pg

class PacMan(Character):
    def update(self, dt: float, level: LevelState):
        self.next_dir = self._get_next_dir(level)
        self._move(dt)

    def _get_spawn_point(self) -> tuple[int, int]:
        x = self.config.width // 2 + 1
        y = self.config.height // 2 + 1
        return (x, y)

    def _get_default_speed(self) -> int:
        return Speed.PACMAN

    def _get_next_dir(self, level: LevelState) -> Direction:
        keys = level.current_key
    
        if keys[pg.K_UP] or keys[pg.K_w]:
            return Direction.UP
        elif keys[pg.K_DOWN] or keys[pg.K_s]:
            return Direction.DOWN
        elif keys[pg.K_RIGHT] or keys[pg.K_d]:
            return Direction.RIGHT
        elif keys[pg.K_LEFT] or keys[pg.K_a]:
            return Direction.LEFT
        else:
            return self.next_dir