from __future__ import annotations
from typing import TYPE_CHECKING
from src.character.character import Character
from src.data.enums import GhostMode, Speed, Direction
import heapq
import random
from abc import abstractmethod

if TYPE_CHECKING:
    from src.data.datas import LevelConfig, LevelState


class Ghost(Character):
    mode: GhostMode

    def __init__(self, config: LevelConfig) -> None:
        super().__init__(config)
        self.mode = GhostMode.CHASE

    @abstractmethod
    def _get_next_dir_chase(self, level: LevelState) -> Direction:
        ...

    def update(self, dt: float, level: LevelState) -> None:
        if self.mode == GhostMode.EATEN and self._is_at_spawn():
            self.mode = self._mode_after_revive(level)
        next_dir = self._get_next_dir(level)
        if next_dir is not None:
            self.next_dir = next_dir
        self._move(dt, level)

    def _mode_after_revive(self, level: LevelState) -> GhostMode:
        if level.ghost_mode != GhostMode.FRIGHTEN:
            return level.ghost_mode
        if level.chase_time_left > 0:
            return GhostMode.CHASE
        return GhostMode.SCATTER

    def _get_speed(self, level):
        __all__ = ["level"]
        if self.mode in (GhostMode.SCATTER, GhostMode.CHASE, GhostMode.FRIGHTEN):
            return Speed.GHOST_NORMAL
        elif self.mode == GhostMode.EATEN:
            return Speed.GHOST_EATEN
        elif self.mode == GhostMode.HOUSE:
            return Speed.GHOST_HOUSE
        else:
            raise ValueError("Invalid ghost mode")

    def _get_next_dir(self, level: LevelState) -> Direction:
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
        x, y = pos
        near_x = int(round(x))
        near_y = int(round(y))
        return (near_x, near_y)

    def _a_star(self, start: tuple[int, int], end: tuple[int, int]) -> Direction:
        if start == end:
            return None

        parent = {start: None}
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
            nx, ny = parent[current]
            direction = self._get_direction((x, y), (nx, ny))
            path.append(direction)
            current = parent[current]

        return path[-1]

    def _get_f(self, cell: tuple[int, int], end: tuple[int, int], g: int) -> int:
        cur_x, cur_y = cell
        end_x, end_y = end
        h = abs(cur_x - end_x) + abs(cur_y - end_y)

        return g + h

    def _get_neighbors(self, cell: tuple[int, int]) -> list[tuple[int, int]]:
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

    def _is_visited(self, cell: tuple[int, int], visited: list[tuple[int, int]]) -> bool:
        if cell in visited:
            return True
        else:
            return False

    def _get_direction(self, current: tuple[int, int], parent: tuple[int, int]) -> Direction:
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

    def _get_next_dir_scatter(self) -> Direction:
        org_next = self._get_next_center()
        org_x, org_y = org_next
        next = int(org_x), int(org_y)

        return self._a_star(next, self.spawn)

    def _get_next_dir_frighten(self) -> Direction:
        org_next = self._get_next_center()
        org_x, org_y = org_next
        next = int(org_x), int(org_y)

        candidates = []
        if self._is_open(Direction.UP, next) and not self._is_opposite(Direction.UP):
            candidates.append(Direction.UP)
        if self._is_open(Direction.DOWN, next) and not self._is_opposite(Direction.DOWN):
            candidates.append(Direction.DOWN)
        if self._is_open(Direction.RIGHT, next) and not self._is_opposite(Direction.RIGHT):
            candidates.append(Direction.RIGHT)
        if self._is_open(Direction.LEFT, next) and not self._is_opposite(Direction.LEFT):
            candidates.append(Direction.LEFT)

        if not candidates:
            # 行き止まりなので、来た方向(逆向き)に戻る
            for direction in (Direction.UP, Direction.DOWN, Direction.RIGHT, Direction.LEFT):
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
            raise ValueError("direction must be one of up, down, left or right.")

    def _get_next_dir_eaten(self) -> Direction:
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
    def _get_spawn_point(self) -> tuple[int, int]:
        x = 0
        y = 0

        return (x, y)

    def _get_next_dir_chase(self, level: LevelState) -> Direction:
        pacman = level.pacman
        start = self._get_next_center()
        end = self._get_nearest_center((pacman.x, pacman.y))
        direction = self._a_star(start, end)

        return direction


class Pinky(Ghost):
    def _get_spawn_point(self) -> tuple[int, int]:
        x = self.config.width - 1
        y = 0

        return (x, y)

    def _get_next_dir_chase(self, level: LevelState) -> Direction:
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
    def _get_spawn_point(self) -> tuple[int, int]:
        x = self.config.width - 1
        y = self.config.height - 1

        return (x, y)

    def _get_next_dir_chase(self, level: LevelState) -> Direction:
        start = self._get_next_center()
        pac_x, pac_y = self._get_nearest_center((level.pacman.x, level.pacman.y))
        blinky_x, blinky_y = self._get_nearest_center((level.blinky.x, level.blinky.y))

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
    def _get_spawn_point(self) -> tuple[int, int]:
        x = 0
        y = self.config.height - 1

        return (x, y)

    def _get_next_dir_chase(self, level: LevelState) -> Direction:
        pacman = level.pacman
        start = self._get_next_center()
        if (self.x - pacman.x) ** 2 + (self.y - pacman.y) ** 2 >= 64:
            end = self._get_nearest_center((pacman.x, pacman.y))
            return self._a_star(start, end)
        else:
            return self._get_next_dir_scatter()
