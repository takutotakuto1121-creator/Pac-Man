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

    def draw(self) -> None:
        for character in self.data.level.characters:
            

    def start_next_level(self) -> None:
        next_level = self.data.session.level + 1
        if next_level >= len(self.data.config.levels):
            self.data.scene = GameScene.GAME_CLEAR
            return

        self.data.session.level = next_level
        self.data.level = self.data.reset_level_as(next_level)
        self.data.scene = GameScene.GAME

    def _eat_pacgums(self) -> None:
        pacman = self.data.level.pacman
        setting = self.data.config.setting

        for pacgum in self.data.level.pacgums:
            if pacgum.exit and self._is_hit(pacman, pacgum, HIT_PACGUM):
                pacgum.exit = False
                if isinstance(pacgum, SuperPacGum):
                    self.data.session.score += setting.points_per_super_pacgum
                    self._frighten_ghosts()
                else:
                    self.data.session.score += setting.points_per_pacgum

    def _all_pacgums_eaten(self) -> bool:
        for pacgum in self.data.level.pacgums:
            if pacgum.exit:
                return False
        return True

    def _clear_level(self) -> None:
        if self.data.session.level + 1 >= len(self.data.config.levels):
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
        
