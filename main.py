import pygame as pg
from src.menu.menu_start import menu_start
from src.menu.menu_end import menu_end
from src.game.play_game import play_game
from src.data.enums import GameScene


def main() -> None:
    WIDTH = 800
    HEIGHT = 600
    pg.init()
    screen = pg.display.set_mode((WIDTH, HEIGHT))

    state = GameScene.MENU
    while True:
        if state == GameScene.MENU:
            state = menu_start(WIDTH, HEIGHT, screen=screen)
        elif state == GameScene.GAME:
            state = play_game(WIDTH, HEIGHT, screen=screen)
        elif state == GameScene.GAME_CLEAR:
            state = menu_end(WIDTH, HEIGHT, win=True, screen=screen)
        elif state == GameScene.GAME_OVER:
            state = menu_end(WIDTH, HEIGHT, win=False, screen=screen)


if __name__ == "__main__":
    main()


#class GameScene(Enum):
#    """
#    ゲームの画面の状態を列挙。
#    """
#    MENU = auto()
#    HIGHSCORE = auto()
#    INSTRUCTION = auto()
#    GAME = auto()
#    PAUSE = auto()
#    LEVEL_CLEARE = auto()
#    GAME_OVER = auto()
#    GAME_CLEAR = auto()
