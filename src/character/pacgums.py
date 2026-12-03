"""
パックマンが食べるパックガムを定義するモジュール。

PacGum      : 普通のパックガム
SuperPacGum : 食べるとゴーストがFRIGHTENモードになるパックガム
"""

from __future__ import annotations
from typing import TYPE_CHECKING
from src.character.character import Character
from src.data.enums import Speed, Direction

if TYPE_CHECKING:
    from src.data.datas import LevelState, LevelConfig


class PacGum(Character):
    """
    普通のパックガム。

    動かないので、Characterの移動に関するメソッドは形だけ実装している。

    Attributes:
        exist: まだ食べられていなければTrue
    """

    exist: bool

    def __init__(self, x: int, y: int, config: LevelConfig):
        """
        パックガムを(x, y)のセルに置く。

        Args:
            x: 置くセルのx座標
            y: 置くセルのy座標
            config: パックガムがあるレベルの設定
        """
        super().__init__(config)
        self.exist = True
        self.x = x
        self.y = y

    def update(self, dt: float, level: LevelState) -> None:
        """パックガムは動かないので何もしない。"""
        pass

    def _get_spawn_point(self) -> tuple[int, int]:
        """
        仮のスポーン地点として(0, 0)を返す。

        座標は__init__()の中ですぐに(x, y)で上書きする。
        """
        return (0, 0)

    def _get_speed(self, level: LevelState) -> float:
        """パックガムは動かないので、スピード0を返す。"""
        return Speed.PACGUM

    def _get_next_dir(self, level: LevelState) -> Direction:
        """パックガムは動かないので、使わない値として常に右を返す。"""
        return Direction.RIGHT


class SuperPacGum(Character):
    """
    スーパーパックガム。

    食べるとゴーストがFRIGHTENモードになる。動かないので、
    Characterの移動に関するメソッドは形だけ実装している。

    Attributes:
        exist: まだ食べられていなければTrue
    """

    exist: bool

    def __init__(self, x: int, y: int, config: LevelConfig):
        """
        パックガムを(x, y)のセルに置く。

        Args:
            x: 置くセルのx座標
            y: 置くセルのy座標
            config: パックガムがあるレベルの設定
        """
        super().__init__(config)
        self.exist = True
        self.x = x
        self.y = y

    def update(self, dt: float, level: LevelState) -> None:
        """パックガムは動かないので何もしない。"""
        pass

    def _get_spawn_point(self) -> tuple[int, int]:
        """
        仮のスポーン地点として(0, 0)を返す。

        座標は__init__()の中ですぐに(x, y)で上書きする。
        """
        return (0, 0)

    def _get_speed(self, level: LevelState) -> float:
        """パックガムは動かないので、スピード0を返す。"""
        return Speed.PACGUM

    def _get_next_dir(self, level: LevelState) -> Direction:
        """パックガムは動かないので、使わない値として常に右を返す。"""
        return Direction.RIGHT
