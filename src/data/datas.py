"""
ゲーム内で使用するデータ構造を決定するモジュール。
構造は以下のようになっている。

GameData                    : ゲーム内のすべてのデータ
├── GameConfig              : ゲーム内で変化しないデータ
│   ├── JsonConfig          : levels以外のjson.configのデータ
│   ├── WindowConfig        : pygameで作成するwindowに関するデータ
│   └── list[LevelConfig]   : 各レベルの変化しないデータのリスト
├── GameScene               : ゲームの状態(MenuやGameOverなど)のデータ(enums.pyに書いている)
├── SessionState            : ゲームをリスタートしたときにリセットされるデータ。ゲームを通して変化する。
└── LevelState              : ゲーム内でレベルが変わる際にリセットされるデータ。レベル内で変化する。
"""

from pydantic import BaseModel, model_validator, Field, ConfigDict
from dataclasses import dataclass, field
from src.data.enums import GameScene, Direction, CharacterName, GhostMode, Time
from src.character.character import Character
from src.character.pacman import PacMan
from src.character.ghosts import Blinky, Pinky, Inky, Clyde
from src.character.pacgums import PacGum, SuperPacGum
import pygame as pg


class JsonConfig(BaseModel):
    """
    config.jsonの情報のうち、levels以外の情報を格納するデータクラス。
    """
    model_config = ConfigDict(frozen=True)
    highscore_filename: str = Field(min_length=1, default="highscore.json")
    lives: int = Field(ge=1)
    pacgum: int = Field(ge=0)
    points_per_pacgum: int = Field(ge=0)
    points_per_super_pacgum: int = Field(ge=0)
    points_per_ghost: int = Field(ge=0)
    seed: int = Field(ge=1)
    level_max_time: int = Field(ge=1)


class WindowConfig(BaseModel):
    """"
    pygameで作成するwindowに関するデータを格納するデータクラス
    """
    model_config = ConfigDict(frozen=True)
    width: int = Field(default=1600, ge=400, le=2000)
    height: int = Field(default=1200, ge=300, le=1500)
    fps: int = Field(default=60, ge=30, le=120)


@dataclass(frozen=True)
class Position:
    """
    座標データを格納するクラス。
    """
    x: int
    y: int


class LevelConfig(BaseModel):
    """
    config.jsonのうち、levelsの情報と迷路の情報格納するクラス。
    """
    level: int  = Field(ge=0)
    width: int = Field(ge=3)
    height: int = Field(ge=3)
    maze: list[list[int]]


@dataclass(frozen=True)
class GameConfig:
    """
    ゲーム上で終始変化しない値を格納するデータクラス。
    """
    setting: JsonConfig
    window: WindowConfig
    levels: list[LevelConfig]


@dataclass
class SessionState:
    """
    新しいゲームを始めた時にリセットされる値を格納するデータクラス。
    """
    score: int
    lives_left: int
    level: int


@dataclass
class LevelState:
    """
    次のlevelに進むとリセットされる値を格納するデータクラス
    """
    characters: list[Character]
    pacgums: list[Character]
    ghost_mode: GhostMode
    scatter_time_left : float
    chase_time_left: float
    eaten_time_left: float
    frighten_time_left: float
    house_time_left: float
    game_time_left: float
    current_keys: pg.key.ScancodeWrapper | None

    @property
    def pacman(self) -> PacMan:
        for character in self.characters:
            if isinstance(character, PacMan):
                return character
        raise ValueError("levelstate doesn't have pacman instance.")

    @property
    def blinky(self) -> Blinky:
        for character in self.characters:
            if isinstance(character, Blinky):
                return character
        raise ValueError("levelstate doesn't have blinky instance.")

    @property
    def pinky(self) -> Pinky:
        for character in self.characters:
            if isinstance(character, Pinky):
                return character
        raise ValueError("levelstate doesn't have blinky instance.")

    @property
    def inky(self) -> Pinky:
        for character in self.characters:
            if isinstance(character, Inky):
                return character
        raise ValueError("levelstate doesn't have blinky instance.")

    @property
    def clyde(self) -> Pinky:
        for character in self.characters:
            if isinstance(character, Clyde):
                return character
        raise ValueError("levelstate doesn't have blinky instance.")


class GameData:
    """
    プロジェクト全体で使用する変数をまとめたクラス。
    """
    config: GameConfig
    scene: GameScene
    session: SessionState
    level: LevelState

    def __init__(self, config: GameConfig) -> None:
        self.config = config
        self.scene = GameScene.MENU
        self.session = self._init_session()
        self.level = self.reset_level_as(0)

    def _init_session(self) -> SessionState:
        score = 0
        lives_left = self.config.setting.lives
        level = 0

        return SessionState(
            score=score,
            lives_left=lives_left,
            level=level
        )

    def reset_level_as(self, level: int) -> LevelState:
        config = self.config.levels[level]
        characters = self._get_characters(config)
        pacgums = self._get_pacgums(config)
        ghost_mode = GhostMode.CHASE
        scatter_time_left = Time.SCATTER
        chase_time_lefft = 0
        eaten_time_left = 0
        frighten_time_left = 0
        house_time_left = 0
        game_time_left = self.config.setting.level_max_time
        current_keys = None

        return LevelState(
            characters=characters,
            pacgums=pacgums,
            ghost_mode=ghost_mode,
            scatter_time_left=scatter_time_left,
            chase_time_left=chase_time_lefft,
            eaten_time_left=eaten_time_left,
            frighten_time_left=frighten_time_left,
            house_time_left=house_time_left,
            game_time_left=game_time_left,
            current_keys=current_keys
        )

    def _get_characters(self, config: LevelConfig) -> list[Character]:
        characters = []
        characters.append(PacMan(config))
        characters.append(Blinky(config))
        characters.append(Pinky(config))
        characters.append(Inky(config))
        characters.append(Clyde(config))
        return characters

    def _get_pacgums(self, config: LevelConfig) -> list[Character]:
        num = self.config.setting.pacgum
        return [PacGum(0, 0, config)]
