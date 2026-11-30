from src.data.datas import GameData
from src.data.enums import GhostMode, Time
from src.character.pacman import PacMan
from src.character.pacgums import PacGum, SuperPacGum
import pygame as pg

class Level:
    def __init__(self, data: GameData) -> None:
        self.data = data
        self._clock = pg.time.Clock()
        
    def update(self) -> None:
        dt = self._clock.tick(self.data.config.window.fps) / 1000
        for character in self.data.level.characters:
            character.update(dt, self.data.level)
        # self._detect_collision()
        # あと残りタイムとかキャラクターのスピードとかの更新

    def draw(self) -> None:
        ...

    # def _detect_collision(self) -> None:
    #     pacman = self.data.level.pacman
    #     pacgums = self.data.level.pacgums
    #     coll_pacgum = 10 # フロントも完成したらそれみていじる
    #     coll_super_pacgum = 5
    #     for pacgum in pacgums:
    #         if isinstance(pacgum, PacGum):
    #             if abs(pacman.x - pacgum.x) < coll_pacgum or abs(pacman.y - pacgum.y) < coll_pacgum:
    #                 pacgum.exit = False
    #                 self.data.session.score += self.data.config.setting.points_per_pacgum
    #         elif isinstance(pacgum, SuperPacGum):
    #             if abs(pacman.x - pacgum.x) < coll_super_pacgum or abs(pacman.y - pacgum.y) < coll_super_pacgum:
    #                 pacgum.exit = False
    #                 self.data.level.ghost_mode = GhostMode.FRIGHTEN
    #                 self.data.level.frighten_time_left = Time.FRIGHTEN
    #                 self.data.session.score += self.data.config.setting.points_per_pacgum

    #     characters = self.data.level.characters
    #     for character in characters:
    #         if isinstance(character, PacMan):
    #             pass
    #         else:
                



