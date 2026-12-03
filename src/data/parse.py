"""
コマンドライン引数で渡された設定ファイルを読み込み、GameDataを作るモジュール。

Parser : 設定ファイルを読み込んでGameDataを作るクラス
"""

from typing import Any, cast
from src.data.datas import (
    JsonConfig, LevelConfig, WindowConfig, GameConfig, GameData
)
from mazegenerator import MazeGenerator  # type: ignore[import-untyped]
import sys
import json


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

    def _divide_json_data(self) -> tuple[dict[Any, Any], dict[Any, Any]]:
        """
        設定をlevelsとそれ以外に分ける。

        Returns:
            levels以外の設定の辞書と、levelsの値のタプル
        """
        data_without_levels = {
            k: v for k, v in self._raw_json_data.items() if k != "levels"
        }
        data_raw_levels = {
            k: v for k, v in self._raw_json_data.items() if k == "levels"
        }
        data_levels = data_raw_levels["levels"]

        return (data_without_levels, data_levels)

    def _add_to_jsonconfig(self) -> JsonConfig:
        """levels以外の設定からJsonConfigを作る。"""
        return JsonConfig(**self._json_data_without_levels)

    def _add_to_levelconfigs(self) -> list[LevelConfig]:
        """
        levelsの各レベルについて迷路を作り、LevelConfigのリストを作る。

        迷路のシード値は、レベル0では設定のseedを使う。
        それ以外では0を使う。
        なお、mazegeneratorでは、seedが0の時はランダムな迷路を生成する。

        Returns:
            各レベルのLevelConfigのリスト
        """
        levelconfigs = []
        for level_data in self._json_data_levels:
            level = level_data.get("level", 1)
            width = level_data.get("width", 20)
            height = level_data.get("height", 20)
            
            mazegen = MazeGenerator(
                size=(width, height),
                seed=0 if level != 0 else self._jsonconfig.seed
            )
            maze = mazegen.maze
            levelconfig = LevelConfig(
                level=level,
                width=width,
                height=height,
                maze=maze
            )
            levelconfigs.append(levelconfig)

        return levelconfigs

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
