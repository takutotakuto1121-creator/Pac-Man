"""
パックマンを追いかけるゴーストを定義するモジュール。

Ghost   : ゴーストに共通する処理を持つ抽象クラス
Blinky  : パックマンのいるセルを目指すゴースト
Pinky   : パックマンの4マス先を目指すゴースト
Inky    : パックマンの2マス先とBlinkyの位置から目的地を決めるゴースト
Clyde   : パックマンとの距離によって動き方を変えるゴースト
"""

from __future__ import annotations
from typing import TYPE_CHECKING, cast
from collections.abc import Collection
from src.character.character import Character
from src.data.enums import GhostMode, Speed, Direction
import heapq
import random
from abc import abstractmethod

if TYPE_CHECKING:
    from src.data.datas import LevelConfig, LevelState


class Ghost(Character):
    """
    ゴーストの抽象基底クラス。

    modeによって、次に進む方角の決め方を変える。

    SCATTER  : 自分のスポーン地点に向かう
    CHASE    : ゴーストごとの方法でパックマンを追いかける
    FRIGHTEN : 進める方角(来た方向以外)からランダムに選ぶ
    EATEN    : 自分のスポーン地点に戻り、着いたら元のモードに戻る
    HOUSE    : FRIGHTENと同じ決め方をする(スピードは0)

    サブクラスは_get_spawn_point()と_get_next_dir_chase()を実装する。

    Attributes:
        mode: ゴーストの今のモード
    """

    mode: GhostMode

    def __init__(self, config: LevelConfig) -> None:
        """
        Characterの初期化をしたあと、モードをCHASEにする。

        Args:
            config: ゴーストがいるレベルの設定
        """
        super().__init__(config)
        self.mode = GhostMode.CHASE

    @abstractmethod
    def _get_next_dir_chase(self, level: LevelState) -> Direction | None:
        """
        CHASEモードのときに次に進む方角を求める。

        Args:
            level: 現在のレベルの状態

        Returns:
            次に進む方角。決まらない場合はNone
        """
        ...

    def update(self, dt: float, level: LevelState) -> None:
        """
        1フレーム分、ゴーストのモード・方角・座標を更新する。

        EATENモードでスポーン地点に着いたら、元のモードに戻す。
        次の方角が決まらない(None)ときは、今のnext_dirのままにする。

        Args:
            dt: 1フレームで経過する秒数。単位は秒。
            level: 現在のレベルの状態
        """
        if self.mode == GhostMode.EATEN and self._is_at_spawn():
            self.mode = self._mode_after_revive(level)
        next_dir = self._get_next_dir(level)
        if next_dir is not None:
            self.next_dir = next_dir
        self._move(dt, level)

    def _mode_after_revive(self, level: LevelState) -> GhostMode:
        """
        EATENモードから復活したあとのモードを決める。

        レベル全体のモードがFRIGHTEN以外なら、それに合わせる。
        FRIGHTENの間は、CHASEの残り時間があればCHASE、なければSCATTERにする。

        Args:
            level: 現在のレベルの状態

        Returns:
            復活したあとのモード
        """
        if level.ghost_mode != GhostMode.FRIGHTEN:
            return level.ghost_mode
        if level.chase_time_left > 0:
            return GhostMode.CHASE
        return GhostMode.SCATTER

    def _get_speed(self, level: LevelState) -> float:
        """
        今のモードでのスピードを返す。

        Args:
            level: 現在のレベルの状態(ゴーストでは使わない)

        Returns:
            1秒あたりに進むセルの数

        Raises:
            ValueError: modeが想定外の値のとき
        """
        if self.mode in (
            GhostMode.SCATTER, GhostMode.CHASE, GhostMode.FRIGHTEN
        ):
            return Speed.GHOST_NORMAL
        elif self.mode == GhostMode.EATEN:
            return Speed.GHOST_EATEN
        elif self.mode == GhostMode.HOUSE:
            return Speed.GHOST_HOUSE
        else:
            raise ValueError("Invalid ghost mode")

    def _get_next_dir(self, level: LevelState) -> Direction | None:
        """
        今のモードに応じて、次に進む方角を求める。

        Args:
            level: 現在のレベルの状態

        Returns:
            次に進む方角。決まらない場合はNone
        """
        mode = self.mode
        if mode == GhostMode.SCATTER:
            return self._get_next_dir_scatter()
        elif mode == GhostMode.CHASE:
            return self._get_next_dir_chase(level)
        elif mode == GhostMode.FRIGHTEN:
            return self._get_next_dir_frighten()
        elif mode == GhostMode.EATEN:
            return self._get_next_dir_eaten()
        elif mode == GhostMode.HOUSE:
            return self._get_next_dir_frighten()

    def _get_nearest_center(self, pos: tuple[float, float]) -> tuple[int, int]:
        """
        posに最も近いセルの座標を求める。

        Args:
            pos: 元の座標

        Returns:
            posのx, yをそれぞれround()で整数にした座標
        """
        x, y = pos
        near_x = int(round(x))
        near_y = int(round(y))
        return (near_x, near_y)

    def _a_star(
        self, start: tuple[int, int], end: tuple[int, int]
    ) -> Direction | None:
        """
        A*アルゴリズムでstartからendへの最短経路を探し、最初に進む方角を返す。

        各セルの評価値は、startからの歩数(g)とendまでのマンハッタン距離(h)の和。

        Args:
            start: 出発するセルの座標
            end: 目的地のセルの座標

        Returns:
            startから最初に進む方角
            startとendが同じとき、またはendにたどり着けないときはNone
        """
        if start == end:
            return None

        parent: dict[tuple[int, int], tuple[int, int] | None] = {start: None}
        g_score = {start: 0}
        start_f = self._get_f(start, end, 0)
        queue = [(start_f, start)]

        while queue:
            _, current = heapq.heappop(queue)

            if current == end:
                break

            neighbors = self._get_neighbors(current)
            for neighbor in neighbors:
                if self._is_visited(neighbor, g_score.keys()):
                    pass
                else:
                    parent[neighbor] = current
                    g_score[neighbor] = g_score[current] + 1
                    neighbor_f = self._get_f(neighbor, end, g_score[neighbor])
                    heapq.heappush(queue, (neighbor_f, neighbor))

        if current != end:
            return None

        path = []
        while parent[current] is not None:
            x, y = current
            nx, ny = cast(tuple[int, int], parent[current])
            direction = self._get_direction((x, y), (nx, ny))
            path.append(direction)
            current = cast(tuple[int, int], parent[current])

        return path[-1]

    def _get_f(
        self, cell: tuple[int, int], end: tuple[int, int], g: int
    ) -> int:
        """
        A*アルゴリズムの評価値f = g + hを求める。

        Args:
            cell: 評価するセルの座標
            end: 目的地のセルの座標
            g: startからcellまでの歩数

        Returns:
            gと、cellからendまでのマンハッタン距離(h)の和
        """
        cur_x, cur_y = cell
        end_x, end_y = end
        h = abs(cur_x - end_x) + abs(cur_y - end_y)

        return g + h

    def _get_neighbors(self, cell: tuple[int, int]) -> list[tuple[int, int]]:
        """
        cellから壁を通らずに移動できる隣のセルを求める。

        Args:
            cell: 元のセルの座標

        Returns:
            移動できる隣のセルの座標のリスト(上・右・下・左の順)
        """
        maze = self.config.maze
        neighbors = []
        x, y = cell

        if maze[y][x] & 1 == 0:
            neighbors.append((x, y - 1))
        if maze[y][x] & 2 == 0:
            neighbors.append((x + 1, y))
        if maze[y][x] & 4 == 0:
            neighbors.append((x, y + 1))
        if maze[y][x] & 8 == 0:
            neighbors.append((x - 1, y))

        return neighbors

    def _is_visited(
        self, cell: tuple[int, int], visited: Collection[tuple[int, int]]
    ) -> bool:
        """
        cellがすでに訪れたセルかを判定する。

        Args:
            cell: 判定するセルの座標
            visited: 訪れたセルの座標の集まり

        Returns:
            訪れていればTrue
            そうでなければFalse
        """
        if cell in visited:
            return True
        else:
            return False

    def _get_direction(
        self, current: tuple[int, int], parent: tuple[int, int]
    ) -> Direction:
        """
        parentのセルからcurrentのセルへ進むときの方角を求める。

        Args:
            current: 進んだ先のセルの座標
            parent: 進む前のセルの座標

        Returns:
            parentからcurrentへの方角

        Raises:
            ValueError: currentとparentが隣り合っていないとき
        """
        x, y = current
        nx, ny = parent
        if x - nx == 1:
            return Direction.RIGHT
        elif x - nx == -1:
            return Direction.LEFT
        elif y - ny == 1:
            return Direction.DOWN
        elif y - ny == -1:
            return Direction.UP
        else:
            raise ValueError("current or parent is invalid")

    def _get_next_dir_scatter(self) -> Direction | None:
        """
        SCATTERモードのときに次に進む方角を求める。

        今の方角で次に着くセルから、自分のスポーン地点への最短経路を探す。

        Returns:
            次に進む方角。スポーン地点にいる場合などはNone
        """
        org_next = self._get_next_center()
        org_x, org_y = org_next
        next = int(org_x), int(org_y)

        return self._a_star(next, self.spawn)

    def _get_next_dir_frighten(self) -> Direction:
        """
        FRIGHTENモードのときに次に進む方角を求める。

        今の方角で次に着くセルから進める方角のうち、来た方向(逆向き)以外から
        ランダムに選ぶ。行き止まりなら来た方向に戻る。

        Returns:
            次に進む方角
        """
        org_next = self._get_next_center()
        org_x, org_y = org_next
        next = int(org_x), int(org_y)

        candidates = []
        if (self._is_open(Direction.UP, next)
                and not self._is_opposite(Direction.UP)):
            candidates.append(Direction.UP)
        if (self._is_open(Direction.DOWN, next)
                and not self._is_opposite(Direction.DOWN)):
            candidates.append(Direction.DOWN)
        if (self._is_open(Direction.RIGHT, next)
                and not self._is_opposite(Direction.RIGHT)):
            candidates.append(Direction.RIGHT)
        if (self._is_open(Direction.LEFT, next)
                and not self._is_opposite(Direction.LEFT)):
            candidates.append(Direction.LEFT)

        if not candidates:
            # 行き止まりなので、来た方向(逆向き)に戻る
            for direction in (Direction.UP, Direction.DOWN,
                              Direction.RIGHT, Direction.LEFT):
                if self._is_opposite(direction):
                    return direction

        return random.choice(candidates)

    def _is_opposite(self, direction: Direction) -> bool:
        """
        directionがゴーストの今の方角(current_dir)の真逆(180度回転)かを判定する。

        Args:
            direction: 判定する方角

        Returns:
            真逆ならTrue
            そうでなければFalse
        """
        if self.current_dir == Direction.UP:
            return direction == Direction.DOWN
        elif self.current_dir == Direction.DOWN:
            return direction == Direction.UP
        elif self.current_dir == Direction.LEFT:
            return direction == Direction.RIGHT
        elif self.current_dir == Direction.RIGHT:
            return direction == Direction.LEFT
        else:
            raise ValueError(
                "direction must be one of up, down, left or right.")

    def _get_next_dir_eaten(self) -> Direction | None:
        """
        EATENモードのときに次に進む方角を求める。

        今の方角で次に着くセルから、自分のスポーン地点への最短経路を探す。

        Returns:
            次に進む方角。スポーン地点にいる場合などはNone
        """
        org_next = self._get_next_center()
        org_x, org_y = org_next
        next = int(org_x), int(org_y)

        return self._a_star(next, self.spawn)

    def _is_at_spawn(self) -> bool:
        """
        ゴーストが自分のスポーン地点のセルにいるかを判定する。

        座標は小数で動くため、ちょうどスポーン地点の座標に止まるとは限らない。
        そこで、今の座標に最も近いセルの中心がスポーン地点かどうかで判定する。

        Returns:
            スポーン地点のセルにいればTrue
            そうでなければFalse
        """
        return self._get_nearest_center((self.x, self.y)) == self.spawn


