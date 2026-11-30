"""
バックエンドのテスト用にClaude Codeで作成。
使用せず、後でこれは消す。

テスト用のエントリーポイント。レベル0だけを動かす。

実行方法:
    .venv/bin/python -m src config.json

毎フレームの処理:
    1. イベント処理(ウィンドウの×ボタン、ESCで終了)
    2. 押されているキーを LevelState.current_keys に入れる
    3. Level.update() でキャラクター・パックガムなどの情報を更新する
    4. GameData の情報をもとに画面を描画する(テスト用の簡易描画)
"""

import pygame as pg
from src.data.parse import Parser
from src.data.datas import GameData
from src.data.enums import GameScene
from src.game.level import Level
from src.character.pacman import PacMan
from src.character.ghosts import Blinky, Pinky, Inky, Clyde
from src.character.pacgums import PacGum, SuperPacGum
from src.character.character import Character


BG_COLOR = (0, 0, 0)
WALL_COLOR = (33, 33, 222)
CHARACTER_COLORS: dict[type, tuple[int, int, int]] = {
    PacMan: (255, 255, 0),
    Blinky: (255, 0, 0),
    Pinky: (255, 184, 255),
    Inky: (0, 255, 255),
    Clyde: (255, 184, 82),
}
PACGUM_COLOR = (255, 255, 255)


def get_cell_size(data: GameData) -> int:
    """
    迷路がウィンドウに収まるように、1セルの大きさ(px)を求める。
    """
    maze = data.config.levels[0].maze
    maze_h = len(maze)
    maze_w = len(maze[0])
    window = data.config.window
    return min(window.width // maze_w, window.height // maze_h)


def to_pixel(x: float, y: float, cell: int) -> tuple[int, int]:
    """
    迷路の座標(セルの中心が整数)をピクセル座標に変換する。
    """
    return (int((x + 0.5) * cell), int((y + 0.5) * cell))


def draw_maze(screen: pg.Surface, data: GameData, cell: int) -> None:
    """
    迷路の壁を描く。ビットは UP=1, RIGHT=2, DOWN=4, LEFT=8。
    (mazegenerator と Character._is_open と同じ対応)
    """
    maze = data.config.levels[0].maze
    for y, row in enumerate(maze):
        for x, value in enumerate(row):
            left = x * cell
            top = y * cell
            right = left + cell
            bottom = top + cell
            walls = [
                (1, (left, top), (right, top)),
                (2, (right, top), (right, bottom)),
                (4, (left, bottom), (right, bottom)),
                (8, (left, top), (left, bottom)),
            ]
            for bit, start, end in walls:
                if value & bit:
                    pg.draw.line(screen, WALL_COLOR, start, end, 2)


def draw_pacgums(screen: pg.Surface, data: GameData, cell: int) -> None:
    """
    まだ食べられていない(exit が True の)パックガムを描く。
    """
    for pacgum in data.level.pacgums:
        if isinstance(pacgum, (PacGum, SuperPacGum)) and not pacgum.exit:
            continue
        radius = cell // 4 if isinstance(pacgum, SuperPacGum) else cell // 10
        pos = to_pixel(pacgum.x, pacgum.y, cell)
        pg.draw.circle(screen, PACGUM_COLOR, pos, max(radius, 1))


def draw_character(screen: pg.Surface, character: Character,
                   cell: int) -> None:
    color = CHARACTER_COLORS.get(type(character), (128, 128, 128))
    pos = to_pixel(character.x, character.y, cell)
    pg.draw.circle(screen, color, pos, max(cell // 3, 1))


def draw(screen: pg.Surface, data: GameData, font: pg.font.Font,
         cell: int) -> None:
    """
    テスト用の簡易描画。GameData を読むだけで、値は変更しない。
    """
    screen.fill(BG_COLOR)
    draw_maze(screen, data, cell)
    draw_pacgums(screen, data, cell)
    for character in data.level.characters:
        draw_character(screen, character, cell)

    info = (
        f"score: {data.session.score}  "
        f"lives: {data.session.lives_left}  "
        f"mode: {data.level.ghost_mode.name}  "
        f"time: {data.level.game_time_left:.1f}"
    )
    text = font.render(info, True, (255, 255, 255))
    screen.blit(text, (4, data.config.window.height - text.get_height() - 4))
    pg.display.flip()


def main() -> None:
    parser = Parser()
    data = parser.gamedata
    # テスト用なのでレベル0のみ。GameData の初期化時に reset_level_as(0) 済み。
    data.scene = GameScene.GAME

    pg.init()
    window = data.config.window
    screen = pg.display.set_mode((window.width, window.height))
    pg.display.set_caption("Pac-Man (level 0 test)")
    font = pg.font.Font(None, 24)
    cell = get_cell_size(data)

    level = Level(data)
    running = True
    try:
        while running:
            for event in pg.event.get():
                if event.type == pg.QUIT:
                    running = False
                elif event.type == pg.KEYDOWN and event.key == pg.K_ESCAPE:
                    running = False

            data.level.current_keys = pg.key.get_pressed()
            # フレームの経過時間(dt)の計算も含めて Level.update() に任せる
            level.update()
            draw(screen, data, font, cell)
    finally:
        pg.quit()


if __name__ == "__main__":
    main()
