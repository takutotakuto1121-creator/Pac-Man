"""
コマンドライン引数で渡された設定ファイルを読み込み、GameDataを作るモジュール。

Parser : 設定ファイルを読み込んでGameDataを作るクラス
"""

from typing import Any, cast
from src.data.datas import (
    JsonConfig, LevelEntry, LevelConfig, WindowConfig, GameConfig, GameData
)
from mazegenerator import MazeGenerator  # type: ignore[import-untyped]
import sys
import json


DEFAULT_LEVELS: list[dict[str, int]] = [
    {"level": 1, "width": 20, "height": 20}
]


class Parser:
    """
    コマンドライン引数で渡された設定ファイルを読み込み、GameDataを作るクラス。

    インスタンスを作ると、読み込みからGameDataの作成までを行う。
    作ったGameDataはgamedataプロパティで取り出す。
    """

    def __init__(self) -> None:
        """
        設定ファイルを読み込み、各レベルの迷路を作り、GameDataを作る。

        Raises:
            ValueError: コマンドライン引数がちょうど1つでないとき、
                        JSONとして読めないとき、設定の値が不正なとき
            OSError: 設定ファイルを開けないとき
        """
        self._config_file = self._parse_args()
        self._raw_json_data = self._parse_json()
        self._json_data_without_levels, self._json_data_levels = (
            self._divide_json_data()
        )
        self._jsonconfig = self._add_to_jsonconfig()
        self._levelconfigs = self._add_to_levelconfigs()
        self._windowconfig = self._get_windowconfig()
        self._gameconfig = self._get_gameconfig()
        self._gamedata = self._get_gamedata()

    @property
    def gamedata(self) -> GameData:
        """読み込んだ設定から作ったGameData。"""
        return self._gamedata

    def _parse_args(self) -> str:
        """
        コマンドライン引数から設定ファイルのパスを取り出す。

        Returns:
            設定ファイルのパス

        Raises:
            ValueError: コマンドライン引数がちょうど1つでないとき
        """
        if len(sys.argv) != 2:
            raise ValueError("Program must take exactly one argument!")

        return sys.argv[1]

    def _parse_json(self) -> dict[Any, Any]:
        """
        設定ファイルを読み込み、JSONとして解析する。

        各行の前後の空白を取り除き、#で始まる行はコメントとして読み飛ばす。
        許されるkey(keys)に含まれないkeyの情報は無視する。

        Returns:
            設定ファイルの内容の辞書
        """
        keys = [
            "highscore_filename",
            "lives",
            "pacgum",
            "points_per_pacgum",
            "points_per_super_pacgum",
            "points_per_ghost",
            "seed",
            "level_max_time",
            "levels"
        ]
        with open(self._config_file) as f:
            content = f.read()
            new_content = ""

            for line in content.split("\n"):
                line = line.strip()
                if line.startswith("#"):
                    pass
                else:
                    new_content += line

        raw_data = cast(dict[Any, Any], json.loads(new_content))
        data = {k: v for k, v in raw_data.items() if k in keys}

        return data

    def _divide_json_data(self) -> tuple[dict[Any, Any], list[Any]]:
        """
        設定をlevelsとそれ以外に分ける。

        levelsがない、リストでない、空のときは、メッセージを出して
        既定のレベル(DEFAULT_LEVELS)を使う。

        Returns:
            levels以外の設定の辞書と、levelsの値のタプル
        """
        data_without_levels = {
            k: v for k, v in self._raw_json_data.items() if k != "levels"
        }
        data_levels = self._raw_json_data.get("levels")
        if not isinstance(data_levels, list) or len(data_levels) == 0:
            print("[Error] 'levels' is missing or invalid. "
                  "Using default level.")
            data_levels = DEFAULT_LEVELS

        return (data_without_levels, data_levels)

    def _add_to_jsonconfig(self) -> JsonConfig:
        """levels以外の設定からJsonConfigを作る。"""
        return JsonConfig(**self._json_data_without_levels)

    def _add_to_levelconfigs(self) -> list[LevelConfig]:
        """
        levelsの各レベルについて値をチェックし、LevelConfigのリストを作る。

        辞書でない要素はメッセージを出して読み飛ばす。
        有効な要素が1つもないときは、既定のレベルを使う。

        Returns:
            各レベルのLevelConfigのリスト
        """
        keys = ("level", "width", "height")
        levelconfigs = []
        for level_data in self._json_data_levels:
            if not isinstance(level_data, dict):
                print(f"[Error] Invalid level entry {level_data!r}. "
                      "Skipped.")
                continue
            entry = LevelEntry(
                **{k: v for k, v in level_data.items() if k in keys}
            )
            levelconfigs.append(self._make_levelconfig(entry))

        if not levelconfigs:
            print("[Error] No valid level. Using default level.")
            levelconfigs.append(self._make_levelconfig(LevelEntry()))

        return levelconfigs

    def _make_levelconfig(self, entry: LevelEntry) -> LevelConfig:
        """
        チェック済みのレベルの値から迷路を作り、LevelConfigを作る。

        迷路のシード値は、レベル0では設定のseedを使う。
        それ以外では0を使う。
        なお、mazegeneratorでは、seedが0の時はランダムな迷路を生成する。

        Args:
            entry: チェック済みのlevelsの1要素

        Returns:
            迷路を含むLevelConfig
        """
        mazegen = MazeGenerator(
            size=(entry.width, entry.height),
            seed=0 if entry.level != 0 else self._jsonconfig.seed
        )
        return LevelConfig(**entry.model_dump(), maze=mazegen.maze)

    def _get_windowconfig(self) -> WindowConfig:
        """既定値のWindowConfigを作る。"""
        return WindowConfig()

    def _get_gameconfig(self) -> GameConfig:
        """読み込んだ設定をまとめてGameConfigを作る。"""
        return GameConfig(
            self._jsonconfig,
            self._windowconfig,
            self._levelconfigs
        )

    def _get_gamedata(self) -> GameData:
        """GameConfigからGameDataを作る。"""
        return GameData(self._gameconfig)
