"""
ハイスコアの保存・読み込み・ランキング描画を行うモジュール。
"""

import json
from pathlib import Path
from typing import Any
import pygame


MAX_NAME_LENGTH = 10
MAX_RANKING_ENTRIES = 10


def resolve_highscore_path(filename: str) -> Path:
    """相対パスならプロジェクト直下基準のパスに変換して返す。"""
    path = Path(filename)
    if path.is_absolute():
        return path
    project_root = Path(__file__).resolve().parents[2]
    return project_root / path


def is_valid_name(name: Any) -> bool:
    """名前が10文字以内の英数字と空白のみで構成されているかを判定する。"""
    if not isinstance(name, str):
        return False
    if not (1 <= len(name) <= MAX_NAME_LENGTH) or not name.strip():
        return False
    return all(c == " " or (c.isascii() and c.isalnum()) for c in name)


def is_valid_score(score: Any) -> bool:
    """スコアが0以上の整数かを判定する。"""
    return (
        isinstance(score, int)
        and not isinstance(score, bool)
        and score >= 0
    )


def sanitize_name(name: str) -> str:
    """英数字と空白のみを残して10文字以内に整える(空なら PLAYER)。"""
    cleaned = "".join(
        c for c in name if c == " " or (c.isascii() and c.isalnum())
    )
    cleaned = cleaned.strip()[:MAX_NAME_LENGTH]
    return cleaned or "PLAYER"


def load_scores(path: Path) -> list[dict[str, Any]]:
    """JSONファイルから妥当なハイスコアエントリだけを読み込む。"""
    if not path.exists():
        return []

    try:
        content = path.read_text(encoding="utf-8").strip()
        if not content:
            return []
        loaded = json.loads(content)
    except (OSError, json.JSONDecodeError):
        return []

    if not isinstance(loaded, list):
        return []

    return [
        {"name": entry["name"], "score": entry["score"]}
        for entry in loaded
        if isinstance(entry, dict)
        and is_valid_name(entry.get("name"))
        and is_valid_score(entry.get("score"))
    ]


def save_score(
    name: str,
    score: int,
    filename: str,
) -> int:
    """
    プレイヤー名とスコアを検証し、上位10件だけをJSONファイルに保存する。

    Args:
        name: プレイヤー名(10文字以内、英数字と空白のみ)
        score: スコア(0以上の整数)
        filename: 保存先ファイルパス

    Returns:
        成功時は 0、不正なスコアや書き込み失敗時は 1
    """
    if not is_valid_score(score):
        return 1

    path = resolve_highscore_path(filename)
    scores = load_scores(path)
    scores.append({"name": sanitize_name(name), "score": score})
    scores.sort(key=lambda x: int(x["score"]), reverse=True)
    scores = scores[:MAX_RANKING_ENTRIES]

    try:
        with open(path, "w", encoding="utf-8") as f:
            json.dump(scores, f, ensure_ascii=False, indent=2)
    except OSError:
        return 1
    return 0


def get_ranking(filename: str) -> list[dict[str, Any]]:
    """
    保存されたハイスコアを降順に並べて上位10件を返す。

    Args:
        filename: 読み込み元ファイルパス

    Returns:
        スコア降順の辞書リスト(最大10件)
    """
    scores = load_scores(resolve_highscore_path(filename))
    scores.sort(key=lambda x: int(x["score"]), reverse=True)
    return scores[:MAX_RANKING_ENTRIES]


def clear_scores(filename: str) -> None:
    """ハイスコアファイルを空リストで初期化する。"""
    path = resolve_highscore_path(filename)
    with open(path, "w", encoding="utf-8") as f:
        json.dump([], f)


def create_ranking(
    width: int,
    height: int,
    scores: list[dict[str, Any]],
    y_start: int = 275,
) -> pygame.Surface:
    """ランキング表示用のSurfaceを生成して返す。"""
    surf = pygame.Surface((width, height), pygame.SRCALPHA)
    font_title = pygame.font.SysFont("arialblack", 22)
    font_score = pygame.font.SysFont("arial", 20, bold=True)

    box_x = int(width * 0.1)
    box_w = int(width * 0.8)
    box_y = y_start - 25
    box_h = 250
    box = pygame.Rect(box_x, box_y, box_w, box_h)
    pygame.draw.rect(surf, (80, 180, 255), box, width=2, border_radius=12)

    title_surf = font_title.render("RANKING (TOP 10)", True, (255, 215, 0))
    title_rect = title_surf.get_rect(center=(width / 2, y_start + 5))
    surf.blit(title_surf, title_rect)

    if not scores:
        empty_surf = font_score.render(
            "No scores yet", True, (180, 180, 180)
        )
        empty_rect = empty_surf.get_rect(
            center=(width / 2, box_y + box_h // 2 + 15)
        )
        surf.blit(empty_surf, empty_rect)
        return surf

    mid_x = width // 2
    pygame.draw.line(
        surf, (50, 90, 130), (mid_x, y_start + 38), (mid_x, box_y + box_h - 18)
    )

    pad = 24
    for i, entry in enumerate(scores[:MAX_RANKING_ENTRIES]):
        color = (255, 100, 100) if i == 0 else (255, 255, 255)
        row_y = y_start + 42 + (i % 5) * 36
        if i < 5:
            left_x = box_x + pad
            right_x = mid_x - pad
        else:
            left_x = mid_x + pad
            right_x = box_x + box_w - pad

        name_surf = font_score.render(
            f"{i + 1}. {entry['name']}", True, color
        )
        score_surf = font_score.render(
            f"{entry['score']} pts", True, color
        )
        surf.blit(name_surf, name_surf.get_rect(topleft=(left_x, row_y)))
        surf.blit(score_surf, score_surf.get_rect(topright=(right_x, row_y)))

    return surf
