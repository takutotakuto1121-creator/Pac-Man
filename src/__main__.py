"""
バックエンドのテスト用にClaude Codeで作成。
使用せず、後でこれは消す。
ykojimaさん、このファイルは関係ないので無視して下さい。後で消します。

テスト用のエントリーポイント。レベル0だけを動かす。

実行方法:
    .venv/bin/python -m src config.json

毎フレームの処理:
    1. イベント処理(ウィンドウの×ボタン、ESCで終了)
    2. Level.update() でキー入力の取得とキャラクター・パックガムなどの更新をする
    3. Level.draw() で迷路とキャラクターを描画する
    4. pg.display.flip() で画面に反映する
"""

import pygame as pg
from src.data.parse import Parser
from src.data.enums import GameScene
from src.game.level import Level


def main() -> None:
    parser = Parser()
    data = parser.gamedata
    # テスト用なのでレベル0のみ。GameData の初期化時に reset_level_as(0) 済み。
    data.scene = GameScene.GAME

    pg.init()
    window = data.config.window
    screen = pg.display.set_mode((window.width, window.height))
    pg.display.set_caption("Pac-Man (level 0 test)")

    level = Level(data)
    running = True
    try:
        while running:
            for event in pg.event.get():
                if event.type == pg.QUIT:
                    running = False
                elif event.type == pg.KEYDOWN and event.key == pg.K_ESCAPE:
                    running = False

            # キー入力の取得とフレームの経過時間(dt)の計算も Level.update() に任せる
            level.update()
            level.draw(screen)
            pg.display.flip()
    finally:
        pg.quit()


if __name__ == "__main__":
    main()
