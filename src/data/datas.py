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

from pydantic import (
    BaseModel, Field, ConfigDict, field_validator, model_validator,
    ValidationError, ValidationInfo, ValidatorFunctionWrapHandler,
    StrictInt
)
from typing import Any
from dataclasses import dataclass
from src.data.enums import GameScene, GhostMode, Time
from src.character.character import Character
from src.character.pacman import PacMan
from src.character.ghosts import Blinky, Pinky, Inky, Clyde
from src.character.pacgums import PacGum, SuperPacGum
from mazegenerator import MazeGenerator
import pygame as pg
import random


class JsonConfig(BaseModel):
    """
    config.jsonの情報のうち、levels以外の情報を格納するデータクラス。

    Attributes:
        highscore_filename: ハイスコアを保存するファイル名
        lives: 残機の初期値
        pacgum: 1レベルに置くパックガムの数(スーパーパックガムは除く)
        points_per_pacgum: パックガム1個の得点
        points_per_super_pacgum: スーパーパックガム1個の得点
        points_per_ghost: ゴースト1体を食べたときの得点
        seed: 迷路を作るときのシード値(レベル0以外で使う)
        level_max_time: 1レベルの制限時間(秒)
    """

    model_config = ConfigDict(frozen=True, strict=True)
    highscore_filename: str = Field(default="highscore.json", min_length=1)
    lives: StrictInt = Field(default=3, ge=1)
    pacgum: StrictInt = Field(default=42, ge=0)
    points_per_pacgum: StrictInt = Field(default=10, ge=0)
    points_per_super_pacgum: StrictInt = Field(default=50, ge=0)
    points_per_ghost: StrictInt = Field(default=200, ge=0)
    seed: StrictInt = Field(default=42, ge=1)
    level_max_time: StrictInt = Field(default=90, ge=1)

    @field_validator("*", mode="wrap")
    @classmethod
    def fallback_on_error(
        cls, v: Any, handler: ValidatorFunctionWrapHandler,
        info: ValidationInfo
    ) -> Any:
        try:
            return handler(v)
        except ValidationError as e:
            print(f"[Error] {e}")
            assert info.field_name is not None
            return cls.model_fields[info.field_name].default


class WindowConfig(BaseModel):
    """
    pygameで作成するwindowに関するデータを格納するデータクラス。

    Attributes:
        width: ウィンドウの幅(ピクセル)
        height: ウィンドウの高さ(ピクセル)
        fps: 1秒あたりのフレーム数の上限
    """

    model_config = ConfigDict(frozen=True, strict=True)
    width: StrictInt = Field(default=800, ge=400, le=2000)
    height: StrictInt = Field(default=600, ge=300, le=1500)
    fps: StrictInt = Field(default=120, ge=30, le=120)


@dataclass(frozen=True)
class Position:
    """
    座標データを格納するクラス。

    Attributes:
        x: x座標
        y: y座標
    """

    x: int
    y: int


class LevelEntry(BaseModel):
    """
    config.jsonのlevelsの1要素(迷路を作る前の値)を格納するクラス。

    迷路を作る前に値をチェックするために使う。不正な値は既定値に置き換える。

    Attributes:
        level: レベルの番号
        width: 迷路の幅(セルの数)
        height: 迷路の高さ(セルの数)
    """
    model_config = ConfigDict(strict=True)
    level: StrictInt = Field(default=1, ge=0)
    width: StrictInt = Field(default=20, ge=3)
    height: StrictInt = Field(default=20, ge=3)

    @field_validator("*", mode="wrap")
    @classmethod
    def fallback_on_error(
        cls, v: Any, handler: ValidatorFunctionWrapHandler,
        info: ValidationInfo
    ) -> Any:
        try:
            return handler(v)
        except ValidationError as e:
            print(f"[Error] {e}")
            assert info.field_name is not None
            return cls.model_fields[info.field_name].default