class Blinky(Ghost):
    """
    パックマンのいるセルを目指して追いかけるゴースト。

    スポーン地点は迷路の左上。
    """

    def _get_spawn_point(self) -> tuple[int, int]:
        """迷路の左上のセルをスポーン地点として返す。"""
        x = 0
        y = 0

        return (x, y)

    def _get_next_dir_chase(self, level: LevelState) -> Direction | None:
        """
        パックマンに最も近いセルへの最短経路で、次に進む方角を求める。

        Args:
            level: 現在のレベルの状態

        Returns:
            次に進む方角。パックマンと同じセルにいる場合などはNone
        """
        pacman = level.pacman
        start = self._get_next_center()
        end = self._get_nearest_center((pacman.x, pacman.y))
        direction = self._a_star(start, end)

        return direction


class Pinky(Ghost):
    """
    パックマンの向いている方角の4マス先を目指すゴースト。

    スポーン地点は迷路の右上。
    """

    def _get_spawn_point(self) -> tuple[int, int]:
        """迷路の右上のセルをスポーン地点として返す。"""
        x = self.config.width - 1
        y = 0

        return (x, y)

    def _get_next_dir_chase(self, level: LevelState) -> Direction | None:
        """
        パックマンの4マス先のセルへの最短経路で、次に進む方角を求める。

        4マス先が迷路の外になるときは、迷路の端のセルを目指す。

        Args:
            level: 現在のレベルの状態

        Returns:
            次に進む方角。目的地と同じセルにいる場合などはNone

        Raises:
            ValueError: パックマンの方角が上下左右のどれでもないとき
        """
        width = self.config.width
        height = self.config.height
        pacman = level.pacman
        start = self._get_next_center()
        pac_x, pac_y = self._get_nearest_center((pacman.x, pacman.y))

        if pacman.current_dir == Direction.UP:
            end = (pac_x, max(pac_y - 4, 0))
        elif pacman.current_dir == Direction.DOWN:
            end = (pac_x, min(pac_y + 4, height - 1))
        elif pacman.current_dir == Direction.RIGHT:
            end = (min(pac_x + 4, width - 1), pac_y)
        elif pacman.current_dir == Direction.LEFT:
            end = (max(pac_x - 4, 0), pac_y)
        else:
            raise ValueError("Direction must be UP, DOWN, RIGHT or LEFT")

        direction = self._a_star(start, end)

        return direction


