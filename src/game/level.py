from src.data.datas import GameData
from src.data.enums import GhostMode, Time, GameScene, Direction
from src.character.character import Character
from src.character.pacman import PacMan
from src.character.pacgums import PacGum, SuperPacGum
from src.character.ghosts import Ghost
import pygame as pg

MAX_DT = 0.1
HIT_PACGUM = 0.5
HIT_GHOST = 0.5


def counter():
    counter.count += 1
    return counter.count

counter.count = 0


class Level:
    def __init__(self, data: GameData) -> None:
        self.data = data
        self._clock = pg.time.Clock()

    def update(self) -> None:
        dt = self._clock.tick(self.data.config.window.fps) / 1000
        dt = min(dt, MAX_DT)
        if self.data.scene != GameScene.GAME:
            return

        prev_keys = self.data.level.current_keys
        self.data.level.current_keys = pg.key.get_pressed()
        keys = self.data.level.current_keys
        # 押した瞬間だけ切り替える
        was_pressed = prev_keys is not None and prev_keys[pg.K_c]

        if keys[pg.K_p] or keys[pg.K_e]:
            self.data.scene = GameScene.PAUSE

        if keys[pg.K_c] and not was_pressed:
            self.data.session.cheat = not self.data.session.cheat

        if self.data.session.cheat and (keys[pg.K_n] or keys[pg.K_q]):
            self._clear_level()
            return

        for character in self.data.level.characters:
            character.update(dt, self.data.level)

        self._eat_pacgums()
        if self._all_pacgums_eaten():
            self._clear_level()
            return

        if not self.data.session.cheat:
            self._hit_ghosts()
            
        if self.data.scene != GameScene.GAME:
            return

        self._update_ghost_mode(dt)
        self._update_game_time(dt)

    def draw(self, screen: pg.Surface) -> None:
        self._draw_maze(screen)
        self._draw_characters(screen)
        # self._draw_hud()
            

    def start_next_level(self) -> None:
        next_level = self.data.session.level_index + 1
        if next_level >= len(self.data.config.levels):
            self.data.scene = GameScene.GAME_CLEAR
            return

        self.data.session.level_index = next_level
        self.data.level = self.data.reset_level_as(next_level)
        self.data.scene = GameScene.GAME

    def _draw_maze(self, screen: pg.Surface) -> None:
        WALL_COL = (180, 235, 255)

        config = self.data.config.levels[self.data.session.level_index]
        maze = config.maze
        width, height = screen.get_size()
        rows = len(maze)
        cols = len(maze[0])
        tile = max(1, min((width - 80) // cols, (height - 80) // rows))
        THICK = max(1, tile // 6)

        offset_x = (screen.get_width() - cols * tile) // 2
        offset_y = (screen.get_height() - rows * tile) // 2

        screen.fill((0, 0, 0))

        for y, row in enumerate(maze):
            for x, cell in enumerate(row):
                px = offset_x + x * tile
                py = offset_y + y * tile
                if cell == 15:
                    pg.draw.rect(screen, WALL_COL, (px, py, tile, tile))
                if cell & 1:
                    pg.draw.line(screen, WALL_COL, (px, py), (px + tile, py), THICK)
                if cell & 2:
                    pg.draw.line(screen, WALL_COL, (px + tile, py), (px + tile, py + tile), THICK)
                if cell & 4:
                    pg.draw.line(screen, WALL_COL, (px, py + tile), (px + tile, py + tile), THICK)
                if cell & 8:
                    pg.draw.line(screen, WALL_COL, (px, py), (px, py + tile), THICK) 

    def _draw_characters(self, screen: pg.Surface) -> None:
        config = self.data.config.levels[self.data.session.level_index]
        level = self.data.level
        maze = config.maze
        width, height = screen.get_size()
        rows = len(maze)
        cols = len(maze[0])
        tile = max(1, min((width - 80) // cols, (height - 80) // rows))
        offset_x = (screen.get_width() - cols * tile) // 2
        offset_y = (screen.get_height() - rows * tile) // 2

        for pacgum in level.pacgums:
            px = offset_x + pacgum.x * tile
            py = offset_y + pacgum.y * tile
            self._draw_pacgum(pacgum, screen, px, py, tile)

        for character in level.characters:
            px = offset_x + character.x * tile
            py = offset_y + character.y * tile
            if character.__class__.__name__ == "PacMan":
                self._draw_pacman(character, screen, px, py, tile)
            elif character.__class__.__name__ in (
                "Blinky", "Pinky", "Inky", "Clyde"):
                self._draw_ghost(character, screen, px, py, tile)

    def _draw_pacman(self, pacman: PacMan, screen: pg.Surface, px: int, py: int, tile: int) -> None:
        if pacman.current_dir == Direction.UP:
            path = "assets/pacman-up/"
        elif pacman.current_dir == Direction.DOWN:
            path = "assets/pacman-down/"
        elif pacman.current_dir == Direction.RIGHT:
            path = "assets/pacman-right/"
        elif pacman.current_dir == Direction.LEFT:
            path = "assets/pacman-left/"

        order = ["1.png", "2.png", "3.png", "2.png"]
        step = pg.time.get_ticks() // 100
        num = order[step % 4]

        path = path + num
        image = pg.image.load(path)
        image = pg.transform.scale(image, (tile, tile))
        screen.blit(image, (px, py))

    def _draw_ghost(self, ghost: Ghost, screen: pg.Surface, px: int, py: int, tile: int) -> None:
        if ghost.__class__.__name__ == "Blinky":
            path = "assets/ghosts/blinky.png"
        elif ghost.__class__.__name__ == "Pinky":
            path = "assets/ghosts/pinky.png"
        elif ghost.__class__.__name__ == "Inky":
            path = "assets/ghosts/inky.png"
        elif ghost.__class__.__name__ == "Clyde":
            path = "assets/ghosts/clyde.png"

        if ghost.mode == GhostMode.FRIGHTEN:
            path = "assets/ghosts/blue_ghost.png"
        elif ghost.mode in (GhostMode.EATEN, GhostMode.HOUSE):
            path = "assets/ghosts/dead_ghost.png"

        image = pg.image.load(path)
        image = pg.transform.scale(image, (tile, tile))
        screen.blit(image, (px, py))

    def _draw_pacgum(self, pacgum: Character, screen: pg.Surface, px: int, py: int, tile: int) -> None:
        if not pacgum.exist:
            return 
        
        path = "assets/other/dot.png"

        if pacgum.__class__.__name__ == "PacGum":
            size = tile
        elif pacgum.__class__.__name__ == "SuperPacGum":
            size = tile * 2

        image = pg.image.load(path)
        image = pg.transform.scale(image, (size, size))
        screen.blit(image, (px + (tile - size) // 2, py + (tile - size) // 2))

    def _eat_pacgums(self) -> None:
        pacman = self.data.level.pacman
        setting = self.data.config.setting

        for pacgum in self.data.level.pacgums:
            if pacgum.exist and self._is_hit(pacman, pacgum, HIT_PACGUM):
                pacgum.exist = False
                if isinstance(pacgum, SuperPacGum):
                    self.data.session.score += setting.points_per_super_pacgum
                    self._frighten_ghosts()
                else:
                    self.data.session.score += setting.points_per_pacgum

    def _all_pacgums_eaten(self) -> bool:
        for pacgum in self.data.level.pacgums:
            if pacgum.exist:
                return False
        return True

    def _clear_level(self) -> None:
        if self.data.session.level_index + 1 >= len(self.data.config.levels):
            self.data.scene = GameScene.GAME_CLEAR
        else:
            self.data.scene = GameScene.LEVEL_CLEARE

    def _hit_ghosts(self) -> None:
        level = self.data.level
        pacman = level.pacman

        for character in level.characters:
            if isinstance(character, PacMan):
                continue
            elif self._is_hit(pacman, character, HIT_GHOST):
                if character.mode == GhostMode.FRIGHTEN:
                    self.data.session.score += (
                        self.data.config.setting.points_per_ghost
                    )
                    character.mode = GhostMode.EATEN
                elif character.mode == GhostMode.EATEN:
                    continue
                else:
                    self._lose_life()
                    return

    def _frighten_ghosts(self) -> None:
        level = self.data.level
        level.ghost_mode = GhostMode.FRIGHTEN
        self._set_ghosts_mode(GhostMode.FRIGHTEN)
        level.frighten_time_left = Time.FRIGHTEN

    def _update_ghost_mode(self, dt: float) -> None:
        level = self.data.level
        mode = level.ghost_mode

        if mode == GhostMode.SCATTER:
            level.scatter_time_left -= dt
            if level.scatter_time_left <= 0:
                self._set_chase()
        elif mode == GhostMode.CHASE:
            level.chase_time_left -= dt
            if level.chase_time_left <= 0:
                self._set_scatter()
        elif mode == GhostMode.FRIGHTEN:
            level.frighten_time_left -= dt
            if level.frighten_time_left <= 0:
                level.frighten_time_left = 0
                self._resume_mode()
        elif mode == GhostMode.EATEN:
            level.eaten_time_left -= dt
            if level.eaten_time_left <= 0:
                level.eaten_time_left = 0
                self._resume_mode()
        elif mode == GhostMode.HOUSE:
            level.house_time_left -= dt
            if level.house_time_left <= 0:
                level.house_time_left = 0
                self._set_scatter()

    def _set_scatter(self) -> None:
        level = self.data.level
        level.ghost_mode = GhostMode.SCATTER
        self._set_ghosts_mode(GhostMode.SCATTER)
        level.scatter_time_left = Time.SCATTER
        level.chase_time_left = 0

    def _set_chase(self) -> None:
        level = self.data.level
        level.ghost_mode = GhostMode.CHASE
        self._set_ghosts_mode(GhostMode.CHASE)
        level.chase_time_left = Time.CHASE
        level.scatter_time_left = 0

    def _resume_mode(self) -> None:
        level = self.data.level
        if level.chase_time_left > 0:
            level.ghost_mode = GhostMode.CHASE
            self._set_ghosts_mode(GhostMode.CHASE)
        elif level.scatter_time_left > 0:
            level.ghost_mode = GhostMode.SCATTER
            self._set_ghosts_mode(GhostMode.SCATTER)
        else:
            self._set_scatter()

    def _set_ghosts_mode(self, mode: GhostMode) -> None:
        for character in self.data.level.characters:
            if isinstance(character, Ghost) and character.mode != GhostMode.EATEN:
                character.mode = mode

    def _update_game_time(self, dt: float) -> None:
        level = self.data.level
        level.game_time_left -= dt
        if level.game_time_left > 0:
            return

        level.game_time_left = self.data.config.setting.level_max_time
        self._lose_life()

    def _lose_life(self) -> None:
        session = self.data.session
        session.lives_left -= 1
        if session.lives_left <= 0:
            session.lives_left = 0
            self.data.scene = GameScene.GAME_OVER
            return

        for character in self.data.level.characters:
            self._respawn(character)

        level = self.data.level
        level.frighten_time_left = 0
        level.eaten_time_left = 0
        level.house_time_left = 0
        self._set_chase()

    @staticmethod
    def _is_hit(a: Character, b: Character, distance: float) -> bool:
        return abs(a.x - b.x) < distance and abs(a.y - b.y) < distance

    @staticmethod
    def _respawn(character: Character) -> None:
        character.x, character.y = character.spawn
        character.current_dir = Direction.RIGHT
        character.next_dir = Direction.RIGHT
        
