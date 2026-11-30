import json
from pathlib import Path
import pygame


def save_score(name: str, score: int) -> int:
    path = Path("highscore.json")

    if path.exists() and path.read_text(encoding="utf-8").strip():
        with open(path, "r", encoding="utf-8") as f:
            scores = json.load(f)
    else:
        scores = []
        return 1

    scores.append({"name": name, "score": score})
    with open(path, "w", encoding="utf-8") as f:
        json.dump(scores, f, ensure_ascii=False)
    return 0


def get_ranking() -> list:
    path = Path("highscore.json")
    if path.exists() and path.read_text(encoding="utf-8").strip():
        with open(path, "r", encoding="utf-8") as f:
            scores = json.load(f)
            scores = sorted(scores, key=lambda x: x["score"], reverse=True)
            scores = scores[:10]
            return scores
    else:
        return []


def clear_scores() -> None:
    path = Path("highscore.json")
    with open(path, "w", encoding="utf-8") as f:
        json.dump([], f)


def create_ranking(
    width: int,
    height: int,
    scores: list[dict],
    y_start: int = 350,
) -> pygame.Surface:
    surf = pygame.Surface((width, height), pygame.SRCALPHA)
    font_title = pygame.font.SysFont("arialblack", 36)
    font_score = pygame.font.SysFont("arialblack", 28)

    title_surf = font_title.render("RANKING (TOP 10)", True, (255, 215, 0))
    title_rect = title_surf.get_rect(center=(width / 2, y_start))
    surf.blit(title_surf, title_rect)

    if not scores:
        empty_surf = font_score.render("No scores yet", True, (180, 180, 180))
        empty_rect = empty_surf.get_rect(center=(width / 2, y_start + 45))
        surf.blit(empty_surf, empty_rect)
        return surf

    for i, entry in enumerate(scores[:10]):
        rank_text = f"{i + 1}. {entry['name']} - {entry['score']} pts"
        color = (255, 100, 100) if i == 0 else (255, 255, 255)
        text_surf = font_score.render(rank_text, True, color)
        text_rect = text_surf.get_rect(center=(width / 2, y_start + 45 + i * 35))
        surf.blit(text_surf, text_rect)

    return surf


def show_ranking(
    screen: pygame.Surface,
    scores: list[dict],
    y_start: int = 350,
) -> None:
    surf = create_ranking(
        screen.get_width(), screen.get_height(), scores, y_start
    )
    screen.blit(surf, (0, 0))


if __name__ == "__main__":
    clear_scores()
    save_score("sato", 120)
    save_score("ito", 240)
    scores = get_ranking()
    
