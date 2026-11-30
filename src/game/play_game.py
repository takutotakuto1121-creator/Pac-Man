import sys
import pygame as pg
from mazegenerator import MazeGenerator
from maze import draw_walls
from src.data.enums import GameScene


def play_game(
    WIDTH: int = 800,
    HEIGHT: int = 600,
    screen: pg.Surface | None = None,
) -> GameScene:
    if screen is None:
        pg.init()
        screen = pg.display.set_mode((WIDTH, HEIGHT))
    else:
        WIDTH, HEIGHT = screen.get_size()
    pg.display.set_caption("Pac-Man")
    rows = 17
    cols = 17
    mg = MazeGenerator(
        size=(rows, cols),
        perfect=False,
        entry_cell=(0, 0),
        exit_cell=(-1, -1),
    )
    # パラメータ読み込みは後で修正してもらう

    mg.generate()

    TILE = min((WIDTH - 80) // cols, (HEIGHT - 80) // rows)
    clock = pg.time.Clock()

    run = True
    while run:
        for event in pg.event.get():
            if event.type == pg.QUIT:
                pg.quit()
                sys.exit()
            if event.type == pg.KEYDOWN:
                if event.key == pg.K_RETURN:
                    return GameScene.GAME_CLEAR  # EnterでGAME CLEAR
                if event.key == pg.K_ESCAPE:
                    return GameScene.GAME_OVER   # ESCでGAME OVER

        screen.fill((0, 0, 0))
        draw_walls(screen, mg.maze, TILE)

        pg.display.update()
        clock.tick(60)
    return GameScene.GAME_OVER


if __name__ == "__main__":
    play_game(1200, 1400)
