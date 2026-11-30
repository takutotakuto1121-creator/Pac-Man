import pygame as pg
from mazegenerator import MazeGenerator


def draw_walls(screen: pg.Surface, maze: list[list[int]], tile: int) -> None:
    WALL_COL = (180, 235, 255)
    THICK = 7

    rows = len(maze)
    cols = len(maze[0])
    offset_x = (screen.get_width() - cols * tile) // 2
    offset_y = (screen.get_height() - rows * tile) // 2

    for y, row in enumerate(maze):
        for x, cell in enumerate(row):
            px = offset_x + x * tile
            py = offset_y + y * tile
            if cell == 15:
                pg.draw.rect(screen, WALL_COL, (px, py, tile, tile))
            if cell & 1:
                pg.draw.line(screen, WALL_COL, (px, py), (px + tile, py), THICK)
            if cell & 2:
                pg.draw.line(screen, WALL_COL, (px + tile, py), (px + tile, py + tile), THICK)
            if cell & 4:
                pg.draw.line(screen, WALL_COL, (px, py + tile), (px + tile, py + tile), THICK)
            if cell & 8:
                pg.draw.line(screen, WALL_COL, (px, py), (px, py + tile), THICK)
