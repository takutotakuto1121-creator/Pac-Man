import pygame as pg
import sys


def menu_start(
    WIDTH: int = 800,
    HEIGHT: int = 600,
    screen: pg.Surface | None = None,
) -> None:
    if screen is None:
        pg.init()
        screen = pg.display.set_mode((WIDTH, HEIGHT))
    else:
        WIDTH, HEIGHT = screen.get_size()
    pg.display.set_caption("Start Menu")
    game_paused = False
    title_font = pg.font.SysFont("arialblack", 120)
    font = pg.font.SysFont("arialblack", 40)
    TEXT_COL = (255, 255, 0)
    TITLE_COL = (255, 255, 255)
    SCORE_COL = (157, 204, 224)
    run = True
    while run:
        screen.fill((0, 0, 0))
        if game_paused is True:
            pass
        else:
            img = title_font.render("Pac-Man", True, TEXT_COL)
            start = font.render("Push space to start", True, TITLE_COL)
            score = font.render("High scores:", True, SCORE_COL)
            title_spot = img.get_rect(center=(WIDTH / 2, HEIGHT / 4))
            score_spot = score.get_rect(center=(WIDTH / 2, HEIGHT / 2 + 70))
            intro_spot = start.get_rect(center=(WIDTH / 2, HEIGHT / 2 - 30))
            screen.blit(img, title_spot)
            screen.blit(start, intro_spot)
            screen.blit(score, score_spot)
            # hish scoreのリストを後でのせる
        for event in pg.event.get():
            if event.type == pg.KEYDOWN:
                if event.key == pg.K_SPACE:
                    return
                if event.key == pg.K_ESCAPE:
                    pg.quit()
                    sys.exit()
            if event.type == pg.QUIT:
                pg.quit()
                sys.exit()

        pg.display.update()


if __name__ == "__main__":
    menu_start(800, 600)