class Inky(Ghost):
    """
    パックマンの2マス先とBlinkyの位置から目的地を決めるゴースト。

    スポーン地点は迷路の右下。
    """

    def _get_spawn_point(self) -> tuple[int, int]:
        """迷路の右下のセルをスポーン地点として返す。"""
        x = self.config.width - 1
        y = self.config.height - 1

        return (x, y)

    def _get_next_dir_chase(self, level: LevelState) -> Direction | None:
        """
        Inkyの目的地への最短経路で、次に進む方角を求める。

        パックマンの向いている方角の2マス先を基準点とし、Blinkyの位置を
        基準点について点対称に移したセルを目的地にする。
        目的地が迷路の外になるときは、迷路の端のセルに収める。

        Args:
            level: 現在のレベルの状態

        Returns:
            次に進む方角。目的地と同じセルにいる場合などはNone

        Raises:
            ValueError: パックマンの方角が上下左右のどれでもないとき
        """
        start = self._get_next_center()
        pac_x, pac_y = self._get_nearest_center(
            (level.pacman.x, level.pacman.y))
        blinky_x, blinky_y = self._get_nearest_center(
            (level.blinky.x, level.blinky.y))

        pac_dir = level.pacman.current_dir
        if pac_dir == Direction.UP:
            pivot_x, pivot_y = pac_x, pac_y - 2
        elif pac_dir == Direction.DOWN:
            pivot_x, pivot_y = pac_x, pac_y + 2
        elif pac_dir == Direction.RIGHT:
            pivot_x, pivot_y = pac_x + 2, pac_y
        elif pac_dir == Direction.LEFT:
            pivot_x, pivot_y = pac_x - 2, pac_y
        else:
            raise ValueError("Direction must be UP, DOWN, RIGHT or LEFT")

        raw_x = 2 * pivot_x - blinky_x
        raw_y = 2 * pivot_y - blinky_y

        end = (
            max(0, min(self.config.width - 1, raw_x)),
            max(0, min(self.config.height - 1, raw_y)),
        )

        return self._a_star(start, end)


class Clyde(Ghost):
    """
    パックマンとの距離によって動き方を変えるゴースト。

    スポーン地点は迷路の左下。
    """

    def _get_spawn_point(self) -> tuple[int, int]:
        """迷路の左下のセルをスポーン地点として返す。"""
        x = 0
        y = self.config.height - 1

        return (x, y)

    def _get_next_dir_chase(self, level: LevelState) -> Direction | None:
        """
        パックマンとの距離に応じて、次に進む方角を求める。

        パックマンとの直線距離が8マス以上なら、パックマンへの最短経路で進む。
        8マスより近ければ、SCATTERモードと同じくスポーン地点に向かう。

        Args:
            level: 現在のレベルの状態

        Returns:
            次に進む方角。決まらない場合はNone
        """
        pacman = level.pacman
        start = self._get_next_center()
        if (self.x - pacman.x) ** 2 + (self.y - pacman.y) ** 2 >= 64:
            end = self._get_nearest_center((pacman.x, pacman.y))
            return self._a_star(start, end)
        else:
            return self._get_next_dir_scatter()
