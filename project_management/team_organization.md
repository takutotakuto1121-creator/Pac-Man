# Team Organization

**English** | [日本語](team_organization_ja.md)

[← Project Management](README.md)

## Who Did What

| Member | Role | Files |
| --- | --- | --- |
| **tsugimot** | **Backend**: loading and validating the config file, data structures (`GameData`), integrating the maze generator package, character movement, ghost AI, pacgum placement, level logic (collisions, score, lives, time limit, cheat mode), game rendering and HUD | `src/character/*`, `src/data/*`, `src/game/level.py` |
| **ykojima** | **Frontend, entry point, highscores and packaging**: main loop and scene switching in `pac-man.py`, the start / instructions / pause / end menu screens, highscore validation, saving and ranking display, packaging and distribution of the executable | `pac-man.py`, `src/menu/*`, `src/data/highscore.py` |

## Tools

| Tool | Used for |
| --- | --- |
| **Jira** | Task management and planning |
| **Discord** | Communication and decisions between the two members |
| **GitHub** | Source code, feature branches, pull requests, Issues |

## Workflow

1. Tasks were managed in Jira.
2. Each member worked on a feature branch (`tsugimot-1` to `tsugimot-6`,
   `feat/my-changes`, `merged`).
3. Finished work was merged into `main` through a pull request
   (see the [list of pull requests](timeline.md#pull-requests)).

## How the Work Was Split

The two parts were developed in parallel and connected through one shared
object, `GameData`, and the current screen, `data.scene`.

- The backend (`Level`) only reads and updates `GameData`. It reports the end
  of a level or a game by changing `data.scene`.
- The frontend (main loop and menus) switches screens according to
  `data.scene`. Every menu function takes `GameData` and the target `screen`,
  and returns the next `GameScene`.

## How Issues Were Handled

- Bugs and remaining tasks were recorded as GitHub Issues, for example
  #5 (maze drawing problem, closed), #6 (images loaded every frame) and
  #15 (cheat mode).
- On 12/01, the bugs found after writing `Level` were listed, and most of them
  were fixed on 12/02 (commits "諸々のバグ修正とissueの洗い出し" and
  "issue色々解決").
- On 12/06, the whole project was checked against the subject. The problems
  found (a crash when `levels` was missing, the cheat level skip, `make debug`
  and `make lint`) were fixed the same day. See [Risk Analysis](risk_analysis.md).
