"""
スタートメニュー画面を描画・制御するモジュール。
"""

import sys
import pygame as pg
from src.data.datas import GameData
from src.data.enums import GameScene
from src.data.highscore import create_ranking, get_ranking


def menu_start(data: GameData, screen: pg.Surface) -> GameScene:
    """
    スタートメニュー画面を表示し、次に遷移するシーンを返す。

    Args:
        data: ゲーム全体の状態と設定を保持する GameData
        screen: 描画先の Surface

    Returns:
        次に遷移する GameScene
    """
    width, height = screen.get_size()
    highscore_filename = data.config.setting.highscore_filename

    pg.display.set_caption("Pac-Man - Start Menu")
    title_font = pg.font.SysFont("arialblack", 84)
    font = pg.font.SysFont("arialblack", 30)
    sub_font = pg.font.SysFont("arialblack", 20)
    text_col = (255, 255, 0)
    title_col = (255, 255, 255)
    sub_col = (180, 220, 255)

    ranking_surf = create_ranking(
        width,
        height,
        get_ranking(highscore_filename),
        y_start=275,
    )
    img = title_font.render("Pac-Man", True, text_col)
    start = font.render("Push SPACE to start", True, title_col)
    guide = sub_font.render(
        "Press H for How to Play  |  Press ESC to Quit", True, sub_col
    )
    title_spot = img.get_rect(center=(width / 2, 85))
    intro_spot = start.get_rect(center=(width / 2, 170))
    guide_spot = guide.get_rect(center=(width / 2, 212))

    clock = pg.time.Clock()
    while True:
        screen.fill((0, 0, 0))
        screen.blit(img, title_spot)
        screen.blit(start, intro_spot)
        screen.blit(guide, guide_spot)
        screen.blit(ranking_surf, (0, 0))

        for event in pg.event.get():
            if event.type == pg.KEYDOWN:
                if event.key == pg.K_SPACE:
                    return GameScene.GAME
                if event.key == pg.K_h:
                    return GameScene.INSTRUCTION
                if event.key == pg.K_ESCAPE:
                    pg.quit()
                    sys.exit()
            if event.type == pg.QUIT:
                pg.quit()
                sys.exit()

        pg.display.update()
        clock.tick(60)