class LevelConfig(LevelEntry):
    """
    config.jsonのうち、levelsの情報と迷路の情報を格納するクラス。

    Attributes:
        level: レベルの番号(LevelEntryから継承)
        width: 迷路の幅(セルの数)(LevelEntryから継承)
        height: 迷路の高さ(セルの数)(LevelEntryから継承)
        maze: 迷路の各セルの壁の情報。maze[y][x]の値は、上(1)・右(2)・
              下(4)・左(8)のビットが立っているとその方角に壁がある
    """
    maze: list[list[int]] = Field(default=[])

    @model_validator(mode="after")
    def validate_or_generate_maze(self) -> "LevelConfig":
        is_valid_maze = (
            len(self.maze) == self.height
            and all(len(row) == self.width for row in self.maze)
        )

        if not is_valid_maze:
            print("[Error] Invalid Maze")

            new_maze = MazeGenerator(
                size=(self.width, self.height),
                seed=0
            )
            object.__setattr__(self, "maze", new_maze.maze)

        return self


@dataclass(frozen=True)
class GameConfig:
    """
    ゲーム上で終始変化しない値を格納するデータクラス。

    Attributes:
        setting: config.jsonのlevels以外の設定
        window: ウィンドウの設定
        levels: 各レベルの設定のリスト
    """

    setting: JsonConfig
    window: WindowConfig
    levels: list[LevelConfig]


@dataclass
class SessionState:
    """
    新しいゲームを始めた時にリセットされる値を格納するデータクラス。

    Attributes:
        score: 今のスコア
        lives_left: 残機
        level_index: 今のレベルのlevels内での番号
        cheat: チートモードが有効ならTrue
    """

    score: int
    lives_left: int
    level_index: int
    cheat: bool


@dataclass
class LevelState:
    """
    次のlevelに進むとリセットされる値を格納するデータクラス。

    Attributes:
        characters: パックマンとゴーストのリスト
        pacgums: パックガムとスーパーパックガムのリスト
        ghost_mode: レベル全体のゴーストのモード
        scatter_time_left: SCATTERモードの残り時間(秒)
        chase_time_left: CHASEモードの残り時間(秒)
        eaten_time_left: EATENモードの残り時間(秒)
        frighten_time_left: FRIGHTENモードの残り時間(秒)
        house_time_left: HOUSEモードの残り時間(秒)
        game_time_left: このレベルの残り時間(秒)
        current_keys: 今のフレームで押されているキー。取得する前はNone
        pacman: charactersの中のパックマン(プロパティ)
        blinky: charactersの中のBlinky(プロパティ)
    """

    characters: list[Character]
    pacgums: list[PacGum | SuperPacGum]
    ghost_mode: GhostMode
    scatter_time_left: float
    chase_time_left: float
    eaten_time_left: float
    frighten_time_left: float
    house_time_left: float
    game_time_left: float
    current_keys: pg.key.ScancodeWrapper | None

    @property
    def pacman(self) -> PacMan:
        """
        charactersの中からパックマンを探して返す。

        Raises:
            ValueError: charactersにパックマンがいないとき
        """
        for character in self.characters:
            if isinstance(character, PacMan):
                return character
        raise ValueError("levelstate doesn't have pacman instance.")

    @property
    def blinky(self) -> Blinky:
        """
        charactersの中からBlinkyを探して返す。

        Raises:
            ValueError: charactersにBlinkyがいないとき
        """
        for character in self.characters:
            if isinstance(character, Blinky):
                return character
        raise ValueError("levelstate doesn't have blinky instance.")


