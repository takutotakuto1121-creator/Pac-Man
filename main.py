import pygame as pg
from src.menu.menu_start import menu_start
from src.menu.menu_end import menu_end
from src.game.play_game import play_game


def main() -> None:
    WIDTH = 800
    HEIGHT = 600
    pg.init()
    screen = pg.display.set_mode((WIDTH, HEIGHT))

    while True:
        menu_start(WIDTH, HEIGHT, screen=screen)
        win = play_game(WIDTH, HEIGHT, screen=screen)
        menu_end(WIDTH, HEIGHT, win=win, screen=screen)


if __name__ == "__main__":
    main()
