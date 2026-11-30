from src.data.datas import GameData
from src.data.enums import GhostMode, Time, GameScene
from src.character.pacman import PacMan
from src.character.pacgums import PacGum, SuperPacGum
from src.character.ghosts import Ghost
import pygame as pg

class Level:
    def __init__(self, data: GameData) -> None:
        self.data = data
        self._clock = pg.time.Clock()

    def update(self) -> None:
        """
        各フレームでこれを呼び出すとキャラとかパックガムとかの情報が全部更新される
        """
        dt = self._clock.tick(self.data.config.window.fps) / 1000
        for character in self.data.level.characters:
            character.update(dt, self.data.level)
        # self._detect_collision()
        # あと残りタイム
        # self._update_time_lefts()
        # 上位更新

    def draw(self) -> None:
        """
        ここに描画を書き込んでください。
        """
        ...

    # def _detect_collision(self) -> None:
    #     # ------pacgumとpacmanの衝突を検知--------
    #     pacman = self.data.level.pacman
    #     pacgums = self.data.level.pacgums
    #     coll_pacgum = 0.5 # フロントも完成したらそれみていじる
    #     coll_super_pacgum = 0.6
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
    #                 if self.data.level.chase_time_left:
    #                     self.data.level.chase_time_left = 0
    #                 elif self.data.level.scatter_time_left:
    #                     self.data.level.scatter_time_left = 0
    #                 self.data.session.score += self.data.config.setting.points_per_pacgum
    #     # -----------------------------------------

    #     # -------ghostとpacmanの衝突を検知-----------
    #     characters = self.data.level.characters
    #     level = self.data.level
    #     conifg = self.data.config
    #     coll_ghost = 0.5
    #     for character in characters:
    #         if isinstance(character, PacMan):
    #             pass
    #         elif isinstance(character, Ghost):
    #             if abs(pacman.x - character.x) or abs(pacman.y - character.y):
    #                 if level.ghost_mode == GhostMode.SCATTER or GhostMode.CHASE:
    #                     self.data.session.lives_left -= 1
    #                     if self.data.session.lives_left == 0:
    #                         self.data.scene = GameScene.GAME_OVER
    #                     self.data.level.ghost_mode = GhostMOde.SCATTER
    #                 if level.ghost_mode == GhostMode.FRIGHTEN:
    #                     self.data.lvel.ghost_mode = GhostMode.EATEN
    #                     self.data.session.score += config.setting.points_per_ghost
    #         else:
    #             raise ValueError
    #     # ------------------------------------------

    # def _update_time_lefts(self) -> None:
