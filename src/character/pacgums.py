from __future__ import annotations
from typing import TYPE_CHECKING
from src.character.character import Character
from src.data.enums import Speed, Direction

if TYPE_CHECKING:
    from src.data.datas import LevelState, LevelConfig


class PacGum(Character):
    exit: bool

    def __init__(self, x: int, y: int, config: LevelConfig):
        super().__init__(config)
        self.exit = True
        self.x = x
        self.y = y

    def update(self, dt: float, level: LevelState) -> None:
        __all__ = [dt, level]
        pass

    def _get_spawn_point(self) -> tuple[int, int]:
        return (0, 0)

    def _get_default_speed(self) -> int:
        return Speed.PACGUM

    def _get_next_dir(self, level: LevelState) -> Direction:
        return Direction.RIGHT


class SuperPacGum(Character):
    exit: bool

    def __init__(self, x: int, y: int, config: LevelConfig):
        super().__init__(config)
        self.exit = True
        self.x = x
        self.y = y

    def update(self, dt: float, level: LevelState) -> None:
        __all__ = [dt, level]
        pass

    def _get_spawn_point(self) -> tuple[int, int]:
        return (0, 0)

    def _get_default_speed(self) -> int:
        return Speed.PACGUM

    def _get_next_dir(self, level: LevelState) -> Direction:
        return Direction.RIGHT