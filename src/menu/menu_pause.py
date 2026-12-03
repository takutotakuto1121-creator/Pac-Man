"""
一時停止画面を描画・制御するモジュール。
"""

import sys
import pygame as pg
from src.data.enums import GameScene
from src.game.level import Level


def menu_pause(screen: pg.Surface, level: Level) -> GameScene:
    """一時停止画面を表示し、再開またはメニュー復帰を待つ。"""
    width, height = screen.get_size()
    font_title = pg.font.SysFont("arialblack", 72)
    font_sub = pg.font.SysFont("arialblack", 30)

    overlay = pg.Surface((width, height), pg.SRCALPHA)
    overlay.fill((0, 0, 0, 150))

    title = font_title.render("PAUSED", True, (255, 255, 0))
    resume = font_sub.render(
        "Press SPACE / P to resume", True, (255, 255, 255)
    )
    back = font_sub.render(
        "Press ESC to return to menu", True, (200, 200, 200)
    )
    title_rect = title.get_rect(center=(width / 2, height / 2 - 60))
    resume_rect = resume.get_rect(center=(width / 2, height / 2 + 20))
    back_rect = back.get_rect(center=(width / 2, height / 2 + 70))

    clock = pg.time.Clock()
    while True:
        level.draw(screen)
        screen.blit(overlay, (0, 0))
        screen.blit(title, title_rect)
        screen.blit(resume, resume_rect)
        screen.blit(back, back_rect)
        pg.display.flip()

        for event in pg.event.get():
            if event.type == pg.QUIT:
                pg.quit()
                sys.exit()
            if event.type == pg.KEYDOWN:
                if event.key in (pg.K_SPACE, pg.K_p, pg.K_e):
                    return GameScene.GAME
                if event.key == pg.K_ESCAPE:
                    return GameScene.MENU

        clock.tick(60)
