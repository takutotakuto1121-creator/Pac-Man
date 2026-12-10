"""
Pac-Man のエントリーポイント。

設定ファイルを読み込み、メニュー・ゲーム本編・一時停止・終了画面の
各シーンを切り替えてメインループを回す。

実行方法:
    python3 pac-man.py config.json
"""

import os
import sys
from pathlib import Path
import pygame as pg
from src.data.datas import GameData
from src.data.enums import GameScene
from src.data.parse import Parser
from src.game.level import Level
from src.menu.menu_end import menu_end
from src.menu.menu_guide import menu_guide
from src.menu.menu_pause import menu_pause
from src.menu.menu_start import menu_start


def _reset_session(data: GameData) -> None:
    """新しいゲームを開始するためにセッションとレベル0を初期化する。"""
    data.session.score = 0
    data.session.lives_left = data.config.setting.lives
    data.session.level_index = 0
    data.session.cheat = False
    data.level = data.reset_level_as(0)


def main() -> None:
    """アプリケーションのメインループ。"""
    if getattr(sys, "frozen", False):
        os.chdir(Path(sys.executable).resolve().parent)
        if len(sys.argv) == 1:
            sys.argv.append("config.json")

    try:
        parser = Parser()
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)
    data = parser.gamedata
    window = data.config.window

    pg.init()
    screen = pg.display.set_mode((window.width, window.height))
    pg.display.set_caption("Pac-Man")

    level = Level(data)
    running = True

    try:
        while running:
            if data.scene == GameScene.MENU:
                next_scene = menu_start(data, screen)
                if next_scene == GameScene.GAME:
                    _reset_session(data)
                    pg.display.set_caption("Pac-Man")
                data.scene = next_scene

            elif data.scene == GameScene.INSTRUCTION:
                data.scene = menu_guide(data, screen)

            elif data.scene == GameScene.GAME:
                for event in pg.event.get():
                    if event.type == pg.QUIT:
                        running = False
                    elif (
                        event.type == pg.KEYDOWN
                        and event.key == pg.K_ESCAPE
                    ):
                        data.scene = GameScene.PAUSE

                if not running:
                    break

                level.update()
                level.draw(screen)
                pg.display.flip()

            elif data.scene == GameScene.PAUSE:
                data.scene = menu_pause(screen, level)

            elif data.scene == GameScene.LEVEL_CLEARE:
                level.start_next_level()

            elif data.scene in (GameScene.GAME_CLEAR, GameScene.GAME_OVER):
                data.scene = menu_end(data, screen)

            else:
                data.scene = GameScene.MENU
    except KeyboardInterrupt:
        pass
    finally:
        pg.quit()


if __name__ == "__main__":
    main()
