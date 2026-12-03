"""
プレイヤーが操作するパックマンを定義するモジュール。

PacMan : キー入力に従って迷路を進むキャラクター
"""

from __future__ import annotations
from typing import TYPE_CHECKING
from src.character.character import Character
from src.data.enums import Speed, Direction, GhostMode
import pygame as pg

if TYPE_CHECKING:
    from src.data.datas import LevelState


class PacMan(Character):
    """
    プレイヤーが操作するパックマン。

    矢印キーかWASDキーで進む方角を変える。
    """

    def update(self, dt: float, level: LevelState) -> None:
        """
        押されているキーから次の方角を決め、座標を更新する。

        Args:
            dt: 1フレームで経過する秒数。単位は秒。
            level: 現在のレベルの状態
        """
        self.next_dir = self._get_next_dir(level)
        self._move(dt, level)

    def _get_spawn_point(self) -> tuple[int, int]:
        """
        迷路の中央のセルをスポーン地点として返す。

        Returns:
            スポーン地点の(x, y)
        """
        x = (self.config.width - 1) // 2
        y = self.config.height // 2
        return (x, y)

    def _get_speed(self, level: LevelState) -> float:
        """
        パックマンのスピードを返す。

        ゴーストがFRIGHTENモードの間は速くなる。

        Args:
            level: 現在のレベルの状態

        Returns:
            1秒あたりに進むセルの数
        """
        if level.ghost_mode == GhostMode.FRIGHTEN:
            return Speed.PACMAN_HIGH
        else:
            return Speed.PACMAN_NORMAL

    def _get_next_dir(self, level: LevelState) -> Direction:
        """
        押されているキーから次に進む方角を求める。

        上・下・右・左の順に調べ、最初に押されているキーの方角を返す。
        どのキーも押されていなければ、今のnext_dirのままにする。
        まだキー入力を取得していない(current_keysがNone)ときは右を返す。

        Args:
            level: 現在のレベルの状態

        Returns:
            次に進む方角
        """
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
