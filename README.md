*This project has been created as part of the 42 curriculum by tsugimot, ykojima.*

**Language:** [English](#english) | [日本語](#japanese)

<a id="english"></a>

# Pac-Man

A playable Pac-Man in Python built with `pygame`. Mazes come from an external
*A-Maze-ing* package. Four ghosts hunt the player, and each one picks its target
in its own way.

<!--
  How to read this file
  - Sections marked "TODO (ykojima)" belong to ykojima's part of the project
    and will be written by them.
  - Everything else describes code that already exists (tsugimot's part).
-->

## Table of Contents

- [Description](#description)
- [Instructions](#instructions)
- [Controls](#controls)
- [Configuration](#configuration)
- [Highscore](#highscore)
- [Maze Generation](#maze-generation)
- [Implementation](#implementation)
- [General Software Architecture](#general-software-architecture)
- [Packaging](#packaging)
- [Project Management](#project-management)
- [Resources](#resources)

---

## Description

The goal of this project is to rebuild the arcade classic *Pac-Man* as a
complete game with clean, object-oriented Python. It has to meet a set of
requirements: type hints checked by `mypy`, `flake8` compliance, robust error
handling, and a game you can install from a public gaming platform.

Gameplay overview:

- Pac-Man starts in the middle of a maze. He moves through the corridors and eats
  every **pacgum** to clear the level.
- **Super-pacgums** sit in the four corners. Eating one makes the ghosts
  *frightened* for a few seconds, and Pac-Man can then eat them for bonus points.
- **Four ghosts** start in the four corners. Each one uses its own targeting rule
  to chase Pac-Man, and they switch between *chase* and *scatter* phases on a
  timer.
- Each level has a **time limit**. The player keeps their score and remaining
  lives from one level to the next. The game ends when every level is cleared or
  all lives are lost.
- A **cheat mode** makes peer review easier (invincibility, level skip).

Current state of the features:

| Area | Status |
| --- | --- |
| Config file loading (JSON with `#` comments) and validation | Implemented |
| Maze generation via the assigned A-Maze-ing package | Implemented |
| Pac-Man movement (arrow keys / WASD, buffered turns) | Implemented |
| Ghost AI (4 personalities, chase / scatter / frightened / eaten) | Implemented |
| Pacgum and super-pacgum placement, scoring, lives, level timer | Implemented |
| In-game rendering (maze, sprites, animations) and HUD | Implemented |
| Cheat mode (invincibility, level skip) | Implemented |
| Main menu, instructions, pause, game-over and victory screens | TODO (ykojima) |
| Persistent highscore system and name input | TODO (ykojima) |
| Entry point `pac-man.py` (main loop and scene switching) | TODO (ykojima) |
| Packaging and deployment to a public platform | TODO (ykojima) |

---

## Instructions

### Requirements

- Python **3.10** or later
- `make`
- A display. `pygame` opens a window, so the game cannot run in a headless
  terminal.

All Python dependencies, including the assigned maze generator
(`mazegenerator-2.1.0-py3-none-any.whl`), are listed in `requirements.txt`.
`make install` sets them up in a local virtual environment.

### Installation and execution

```bash
make install    # create .venv/ and install requirements.txt (includes the maze generator wheel)
make run        # python3 pac-man.py config.json
```

You can also run the program by hand. It takes **exactly one argument**, the
configuration file:

```bash
.venv/bin/python3 pac-man.py config.json
```

### Makefile rules

| Rule | Description |
| --- | --- |
| `install` | Create the virtual environment `.venv/` and install every dependency |
| `run` | Launch the game with `config.json` |
| `debug` | Launch the game under Python's built-in debugger (`pdb`) |
| `clean` | Remove `__pycache__/` and `.mypy_cache/` directories |
| `fclean` | `clean`, and also remove the virtual environment |
| `lint` | `flake8` and `mypy` with the flags required by the subject |
| `lint-strict` | `flake8` and `mypy --strict` |

---

## Controls

### In game

| Key | Action |
| --- | --- |
| `↑` `↓` `←` `→` or `W` `A` `S` `D` | Move Pac-Man. The input is buffered: the turn happens at the next junction where it is possible. |
| `P` or `E` | Pause the game |
| `C` | Toggle cheat mode on/off |
| `N` or `Q` *(cheat mode only)* | Skip the current level (counts as cleared) |

### Cheat mode

Cheat mode is meant for evaluators, so they can reach every feature quickly.

- **Invincibility**: collisions with ghosts are ignored, so no life is lost.
- **Level skip**: `N` / `Q` clears the current level at once. On the last level
  this leads to the victory screen.

### Menus

> **TODO (ykojima):** controls for the main menu, pause menu and name input.

---

## Configuration

The program reads a JSON file given on the command line. Besides standard JSON,
**any line whose first non-blank character is `#` is a comment** and is ignored.
Comments must take a whole line; a `#` after a value on the same line is not
supported.

### Example

```jsonc
# Pac-Man configuration file
# Lines that start with "#" are ignored.

{
    "highscore_filename": "highscore.json",
    "lives": 3,
    "pacgum": 100,
    "points_per_pacgum": 10,
    "points_per_super_pacgum": 50,
    "points_per_ghost": 200,
    "seed": 42,
    "level_max_time": 90,
    "levels": [
        { "level": 1, "width": 20, "height": 15 },
        { "level": 2, "width": 22, "height": 16 }
    ]
}
```

### Global keys

| Key | Type | Constraint | Default | Meaning |
| --- | --- | --- | --- | --- |
| `highscore_filename` | string | non-empty | `"highscore.json"` | File where highscores are stored |
| `lives` | int | `>= 1` | required | Lives at the start of a game |
| `pacgum` | int | `>= 0` | required | Number of normal pacgums per level. Super-pacgums are not counted. The number is capped by the free cells of the maze. |
| `points_per_pacgum` | int | `>= 0` | required | Points for a pacgum |
| `points_per_super_pacgum` | int | `>= 0` | required | Points for a super-pacgum |
| `points_per_ghost` | int | `>= 0` | required | Points for eating a frightened ghost |
| `seed` | int | `>= 1` | required | Seed passed to the maze generator (see [Maze Generation](#maze-generation)) |
| `level_max_time` | int | `>= 1` | required | Time limit of one level, in seconds |
| `levels` | array | at least one entry | required | Levels, played in **array order** |

### Keys of each `levels` entry

Each entry must contain exactly these three keys, **in this order**:

| Key | Type | Constraint | Meaning |
| --- | --- | --- | --- |
| `level` | int | `>= 0` | Level number shown in the HUD. `0` has a special meaning for maze generation. |
| `width` | int | `>= 3` | Maze width, in cells |
| `height` | int | `>= 3` | Maze height, in cells |

The "42" pattern that the generator draws in the middle of the maze needs a
maze of at least **14 × 10** cells. Smaller mazes are generated without it.

### Validation

Each part of the file is loaded into a frozen `pydantic` model (`JsonConfig`,
`LevelConfig`), which checks types and ranges when the file is loaded.

- **Unknown keys are ignored**, so you can add extra keys without breaking
  anything.
- A missing required key, a wrong type or an out-of-range value is detected
  before the game starts.

> **TODO:** document how invalid values are reported to the user and which safe
> default each key falls back to.

### Fixed settings

These values are constants in the code, not config keys:

| Setting | Value | Defined in |
| --- | --- | --- |
| Window size | 800 × 600 px | `WindowConfig` (`src/data/datas.py`) |
| Frame-rate cap | 120 FPS | `WindowConfig` |
| Pac-Man speed (normal / while ghosts are frightened) | 5.2 / 6.4 cells/s | `Speed` (`src/data/enums.py`) |
| Ghost speed (normal / eaten) | 3.6 / 12.8 cells/s | `Speed` |
| Chase / scatter / frightened phase length | 20 s / 8 s / 6 s | `Time` (`src/data/enums.py`) |

---

## Highscore

> **TODO (ykojima):** explain how the highscore system works and why it was
> designed this way. The subject asks for at least:
>
> - where and in which format the scores are stored (`highscore_filename`);
> - how a missing or corrupted file is handled;
> - name rules (max. 10 characters, alphanumeric and spaces only) and score
>   rules (non-negative integers);
> - keeping only the top 10;
> - when scores are loaded (game start) and saved (game end);
> - where they are shown (main menu).

---

## Maze Generation

Mazes are built with the **A-Maze-ing package assigned to us**
(`mazegenerator`, version 2.1.0). It is shipped as a wheel at the repository
root and installed unchanged by `make install`. We did not write any maze
generation code. Our loader adapts to the package's interface.

### How the package is called

`Parser._add_to_levelconfigs()` (`src/data/parse.py`) creates one generator for
each entry of `levels`:

```python
from mazegenerator import MazeGenerator

mazegen = MazeGenerator(
    size=(width, height),
    seed=0 if level == 0 else config.seed,
)
maze = mazegen.maze          # list[list[int]], indexed maze[y][x]
```

- `perfect` keeps the package default, `False`. A non-perfect maze has loops
  and no dead ends, which is what Pac-Man corridors need.
- **Seed**: the package treats `seed = 0` as "no seed", so it builds a new
  random maze. An entry with `"level": 0` therefore gets a different maze on
  every run. Every other entry uses the `seed` value from the config file.
- The maze is generated **once, at start-up**, for every level, and stored in
  that level's `LevelConfig`.

### Maze format

Each cell is an integer whose low 4 bits are its walls:

| Bit | Value | Wall on the… |
| --- | --- | --- |
| 0 | `1` | top (north) |
| 1 | `2` | right (east) |
| 2 | `4` | bottom (south) |
| 3 | `8` | left (west) |

A cell equal to `15` is closed on all four sides. These cells form the "42"
pattern and are drawn as solid blocks. The movement code, the ghost path-finding
and the pacgum placement all read the maze through this bit mask
(`maze[y][x] & bit == 0` means "open").

---

## Implementation

### Game loop and frame-rate independence

`Level.update()` runs once per frame. It measures the time since the previous
frame (`dt`, in seconds, capped at 0.1 s so the game does not jump after a
freeze) and passes it to every character. All speeds are in **cells per
second**, so the game plays at the same speed whatever the frame rate.

Each frame, in this order:

1. Read the keyboard (pause, cheat toggle, level skip).
2. `update()` every character (Pac-Man, then the four ghosts).
3. Eat the pacgums Pac-Man is touching. When none are left, the level is cleared.
4. Check collisions with ghosts (skipped in cheat mode).
5. Advance the ghost phase timer and the level timer.

### Movement on a grid with continuous coordinates

Positions are floats in **cell units**, with cell centres on integer
coordinates. `Character._move()`:

1. Lets a character reverse at once (180° turn) at any point.
2. Otherwise keeps going in `current_dir` up to the next cell centre. At that
   point it turns to the buffered `next_dir` if the wall allows it, goes
   straight if it does not, or stops if both are blocked.
3. When a frame's movement passes a cell centre, the leftover distance is
   applied in the new direction, so turning never costs speed.

Wall checks only happen at cell centres, so characters cannot go through walls
or cut corners.

### Ghost AI

All ghosts find their way with **A\*** over the maze graph (unit-cost edges,
Manhattan-distance heuristic, `heapq` priority queue). They plan from the
**next cell centre** in their current direction, so their decision is ready
when they reach it. What changes from ghost to ghost is the **target cell**:

| Ghost | Corner (spawn & scatter target) | Chase target |
| --- | --- | --- |
| **Blinky** | top-left | Pac-Man's cell |
| **Pinky** | top-right | 4 cells ahead of Pac-Man (clamped to the maze) |
| **Inky** | bottom-right | Blinky's position reflected through the point 2 cells ahead of Pac-Man (clamped) |
| **Clyde** | bottom-left | Pac-Man if he is ≥ 8 cells away, otherwise his own corner |

Ghost modes are kept per ghost (`Ghost.mode`). The current phase of the whole
level is in `LevelState.ghost_mode`:

| Mode | Behaviour | Ends when |
| --- | --- | --- |
| `CHASE` | Go to the chase target | After 20 s → `SCATTER` |
| `SCATTER` | Go back to the ghost's own corner | After 8 s → `CHASE` |
| `FRIGHTEN` | Random direction at each junction, never turning back unless at a dead end. Pac-Man moves faster. | After 6 s → back to the phase that was interrupted |
| `EATEN` | Rush back to the ghost's corner (12.8 cells/s) | On arrival → the ghost rejoins the current chase / scatter phase |

The level starts in `CHASE`. Eating a super-pacgum frightens every ghost that is
not already `EATEN`.

### Pacgum placement

Pacgums are not spread evenly. `GameData._get_pacgums()` places them in
**clusters** so the maze has areas worth going after:

1. One **super-pacgum** in each of the four corners.
2. The maze is split into a 3 × 3 grid. A seed pacgum goes in the centre of each
   block, skipping the cells of the "42" pattern.
3. Until the configured count is reached, a random pacgum is picked and a new
   pacgum is placed in a random free **reachable neighbour** (no wall between
   them). The new pacgum can also grow further.

The count is capped by the number of free cells, so a large `pacgum` value on a
small maze is safe.

### Collisions, lives and timer

- Two objects collide when their distance is **under half a cell** on both axes.
- Touching a frightened ghost: `+points_per_ghost` and the ghost becomes
  `EATEN`. Touching a ghost that is already `EATEN` does nothing.
- Touching any other ghost, or **running out of time**, costs one life. Every
  character goes back to its spawn point, the ghosts restart in `CHASE`, and
  the level timer is reset. Eaten pacgums stay eaten.
- With no lives left, the scene becomes `GAME_OVER`. The score never goes down.

### Rendering and HUD

- The tile size is computed from the window size so the whole maze fits, with
  a margin of at least 40 px. The maze is centred.
- Walls are drawn as lines from the bit mask. The "42" cells are filled.
- Sprites are in `assets/`. Pac-Man has a 4-frame mouth animation
  (`1 → 2 → 3 → 2`, 100 ms per frame) for each direction. Frightened ghosts use
  `blue_ghost.png`, eaten ghosts use `dead_ghost.png`. Super-pacgums are drawn
  twice the size of normal ones.
- The HUD along the bottom edge shows **Score, Lives, Level and Time left**. Each
  item gets a quarter of the window width, and text is scaled down if it would
  overflow.

### Code quality

- Every function and class has type hints and a docstring (Google style).
- `make lint` (`flake8` + `mypy`) is part of our development workflow.
- Data that must not change during a game (`JsonConfig`, `WindowConfig`,
  `GameConfig`) is **frozen**.

---

## General Software Architecture

### Directory layout

```text
.
├── pac-man.py                 # entry point (TODO: ykojima)
├── config.json                # example configuration
├── Makefile
├── requirements.txt
├── mazegenerator-2.1.0-py3-none-any.whl   # assigned A-Maze-ing package
├── assets/                    # sprites (Pac-Man, ghosts, pacgums)
└── src/
    ├── data/
    │   ├── enums.py           # GameScene, Direction, GhostMode, Speed, Time
    │   ├── datas.py           # data model: GameData and its parts
    │   └── parse.py           # Parser: config file → GameData
    ├── character/
    │   ├── character.py       # Character (abstract): position & grid movement
    │   ├── pacman.py          # PacMan: keyboard-driven
    │   ├── ghosts.py          # Ghost (abstract) + Blinky, Pinky, Inky, Clyde
    │   └── pacgums.py         # PacGum, SuperPacGum
    └── game/
        └── level.py           # Level: per-frame update, collisions, drawing
```

### Data model

All game state is kept in **one `GameData` object**. It is split by
*lifetime*, so starting a new game or a new level just means replacing one
part:

```text
GameData
├── config  : GameConfig     – never changes once loaded
│   ├── setting : JsonConfig          (global keys of the config file)
│   ├── window  : WindowConfig        (window size, FPS)
│   └── levels  : list[LevelConfig]   (size + generated maze of each level)
├── scene   : GameScene      – which screen is active (MENU, GAME, PAUSE, …)
├── session : SessionState   – reset on a new game  (score, lives, level index, cheat)
└── level   : LevelState     – reset on a new level (characters, pacgums, timers, keys)
```

Positions live in the `Character` objects. Level-wide state (ghost phase,
timers, pressed keys) lives in `LevelState`. `Level` holds no game state of its
own: it only **reads and updates** `GameData`. Because of this, the UI layer can
read everything it needs from one place.

### Class diagram

```mermaid
classDiagram
    direction LR
    class Character {
        <<abstract>>
        +x: float
        +y: float
        +spawn: tuple
        +current_dir: Direction
        +next_dir: Direction
        +update(dt, level)*
        #_move(dt, level)
    }
    class PacMan
    class Ghost {
        <<abstract>>
        +mode: GhostMode
        #_a_star(start, end)
        #_get_next_dir_chase(level)*
    }
    class Blinky
    class Pinky
    class Inky
    class Clyde
    class PacGum
    class SuperPacGum

    Character <|-- PacMan
    Character <|-- Ghost
    Character <|-- PacGum
    Character <|-- SuperPacGum
    Ghost <|-- Blinky
    Ghost <|-- Pinky
    Ghost <|-- Inky
    Ghost <|-- Clyde

    class Parser {
        +gamedata: GameData
    }
    class GameData {
        +config: GameConfig
        +scene: GameScene
        +session: SessionState
        +level: LevelState
        +reset_level_as(index) LevelState
    }
    class LevelState {
        +characters: list~Character~
        +pacgums: list~PacGum~
        +ghost_mode: GhostMode
    }
    class Level {
        +update()
        +draw(screen)
        +start_next_level()
    }

    Parser ..> GameData : builds
    GameData *-- LevelState
    LevelState o-- Character
    Level --> GameData : reads / updates
```

Pacgums are `Character` subclasses too, even though they never move. This lets
them share the coordinate system and the collision check with everything else.

### Interface between the game logic and the UI layer

`Level` only works while `data.scene == GameScene.GAME`. It signals the end of
the game, or of a level, by changing `data.scene`. The main loop reacts to that:

| `Level` sets `scene` to… | When | Expected reaction of the main loop |
| --- | --- | --- |
| `PAUSE` | `P` / `E` pressed | Show the pause menu, then set `scene` back to `GAME` to resume |
| `LEVEL_CLEARE` | All pacgums eaten, or cheat skip | Call `Level.start_next_level()` |
| `GAME_CLEAR` | Last level cleared | Show the victory screen and the name input |
| `GAME_OVER` | No lives left | Show the game-over screen and the name input |

Each frame the main loop calls `level.update()`, then `level.draw(screen)`, then
`pygame.display.flip()`.

> **TODO (ykojima):** describe the main loop in `pac-man.py`, the menu / pause /
> game-over / victory screens and the highscore module, and add them to the
> layout and the diagram above.

---

## Packaging

> **TODO (ykojima):** platform used (Itch.io, Steam, …), link to the unlisted
> build, packaging tool and spec/script, and how to rebuild the package.

---

## Project Management

### Team organisation

| Member | Responsibilities |
| --- | --- |
| **tsugimot** | Config parsing and validation, data model (`GameData`), maze generator integration, character movement, ghost AI, pacgum placement, level logic (scoring, lives, timer, cheat mode), in-game rendering and HUD |
| **ykojima** | TODO (ykojima) |

Work is split by feature on Git branches and merged into `main` through pull
requests.

> **TODO (ykojima):** link to the project management directory (timeline,
> progress tracking, risk analysis, acceptance tests, …) and a short overview of
> how the project was run.

---

## Resources

### References

- [pygame documentation](https://www.pygame.org/docs/): display, drawing,
  keyboard input, clock
- [pydantic documentation](https://docs.pydantic.dev/): data validation with
  `BaseModel` and `Field`
- [Python documentation](https://docs.python.org/3/): `abc`, `enum`,
  `dataclasses`, `heapq`, `json`
- [The Pac-Man Dossier](https://pacman.holenet.info/) (Jamey Pittman): how the
  original ghosts target the player and switch modes, which our ghost AI is
  based on
- [Introduction to the A\* Algorithm](https://www.redblobgames.com/pathfinding/a-star/introduction.html)
  (Red Blob Games): the path-finding used by the ghosts
- [mypy documentation](https://mypy.readthedocs.io/) and
  [flake8 documentation](https://flake8.pycqa.org/)

### Use of AI

We used AI (Claude Code) as an assistant for repetitive work. We reviewed and
tested all of its output ourselves:

- **Documentation**: writing and tidying docstrings, and drafting this README
  from the existing code.
- **Static analysis**: fixing `flake8` and `mypy` warnings.
- **Testing**: a temporary entry point to try the game logic before the real
  main loop existed. It is not part of the project.

The design and the game logic were written by us: the data model, movement,
ghost AI, pacgum placement and level rules.

> **TODO (ykojima):** add how AI was used in your part, if at all.

---
---

<a id="japanese"></a>

# Pac-Man(日本語)

**Language:** [English](#english) | [日本語](#japanese)

`pygame` で作った、Python で遊べるパックマンです。迷路は外部の *A-Maze-ing*
パッケージで作ります。4体のゴーストがプレイヤーを追いかけ、追いかける目標の
決め方はゴーストごとに違います。

<!--
  このファイルの読み方
  - 「TODO (ykojima)」と書かれた節は ykojima の担当分で、本人が後で書く。
  - それ以外は、すでにあるコード(tsugimot の担当分)の説明。
-->

## 目次

- [概要](#概要)
- [実行方法](#実行方法)
- [操作方法](#操作方法)
- [設定ファイル](#設定ファイル)
- [ハイスコア](#ハイスコア)
- [迷路生成](#迷路生成)
- [実装](#実装)
- [ソフトウェア構成](#ソフトウェア構成)
- [パッケージ化](#パッケージ化)
- [プロジェクト管理](#プロジェクト管理)
- [参考資料](#参考資料)

---

## 概要

このプロジェクトの目的は、アーケードの名作 *Pac-Man* を、オブジェクト指向で
整理された Python のゲームとして作り直すことです。`mypy` による型チェック、
`flake8` への準拠、エラーで落ちないこと、公開のゲーム配信サイトから
インストールできることが求められています。

ゲームの流れ:

- パックマンは迷路の中央から始まります。通路を進み、**パックガム**をすべて
  食べるとレベルクリアです。
- 四隅には**スーパーパックガム**があります。食べるとゴーストが数秒間
  *frightened*(逃げる状態)になり、その間はゴーストを食べてボーナス点を
  得られます。
- **4体のゴースト**は迷路の四隅から始まります。それぞれ自分のルールで
  パックマンを追いかけ、一定時間ごとに *chase*(追跡)と *scatter*(散開)を
  切り替えます。
- 各レベルには**制限時間**があります。スコアと残機は次のレベルに引き継がれます。
  すべてのレベルをクリアするか、残機がなくなるとゲーム終了です。
- レビューをしやすくするための**チートモード**があります(無敵、レベルスキップ)。

機能ごとの実装状況:

| 機能 | 状況 |
| --- | --- |
| 設定ファイルの読み込み(`#` コメント付き JSON)と値のチェック | 実装済み |
| 割り当てられた A-Maze-ing パッケージによる迷路生成 | 実装済み |
| パックマンの移動(矢印キー / WASD、曲がる方向の先行入力) | 実装済み |
| ゴーストの AI(4種類の性格、chase / scatter / frightened / eaten) | 実装済み |
| パックガムとスーパーパックガムの配置、スコア、残機、制限時間 | 実装済み |
| ゲーム画面の描画(迷路、画像、アニメーション)と HUD | 実装済み |
| チートモード(無敵、レベルスキップ) | 実装済み |
| メインメニュー、遊び方、一時停止、ゲームオーバー、クリアの各画面 | TODO (ykojima) |
| ハイスコアの保存と名前入力 | TODO (ykojima) |
| エントリーポイント `pac-man.py`(メインループと画面の切り替え) | TODO (ykojima) |
| パッケージ化と公開サイトへの配信 | TODO (ykojima) |

---

## 実行方法

### 必要なもの

- Python **3.10** 以上
- `make`
- 画面(ディスプレイ)。`pygame` がウィンドウを開くため、画面のない
  ターミナルだけの環境では動きません。

Python の依存パッケージは、割り当てられた迷路生成パッケージ
(`mazegenerator-2.1.0-py3-none-any.whl`)も含めてすべて `requirements.txt` に
書いてあります。`make install` で、ローカルの仮想環境にまとめて入ります。

### インストールと実行

```bash
make install    # .venv/ を作り、requirements.txt(迷路生成パッケージを含む)を入れる
make run        # python3 pac-man.py config.json
```

手で実行することもできます。引数は設定ファイル**ちょうど1つ**です。

```bash
.venv/bin/python3 pac-man.py config.json
```

### Makefile のルール

| ルール | 内容 |
| --- | --- |
| `install` | 仮想環境 `.venv/` を作り、依存パッケージをすべて入れる |
| `run` | `config.json` でゲームを起動する |
| `debug` | Python の標準デバッガ(`pdb`)のもとでゲームを起動する |
| `clean` | `__pycache__/` と `.mypy_cache/` を消す |
| `fclean` | `clean` に加えて仮想環境も消す |
| `lint` | 課題で指定されたフラグで `flake8` と `mypy` を実行する |
| `lint-strict` | `flake8` と `mypy --strict` を実行する |

---

## 操作方法

### ゲーム中

| キー | 動作 |
| --- | --- |
| `↑` `↓` `←` `→` または `W` `A` `S` `D` | パックマンを動かす。入力は先行して受け付け、曲がれる分かれ道に着いたときに曲がる。 |
| `P` または `E` | 一時停止する |
| `C` | チートモードのオン / オフを切り替える |
| `N` または `Q` *(チートモード中のみ)* | 今のレベルをスキップする(クリア扱い) |

### チートモード

チートモードは、評価者がすべての機能をすぐに確かめられるようにするためのものです。

- **無敵**:ゴーストとの当たり判定を行わないので、残機が減りません。
- **レベルスキップ**:`N` / `Q` で今のレベルをすぐにクリアします。最後の
  レベルなら、クリア画面に進みます。

### メニュー

> **TODO (ykojima):** メインメニュー、一時停止メニュー、名前入力の操作方法。

---

## 設定ファイル

プログラムは、コマンドライン引数で渡された JSON ファイルを読み込みます。
通常の JSON に加えて、**空白を除いた最初の文字が `#` の行はコメント**として
読み飛ばします。コメントは1行まるごとに書く必要があり、値の後ろに同じ行で
`#` を書く書き方には対応していません。

### 例

```jsonc
# Pac-Man configuration file
# Lines that start with "#" are ignored.

{
    "highscore_filename": "highscore.json",
    "lives": 3,
    "pacgum": 100,
    "points_per_pacgum": 10,
    "points_per_super_pacgum": 50,
    "points_per_ghost": 200,
    "seed": 42,
    "level_max_time": 90,
    "levels": [
        { "level": 1, "width": 20, "height": 15 },
        { "level": 2, "width": 22, "height": 16 }
    ]
}
```

### 全体のキー

| キー | 型 | 制約 | 既定値 | 意味 |
| --- | --- | --- | --- | --- |
| `highscore_filename` | 文字列 | 空でない | `"highscore.json"` | ハイスコアを保存するファイル |
| `lives` | 整数 | `>= 1` | 必須 | ゲーム開始時の残機 |
| `pacgum` | 整数 | `>= 0` | 必須 | 1レベルに置く普通のパックガムの数。スーパーパックガムは含まない。迷路の空きセルの数が上限。 |
| `points_per_pacgum` | 整数 | `>= 0` | 必須 | パックガム1個の得点 |
| `points_per_super_pacgum` | 整数 | `>= 0` | 必須 | スーパーパックガム1個の得点 |
| `points_per_ghost` | 整数 | `>= 0` | 必須 | frightened のゴーストを食べたときの得点 |
| `seed` | 整数 | `>= 1` | 必須 | 迷路生成パッケージに渡すシード値([迷路生成](#迷路生成)を参照) |
| `level_max_time` | 整数 | `>= 1` | 必須 | 1レベルの制限時間(秒) |
| `levels` | 配列 | 1つ以上 | 必須 | レベルの一覧。**配列の順番**に遊ぶ |

### `levels` の各要素のキー

各要素には、次の3つのキーを**この順番で**ちょうど書く必要があります。

| キー | 型 | 制約 | 意味 |
| --- | --- | --- | --- |
| `level` | 整数 | `>= 0` | HUD に表示するレベル番号。`0` は迷路生成で特別な意味を持つ。 |
| `width` | 整数 | `>= 3` | 迷路の幅(セル数) |
| `height` | 整数 | `>= 3` | 迷路の高さ(セル数) |

迷路生成パッケージが迷路の中央に描く「42」の模様には、**14 × 10** セル以上の
迷路が必要です。それより小さい迷路では、模様なしで作られます。

### 値のチェック

設定ファイルの各部分は、変更できない(frozen な)`pydantic` のモデル
(`JsonConfig`、`LevelConfig`)に読み込まれ、読み込み時に型と範囲が
チェックされます。

- **知らないキーは無視します**。余分なキーを書いても問題ありません。
- 必須キーがない、型が違う、範囲外の値がある、といった誤りはゲーム開始前に
  検出されます。

> **TODO:** 不正な値をユーザーにどう知らせるか、各キーがどの安全な既定値に
> 置き換わるかを書く。

### 固定の設定

次の値は設定ファイルのキーではなく、コード内の定数です。

| 設定 | 値 | 定義している場所 |
| --- | --- | --- |
| ウィンドウの大きさ | 800 × 600 px | `WindowConfig`(`src/data/datas.py`) |
| フレームレートの上限 | 120 FPS | `WindowConfig` |
| パックマンの速さ(通常 / ゴーストが frightened の間) | 5.2 / 6.4 セル/秒 | `Speed`(`src/data/enums.py`) |
| ゴーストの速さ(通常 / eaten) | 3.6 / 12.8 セル/秒 | `Speed` |
| chase / scatter / frightened の長さ | 20 秒 / 8 秒 / 6 秒 | `Time`(`src/data/enums.py`) |

---

## ハイスコア

> **TODO (ykojima):** ハイスコアのしくみと、その設計にした理由を書く。
> 課題では少なくとも次の内容が求められています。
>
> - スコアをどこに、どの形式で保存するか(`highscore_filename`)
> - ファイルがない・壊れているときの扱い
> - 名前のルール(10文字以内、英数字と空白のみ)とスコアのルール(0以上の整数)
> - 上位10件だけを残すこと
> - 読み込むタイミング(ゲーム開始時)と保存するタイミング(ゲーム終了時)
> - 表示する場所(メインメニュー)

---

## 迷路生成

迷路は、**私たちに割り当てられた A-Maze-ing パッケージ**
(`mazegenerator` バージョン 2.1.0)で作ります。リポジトリ直下に wheel として
置いてあり、`make install` でそのままの形でインストールされます。迷路を作る
コードは自分たちでは書いていません。読み込む側のコードを、パッケージの
インターフェースに合わせています。

### パッケージの呼び出し方

`Parser._add_to_levelconfigs()`(`src/data/parse.py`)が、`levels` の要素ごとに
迷路生成器を1つ作ります。

```python
from mazegenerator import MazeGenerator

mazegen = MazeGenerator(
    size=(width, height),
    seed=0 if level == 0 else config.seed,
)
maze = mazegen.maze          # list[list[int]]、maze[y][x] で参照する
```

- `perfect` はパッケージの既定値 `False` のままです。perfect でない迷路は
  ループがあり行き止まりがないので、パックマンの通路に合っています。
- **シード値**:パッケージは `seed = 0` を「シードなし」として扱い、毎回
  ランダムな迷路を作ります。そのため `"level": 0` の要素は、実行するたびに
  違う迷路になります。それ以外の要素は、設定ファイルの `seed` を使います。
- 迷路は**起動時に1回だけ**全レベル分作られ、各レベルの `LevelConfig` に
  保存されます。

### 迷路の形式

各セルは整数で、下位4ビットがそのセルの壁を表します。

| ビット | 値 | 壁の位置 |
| --- | --- | --- |
| 0 | `1` | 上(北) |
| 1 | `2` | 右(東) |
| 2 | `4` | 下(南) |
| 3 | `8` | 左(西) |

値が `15` のセルは四方が壁で閉じています。このセルが「42」の模様になり、
塗りつぶしたブロックとして描画されます。移動の処理、ゴーストの経路探索、
パックガムの配置は、すべてこのビットで迷路を読みます
(`maze[y][x] & bit == 0` なら「通れる」)。

---

## 実装

### ゲームループとフレームレートに依存しない動き

`Level.update()` は1フレームに1回呼ばれます。前のフレームからの経過時間
(`dt`、秒)を測り、すべてのキャラクターに渡します。`dt` の上限は 0.1 秒で、
処理が一時的に止まってもキャラクターが大きく飛ばないようにしています。
速さはすべて**1秒あたりのセル数**で決めているので、フレームレートが変わっても
ゲームの速さは同じです。

各フレームでは、次の順に処理します。

1. キーボードを読む(一時停止、チートの切り替え、レベルスキップ)。
2. すべてのキャラクター(パックマン、次に4体のゴースト)の `update()` を呼ぶ。
3. パックマンが触れているパックガムを食べる。残りがなくなればレベルクリア。
4. ゴーストとの当たり判定をする(チートモード中は行わない)。
5. ゴーストのモードのタイマーと、レベルの制限時間を進める。

### マス目の上を小数の座標で動く

座標は**セル単位**の小数で、セルの中心が整数の座標になります。
`Character._move()` は次のように動かします。

1. 真後ろ(180度)への方向転換は、どの位置でもすぐに行う。
2. それ以外は、`current_dir` の方向に次のセルの中心まで進む。中心に着いたら、
   先行入力された `next_dir` に壁がなければ曲がる。曲がれなければ直進し、
   どちらも壁なら止まる。
3. 1フレームの移動でセルの中心を通り過ぎるときは、余った距離を新しい方向に
   進む。そのため、曲がっても速さは落ちない。

壁の判定はセルの中心でだけ行うので、キャラクターが壁を通り抜けたり、角を
斜めに横切ったりすることはありません。

### ゴーストの AI

すべてのゴーストは、迷路をグラフとみなした **A\*** で道を探します
(1マスの移動コストは1、ヒューリスティックはマンハッタン距離、優先度付き
キューは `heapq`)。経路は、今の方向で**次に着くセルの中心**から計算するので、
そこに着いたときには進む方向が決まっています。ゴーストごとに違うのは
**目標のセル**です。

| ゴースト | 隅(スポーン地点・scatter の目標) | chase の目標 |
| --- | --- | --- |
| **Blinky** | 左上 | パックマンのいるセル |
| **Pinky** | 右上 | パックマンの4マス先(迷路の範囲内に収める) |
| **Inky** | 右下 | パックマンの2マス先を中心に、Blinky の位置を点対称に移したセル(範囲内に収める) |
| **Clyde** | 左下 | パックマンとの距離が8マス以上ならパックマン、それより近ければ自分の隅 |

モードはゴーストごとに持っています(`Ghost.mode`)。レベル全体の今の段階は
`LevelState.ghost_mode` にあります。

| モード | 動き | 終わる条件 |
| --- | --- | --- |
| `CHASE` | chase の目標に向かう | 20秒後 → `SCATTER` |
| `SCATTER` | 自分の隅に戻る | 8秒後 → `CHASE` |
| `FRIGHTEN` | 分かれ道ごとにランダムな方向に進む。行き止まり以外では引き返さない。パックマンは速くなる。 | 6秒後 → 中断していた段階に戻る |
| `EATEN` | 自分の隅に急いで戻る(12.8 セル/秒) | 着いたら → 今の chase / scatter の段階に戻る |

レベルは `CHASE` から始まります。スーパーパックガムを食べると、`EATEN` でない
すべてのゴーストが frightened になります。

### パックガムの配置

パックガムは均等には置きません。`GameData._get_pacgums()` は、迷路の中に
取りに行きたくなる場所ができるように、パックガムを**かたまり**にして置きます。

1. 四隅に**スーパーパックガム**を1つずつ置く。
2. 迷路を縦横3つずつの 3 × 3 の区画に分け、各区画の中心に元になる
   パックガムを置く。「42」の模様のセルは飛ばす。
3. 設定の個数に届くまで、置いたパックガムからランダムに1つ選び、壁を通らずに
   行ける**隣の空きセル**のうちランダムな1つに新しいパックガムを置く。新しく
   置いたパックガムも、次に広げる元になる。

個数は空きセルの数が上限なので、小さい迷路に大きな `pacgum` の値を書いても
問題ありません。

### 当たり判定、残機、制限時間

- 2つの物体の距離が、x 方向と y 方向のどちらも**半セル未満**なら当たりです。
- frightened のゴーストに当たると、`+points_per_ghost` 点で、そのゴーストは
  `EATEN` になります。すでに `EATEN` のゴーストに当たっても何も起きません。
- それ以外のゴーストに当たるか、**時間切れ**になると残機が1減ります。
  すべてのキャラクターがスポーン地点に戻り、ゴーストは `CHASE` からやり直し、
  制限時間もリセットされます。食べたパックガムは戻りません。
- 残機がなくなると、画面は `GAME_OVER` になります。スコアが減ることは
  ありません。

### 描画と HUD

- 1セルの大きさは、迷路全体が上下左右 40 px 以上の余白を残して収まるように、
  ウィンドウの大きさから計算します。迷路は中央に置きます。
- 壁はビットの情報から線で描きます。「42」のセルは塗りつぶします。
- 画像は `assets/` にあります。パックマンは向きごとに4コマで口が動きます
  (`1 → 2 → 3 → 2`、1コマ100ミリ秒)。frightened のゴーストは
  `blue_ghost.png`、eaten のゴーストは `dead_ghost.png` で描きます。
  スーパーパックガムは普通のパックガムの2倍の大きさです。
- 画面下の HUD には、**スコア、残機、レベル、残り時間**を表示します。各項目は
  ウィンドウの幅の4分の1を使い、はみ出しそうな文字は縮めます。

### コードの品質

- すべての関数とクラスに型ヒントと docstring(Google スタイル)を書いています。
- 開発中は `make lint`(`flake8` + `mypy`)でチェックしています。
- ゲーム中に変わってはいけないデータ(`JsonConfig`、`WindowConfig`、
  `GameConfig`)は **frozen** にしています。

---

## ソフトウェア構成

### ディレクトリ構成

```text
.
├── pac-man.py                 # エントリーポイント(TODO: ykojima)
├── config.json                # 設定ファイルの例
├── Makefile
├── requirements.txt
├── mazegenerator-2.1.0-py3-none-any.whl   # 割り当てられた A-Maze-ing パッケージ
├── assets/                    # 画像(パックマン、ゴースト、パックガム)
└── src/
    ├── data/
    │   ├── enums.py           # GameScene, Direction, GhostMode, Speed, Time
    │   ├── datas.py           # データ構造: GameData とその中身
    │   └── parse.py           # Parser: 設定ファイル → GameData
    ├── character/
    │   ├── character.py       # Character(抽象クラス): 座標とマス目上の移動
    │   ├── pacman.py          # PacMan: キーボードで動く
    │   ├── ghosts.py          # Ghost(抽象クラス)+ Blinky, Pinky, Inky, Clyde
    │   └── pacgums.py         # PacGum, SuperPacGum
    └── game/
        └── level.py           # Level: フレームごとの更新、当たり判定、描画
```

### データ構造

ゲームの状態はすべて**1つの `GameData`** にまとめています。中身は
**リセットされるタイミング**で分けているので、新しいゲームや新しいレベルを
始めるときは、その部分を作り直すだけで済みます。

```text
GameData
├── config  : GameConfig     – 読み込んだ後は変わらない
│   ├── setting : JsonConfig          (設定ファイルの全体のキー)
│   ├── window  : WindowConfig        (ウィンドウの大きさ、FPS)
│   └── levels  : list[LevelConfig]   (各レベルの大きさと生成した迷路)
├── scene   : GameScene      – 今どの画面か(MENU、GAME、PAUSE など)
├── session : SessionState   – 新しいゲームでリセット(スコア、残機、レベル番号、チート)
└── level   : LevelState     – 新しいレベルでリセット(キャラクター、パックガム、タイマー、キー)
```

座標は `Character` が持ち、レベル全体の状態(ゴーストの段階、タイマー、
押されているキー)は `LevelState` が持ちます。`Level` 自身はゲームの状態を
持たず、`GameData` を**読んで書き換えるだけ**です。そのため、画面側は必要な
情報をすべて1か所から読めます。

### クラス図

```mermaid
classDiagram
    direction LR
    class Character {
        <<abstract>>
        +x: float
        +y: float
        +spawn: tuple
        +current_dir: Direction
        +next_dir: Direction
        +update(dt, level)*
        #_move(dt, level)
    }
    class PacMan
    class Ghost {
        <<abstract>>
        +mode: GhostMode
        #_a_star(start, end)
        #_get_next_dir_chase(level)*
    }
    class Blinky
    class Pinky
    class Inky
    class Clyde
    class PacGum
    class SuperPacGum

    Character <|-- PacMan
    Character <|-- Ghost
    Character <|-- PacGum
    Character <|-- SuperPacGum
    Ghost <|-- Blinky
    Ghost <|-- Pinky
    Ghost <|-- Inky
    Ghost <|-- Clyde

    class Parser {
        +gamedata: GameData
    }
    class GameData {
        +config: GameConfig
        +scene: GameScene
        +session: SessionState
        +level: LevelState
        +reset_level_as(index) LevelState
    }
    class LevelState {
        +characters: list~Character~
        +pacgums: list~PacGum~
        +ghost_mode: GhostMode
    }
    class Level {
        +update()
        +draw(screen)
        +start_next_level()
    }

    Parser ..> GameData : builds
    GameData *-- LevelState
    LevelState o-- Character
    Level --> GameData : reads / updates
```

パックガムは動きませんが、`Character` のサブクラスにしています。こうすると、
座標の扱いと当たり判定をほかのキャラクターと共通にできます。

### ゲーム処理と画面側の受け渡し

`Level` は `data.scene == GameScene.GAME` の間だけ動きます。ゲームやレベルの
終わりは `data.scene` を変えて知らせ、メインループがそれに応じて処理します。

| `Level` が設定する `scene` | タイミング | メインループがすること |
| --- | --- | --- |
| `PAUSE` | `P` / `E` が押された | 一時停止メニューを出し、再開するときに `scene` を `GAME` に戻す |
| `LEVEL_CLEARE` | パックガムをすべて食べた、またはチートでスキップした | `Level.start_next_level()` を呼ぶ |
| `GAME_CLEAR` | 最後のレベルをクリアした | クリア画面と名前入力を出す |
| `GAME_OVER` | 残機がなくなった | ゲームオーバー画面と名前入力を出す |

メインループは毎フレーム `level.update()`、`level.draw(screen)`、
`pygame.display.flip()` の順に呼びます。

> **TODO (ykojima):** `pac-man.py` のメインループ、メニュー / 一時停止 /
> ゲームオーバー / クリアの各画面、ハイスコアのモジュールを説明し、上の
> ディレクトリ構成とクラス図に追加する。

---

## パッケージ化

> **TODO (ykojima):** 使った配信サイト(Itch.io、Steam など)、非公開ビルドへの
> リンク、パッケージ化のツールと spec / スクリプト、パッケージを作り直す手順。

---

## プロジェクト管理

### 役割分担

| メンバー | 担当 |
| --- | --- |
| **tsugimot** | 設定ファイルの読み込みとチェック、データ構造(`GameData`)、迷路生成パッケージの組み込み、キャラクターの移動、ゴーストの AI、パックガムの配置、レベルの処理(スコア、残機、制限時間、チートモード)、ゲーム画面の描画と HUD |
| **ykojima** | TODO (ykojima) |

作業は機能ごとに Git のブランチを分けて進め、プルリクエストで `main` に
マージしています。

> **TODO (ykojima):** プロジェクト管理用ディレクトリ(スケジュール、進捗の記録、
> リスク分析、受け入れテストなど)へのリンクと、プロジェクトの進め方の概要。

---

## 参考資料

### 文献・資料

- [pygame のドキュメント](https://www.pygame.org/docs/):画面表示、描画、
  キーボード入力、時計
- [pydantic のドキュメント](https://docs.pydantic.dev/):`BaseModel` と
  `Field` による値のチェック
- [Python のドキュメント](https://docs.python.org/ja/3/):`abc`、`enum`、
  `dataclasses`、`heapq`、`json`
- [The Pac-Man Dossier](https://pacman.holenet.info/)(Jamey Pittman):
  元のゲームのゴーストがどう目標を決め、どうモードを切り替えるか。私たちの
  ゴーストの AI はこれをもとにしています。
- [Introduction to the A\* Algorithm](https://www.redblobgames.com/pathfinding/a-star/introduction.html)
  (Red Blob Games):ゴーストの経路探索に使っているアルゴリズム
- [mypy のドキュメント](https://mypy.readthedocs.io/)と
  [flake8 のドキュメント](https://flake8.pycqa.org/)

### AI の使い方

AI(Claude Code)は、繰り返しの多い作業の補助として使いました。出力はすべて
自分たちで確認し、テストしています。

- **ドキュメント**:docstring を書く・整える作業と、既存のコードをもとにした
  この README の下書き。
- **静的解析**:`flake8` と `mypy` の警告の修正。
- **テスト**:本番のメインループができる前に、ゲームの処理を試すための一時的な
  エントリーポイント。プロジェクトには含めていません。

設計とゲームのロジック(データ構造、移動、ゴーストの AI、パックガムの配置、
レベルのルール)は自分たちで書きました。

> **TODO (ykojima):** 自分の担当分で AI を使ったなら、その使い方を追記する。
