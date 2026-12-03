"""
ゲームクリア / ゲームオーバー画面と名前入力・スコア保存を行うモジュール。
"""

import sys
import pygame as pg
from src.data.datas import GameData
from src.data.enums import GameScene
from src.data.highscore import save_score


def menu_end(data: GameData, screen: pg.Surface) -> GameScene:
    """
    終了画面を表示し、名前入力を受け付けてスコアを保存した後 MENU へ戻す。

    Args:
        data: ゲーム全体の状態と設定を保持する GameData
        screen: 描画先の Surface

    Returns:
        次に遷移する GameScene (GameScene.MENU)
    """
    width, height = screen.get_size()
    win = data.scene == GameScene.GAME_CLEAR
    score = data.session.score
    highscore_filename = data.config.setting.highscore_filename

    if win:
        state = "GAME CLEAR"
        text_col = (255, 255, 255)
    else:
        state = "GAME OVER"
        text_col = (255, 0, 0)

    pg.display.set_caption(f"Pac-Man - {state}")
    title_font = pg.font.SysFont("arialblack", 96)
    font = pg.font.SysFont("arialblack", 36)
    score_col = (157, 204, 224)

    img = title_font.render(state, True, text_col)
    score_text = font.render(f"SCORE : {score}", True, (255, 255, 0))
    prompt = font.render("Input your name :", True, score_col)
    title_spot = img.get_rect(center=(width / 2, height / 5))
    score_val_spot = score_text.get_rect(center=(width / 2, height / 5 + 90))
    prompt_spot = prompt.get_rect(center=(width / 2, height / 2))

    name = ""
    confirmed_name = ""
    clock = pg.time.Clock()

    while True:
        screen.fill((0, 0, 0))
        input_box = font.render(name + "|", True, (255, 220, 100))
        input_spot = input_box.get_rect(center=(width / 2, height / 2 + 65))

        screen.blit(img, title_spot)
        screen.blit(score_text, score_val_spot)
        screen.blit(prompt, prompt_spot)
        screen.blit(input_box, input_spot)

        for event in pg.event.get():
            if event.type == pg.QUIT:
                pg.quit()
                sys.exit()

            if event.type == pg.KEYDOWN:
                if event.key == pg.K_RETURN:
                    confirmed_name = name.strip() or "PLAYER"
                    break
                if event.key == pg.K_ESCAPE:
                    return GameScene.MENU
                if event.key == pg.K_BACKSPACE:
                    name = name[:-1]
                elif event.key == pg.K_SPACE:
                    if len(name) < 10:
                        name += " "
                elif (
                    len(name) < 10
                    and event.unicode.isascii()
                    and event.unicode.isalnum()
                ):
                    name += event.unicode

        pg.display.update()

        if confirmed_name:
            save_score(confirmed_name, score, highscore_filename)
            back = font.render(
                f"Score saved! ({confirmed_name})", True, (120, 255, 160)
            )
            back2 = font.render(
                "Back to title...", True, (255, 255, 255)
            )
            back_spot = back.get_rect(center=(width / 2, height / 2 + 135))
            back2_spot = back2.get_rect(center=(width / 2, height / 2 + 190))
            screen.blit(back, back_spot)
            screen.blit(back2, back2_spot)
            pg.display.update()

            deadline = pg.time.get_ticks() + 1500
            while pg.time.get_ticks() < deadline:
                for event in pg.event.get():
                    if event.type == pg.QUIT:
                        pg.quit()
                        sys.exit()
                    if event.type == pg.KEYDOWN:
                        return GameScene.MENU
                clock.tick(60)
            return GameScene.MENU

        clock.tick(60)
