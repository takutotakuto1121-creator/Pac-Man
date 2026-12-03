"""
遊び方(操作方法・ルール)画面を描画・制御するモジュール。
"""

import sys
import pygame as pg
from src.data.datas import GameData
from src.data.enums import GameScene


def menu_guide(data: GameData, screen: pg.Surface) -> GameScene:
    """遊び方画面を表示し、キー入力でメニュー画面に戻る。"""
    width, height = screen.get_size()
    s = data.config.setting

    pg.display.set_caption("Pac-Man - How to Play")
    title_font = pg.font.SysFont("arialblack", 50)
    font = pg.font.SysFont("arial", 22, bold=True)

    cyan = (100, 220, 255)
    white = (255, 255, 255)
    lines = [
        ("[ CONTROLS ]", cyan),
        ("Arrow / WASD  -  Move Pac-Man", white),
        ("P / E / ESC  -  Pause Game", white),
        ("C  -  Cheat Mode", white),
        ("N / Q  -  Skip Level (Cheat)", white),
        ("", white),
        ("[ SCORING & RULES ]", cyan),
        (f"Pac-Gum  -  +{s.points_per_pacgum} pts", white),
        (f"Super Pac-Gum  -  +{s.points_per_super_pacgum} pts", white),
        (f"Frightened Ghost  -  +{s.points_per_ghost} pts", white),
        (f"Lives  -  {s.lives}", white),
        (f"Time Limit  -  {s.level_max_time}s", white),
    ]

    title = title_font.render("HOW TO PLAY", True, (255, 255, 0))
    back = font.render("Press SPACE or ESC to return", True, (180, 180, 180))
    rendered = [
        (font.render(text, True, col), 148 + i * 30)
        for i, (text, col) in enumerate(lines)
        if text
    ]
    box = pg.Rect(int(width * 0.1), 115, int(width * 0.8), height - 200)

    clock = pg.time.Clock()
    while True:
        screen.fill((0, 0, 0))
        screen.blit(title, title.get_rect(center=(width / 2, 60)))
        pg.draw.rect(screen, (80, 180, 255), box, width=2, border_radius=12)

        for surf, y in rendered:
            screen.blit(surf, surf.get_rect(center=(width / 2, y)))

        screen.blit(back, back.get_rect(center=(width / 2, height - 42)))

        for event in pg.event.get():
            if event.type == pg.QUIT:
                pg.quit()
                sys.exit()
            if event.type == pg.KEYDOWN:
                if event.key in (pg.K_ESCAPE, pg.K_SPACE):
                    return GameScene.MENU

        pg.display.update()
        clock.tick(60)