class GameData:
    """
    プロジェクト全体で使用する変数をまとめたクラス。

    Attributes:
        config: ゲーム中に変化しない設定
        scene: 今のゲーム画面の状態
        session: ゲームをリスタートするとリセットされる状態
        level: レベルが変わるとリセットされる状態
    """

    config: GameConfig
    scene: GameScene
    session: SessionState
    level: LevelState

    def __init__(self, config: GameConfig) -> None:
        """
        メニュー画面・新しいセッション・レベル0の状態で初期化する。

        Args:
            config: ゲーム中に変化しない設定
        """
        self.config = config
        self.scene = GameScene.MENU
        self.session = self._init_session()
        self.level = self.reset_level_as(0)

    def _init_session(self) -> SessionState:
        """
        新しいゲームを始めるときのセッションの状態を作る。

        Returns:
            スコア0、残機は設定の値、レベル0、チート無効の状態
        """
        score = 0
        lives_left = self.config.setting.lives
        level_index = 0
        cheat = False

        return SessionState(
            score=score,
            lives_left=lives_left,
            level_index=level_index,
            cheat=cheat
        )

    def reset_level_as(self, level_index: int) -> LevelState:
        """
        指定したレベルを始めるときのレベルの状態を作る。

        キャラクターとパックガムを配置し、ゴーストはCHASEモードから始める。

        Args:
            level_index: 始めるレベルのlevels内での番号

        Returns:
            新しいレベルの状態
        """
        config = self.config.levels[level_index]
        characters = self._get_characters(config)
        pacgums = self._get_pacgums(config)
        ghost_mode = GhostMode.CHASE
        scatter_time_left = 0
        chase_time_lefft = Time.CHASE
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
        """
        パックマンと4体のゴーストを作る。

        Args:
            config: レベルの設定

        Returns:
            PacMan、Blinky、Pinky、Inky、Clydeの順のリスト
        """
        characters: list[Character] = []
        characters.append(PacMan(config))
        characters.append(Blinky(config))
        characters.append(Pinky(config))
        characters.append(Inky(config))
        characters.append(Clyde(config))
        return characters

    def _get_pacgums(self, config: LevelConfig) -> list[PacGum | SuperPacGum]:
        """
        レベルに置くパックガムを作る。

        迷路の四隅にスーパーパックガムを置き、迷路を縦横3つずつに分けた
        区画の中心にパックガムを置く。そこから残りの数のパックガムを
        隣のセルへ広げていく。

        Args:
            config: レベルの設定

        Returns:
            スーパーパックガムとパックガムのリスト
        """
        width = config.width
        height = config.height
        block_42 = self._get_block_42(config)
        num = self.config.setting.pacgum
        num = min(height * width - 4 - len(block_42), num)  # 四隅と42ブロックには置けない

        pacgums: list[PacGum | SuperPacGum] = [
            SuperPacGum(0, 0, config),
            SuperPacGum(width - 1, 0, config),
            SuperPacGum(width - 1, height - 1, config),
            SuperPacGum(0, height - 1, config)
        ]

        num_center = min(9, num)  # 9個の塊を作る
        centers, i = self._get_centers(num_center, block_42, config)
        pacgums += centers
        num -= i

        return self._spread_pacgums(num, pacgums, centers, config)

    def _get_centers(
        self, num: int, block_42: list[tuple[int, int]], config: LevelConfig
    ) -> tuple[list[PacGum], int]:
        """
        迷路を縦横3つずつに分けた区画の中心にパックガムを置く。

        左上の区画から順に置き、42の模様のセルは飛ばす。

        Args:
            num: 置くパックガムの最大数
            block_42: 42の模様のセルの座標のリスト
            config: レベルの設定

        Returns:
            置いたパックガムのリストと、置いた数のタプル
        """
        width = config.width
        height = config.height

        candidates = [
            # 上段
            ((width // 3 - 1) // 2, (height // 3 - 1) // 2),
            ((width // 3 - 1) // 2 + width // 3, (height // 3 - 1) // 2),
            ((width // 3 - 1) // 2 + 2 * (width // 3), (height // 3 - 1) // 2),
            # 中段
            ((width // 3 - 1) // 2, (height // 3 - 1) // 2 + height // 3),
            ((width // 3 - 1) // 2 + width // 3,
             (height // 3 - 1) // 2 + height // 3),
            ((width // 3 - 1) // 2 + 2 * (width // 3),
             (height // 3 - 1) // 2 + height // 3),
            # 下段
            ((width // 3 - 1) // 2,
             (height // 3 - 1) // 2 + 2 * (height // 3)),
            ((width // 3 - 1) // 2 + width // 3,
             (height // 3 - 1) // 2 + 2 * (height // 3)),
            ((width // 3 - 1) // 2 + 2 * (width // 3),
             (height // 3 - 1) // 2 + 2 * (height // 3)),
        ]

        result = []
        i = 0
        for candidate in candidates:
            if candidate in block_42:
                pass
            else:
                x, y = candidate
                result.append(PacGum(x, y, config))
                i += 1
            if i == num:
                break

        return (result, i)

    def _get_block_42(self, config: LevelConfig) -> list[tuple[int, int]]:
        """
        迷路の中央にある42の模様のセルの座標を求める。

        迷路の縦か横が模様の2倍より小さいときは、空のリストを返す。

        Args:
            config: レベルの設定

        Returns:
            42の模様のセルの座標のリスト
        """
        width = config.width
        height = config.height
        ft_small = [[1, 0, 0, 0, 1, 1, 1],
                    [1, 0, 0, 0, 0, 0, 1],
                    [1, 1, 1, 0, 1, 1, 1],
                    [0, 0, 1, 0, 1, 0, 0],
                    [0, 0, 1, 0, 1, 1, 1]
                    ]
        if len(ft_small) * 2 > height or len(ft_small[0]) * 2 > width:
            return []
        posy = int((height - len(ft_small)) / 2)
        posx = int((width - len(ft_small[0])) / 2)

        block_42 = []
        for y in range(len(ft_small)):
            for x in range(len(ft_small[0])):
                if ft_small[y][x] == 1:
                    block_42.append((posx + x, posy + y))

        return block_42

    def _spread_pacgums(
        self, num: int, pacgums: list[PacGum | SuperPacGum],
        centers: list[PacGum], config: LevelConfig
    ) -> list[PacGum | SuperPacGum]:
        """
        centersから隣のセルへ、パックガムをランダムに広げていく。

        広げ元のパックガムをランダムに選び、まだパックガムのない隣のセルに
        新しいパックガムを置く。置いたパックガムも次の広げ元になる。

        Args:
            num: 新しく置くパックガムの数
            pacgums: すでに置いたパックガムのリスト(このリストに追加する)
            centers: 最初の広げ元にするパックガムのリスト
            config: レベルの設定

        Returns:
            新しいパックガムを追加したpacgums
        """
        growable = centers

        while num and growable:
            current = random.choice(growable)
            neighbors = self._get_empty_neighbors(current, pacgums, config)
            if not neighbors:
                continue

            x, y = random.choice(neighbors)
            new = PacGum(x, y, config)
            pacgums.append(new)
            growable.append(new)
            num -= 1

        return pacgums

    def _get_empty_neighbors(
        self, pacgum: Character, pacgums: list[PacGum | SuperPacGum],
        config: LevelConfig
    ) -> list[tuple[int, int]]:
        """
        pacgumのセルから壁を通らずに行ける隣のセルのうち、パックガムがないものを求める。

        Args:
            pacgum: 広げ元のパックガム
            pacgums: すでに置いたパックガムのリスト
            config: レベルの設定

        Returns:
            パックガムのない隣のセルの座標のリスト
        """
        maze = config.maze
        neighbors = []
        x, y = int(pacgum.x), int(pacgum.y)

        if maze[y][x] & 1 == 0:
            neighbors.append((x, y - 1))
        if maze[y][x] & 2 == 0:
            neighbors.append((x + 1, y))
        if maze[y][x] & 4 == 0:
            neighbors.append((x, y + 1))
        if maze[y][x] & 8 == 0:
            neighbors.append((x - 1, y))

        result = []
        for neighbor in neighbors:
            if self._is_pacgum(neighbor, pacgums):
                pass
            else:
                result.append(neighbor)

        return result

    def _is_pacgum(
        self, cell: tuple[int, int], pacgums: list[PacGum | SuperPacGum]
    ) -> bool:
        """
        cellにすでにパックガムがあるかを判定する。

        Args:
            cell: 判定するセルの座標
            pacgums: すでに置いたパックガムのリスト

        Returns:
            パックガムがあればTrue
            そうでなければFalse
        """
        for pacgum in pacgums:
            if (int(pacgum.x), int(pacgum.y)) == cell:
                return True

        return False
