# Technical Decisions

**English** | [日本語](decisions_ja.md)

[← Project Management](README.md)

The main design choices, the options we considered, and why we chose them.
The design notes written during development are in the Git history
(`docs/TASK.md`, `docs/data_structure.md`, removed in commit `efa66a6`).

## 1. Where to Keep the Game State

- **Options**:
  - (A) Put everything in `GameData`, and let functions rewrite it.
  - (B) Let each character keep its own position, and call a method with a
    fixed name (`update()`) from the game loop, like the game loop of Unity.
- **Choice**: (B). Each `Character` keeps its position. The list of characters
  is kept in `LevelState`. Each frame, `Level` calls `update()` on every
  character, then checks collisions, then draws.

## 2. Splitting `GameData` by When It Is Reset

`GameData` is split into three parts:

- `GameConfig` never changes (frozen).
- `SessionState` is reset on a new game.
- `LevelState` is reset on a new level.

Starting a new game or a new level only rebuilds the matching part.

## 3. Frame-rate Independent Movement

Movement is multiplied by `dt`, the time since the previous frame
(`dt = clock.tick(fps) / 1000`). Speeds are in cells per second, so the game
speed does not depend on the frame rate.

## 4. Ghost Pathfinding with A*

Every ghost uses A* on the maze. Only the target cell differs between
ghosts. Targets that fall outside the maze (Pinky, Inky) are moved back
inside the maze; before this fix, they caused an index error.

## 5. Pacgums in Clusters

Placing all pacgums at random looked plain, so we chose to place them in
several clusters. This creates areas worth going for.

## 6. Config Validation with Defaults

The config file is loaded into `pydantic` models. A wrong value is replaced
by its default with a message, instead of stopping the game. This follows the
subject: "clamp to safe defaults, log a clear message, and continue".

## 7. Highscores in a JSON File

The standard library is enough, and the file can be opened and checked by
hand. Errors when reading the file never stop the game. See the
[Highscore section of the README](../README.md#highscore).

## 8. Packaging with PyInstaller and Itch.io

PyInstaller makes an executable that runs without Python. The build is
distributed on Itch.io as a free, restricted build.
