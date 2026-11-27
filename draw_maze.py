import sys
import pygame as pg
from mazegenerator import MazeGenerator


def draw_maze(WIDTH: int, HEIGHT: int) -> None:
    pg.init()
    screen = pg.display.set_mode((WIDTH, HEIGHT))
    pg.display.set_caption("Maze")
    rows = 15
    cols = 15
    mg = MazeGenerator(
        size=(rows, cols),
        perfect=False,
        entry_cell=(0, 0),
        exit_cell=(-1, -1),
    )
    # パラメータ読み込みは後で修正してもらう

    mg.generate()

    TILE = min((WIDTH - 80) // cols, (HEIGHT - 80) // rows)
    offset_x = (WIDTH - cols * TILE) // 2
    offset_y = (HEIGHT - rows * TILE) // 2

    WALL_COL = (155, 225, 225)  # 青色の壁
    THICK = 7               # 線の太さ

    run = True
    while run:
        for event in pg.event.get():
            if event.type == pg.QUIT:
                run = False
                pg.quit()
                sys.exit()

        screen.fill((0, 0, 0))



        pg.display.update()


if __name__ == "__main__":
    draw_maze(600, 800)
