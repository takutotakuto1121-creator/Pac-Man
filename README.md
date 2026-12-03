*This project has been created as part of the 42 curriculum by tsugimot, ykojima.*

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
