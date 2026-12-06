# Timeline and Progress

**English** | [日本語](timeline_ja.md)

[← Project Management](README.md)

This page is built from the Git history of this repository (commit dates and
pull requests, JST). The history itself is the evidence of the actual progress:

```bash
git log --all --date=short --format='%ad %an %s'
```

ykojima's work is taken from the `feat/my-changes` and `merged` branches.

## Planned Schedule

The plan and the task status were managed in Jira.
【link to a screenshot or export of the Jira board】

## Gantt Chart (Actual Progress)

Each bar covers the days on which commits for that work were made.

```mermaid
gantt
    title Pac-Man - actual progress (from Git history)
    dateFormat YYYY-MM-DD
    axisFormat %m/%d

    section tsugimot (backend)
    Setup, Makefile, config parser               :done, t1, 2026-11-25, 1d
    Data structures (GameData), validation       :done, t2, 2026-11-26, 2d
    Characters, movement, ghost A*               :done, t3, 2026-11-28, 2d
    Level logic, pacgum placement                :done, t4, 2026-11-30, 2d
    Bug fixes, ghost AI, rendering               :done, t5, 2026-12-02, 1d
    HUD, README, requirement fixes               :done, t6, 2026-12-03, 1d
    Final review against the subject             :done, t7, 2026-12-06, 1d

    section ykojima (frontend)
    Maze package test, main menu                 :done, y1, 2026-11-25, 1d
    Start / end menus, maze drawer               :done, y2, 2026-11-27, 1d
    Main loop, play loop, highscore              :done, y3, 2026-11-30, 1d
    Menu screens, highscore, README              :done, y4, 2026-12-03, 1d
    Integration, packaging, Itch.io upload       :done, y5, 2026-12-05, 1d
    Final merge                                  :done, y6, 2026-12-06, 1d

    section Milestones
    Backend skeleton merged (PR 4)               :milestone, m1, 2026-11-30, 0d
    Game logic complete (PR 7)                   :milestone, m2, 2026-12-02, 0d
    Itch.io build uploaded                       :milestone, m3, 2026-12-05, 0d
    Frontend and backend merged (PR 14)          :milestone, m4, 2026-12-06, 0d
```

## Progress Log

| Date | tsugimot (backend) | ykojima (frontend) |
| --- | --- | --- |
| 11/25 | Repository setup, assets, Makefile, maze package test, first config parser | Maze package test, `pyproject.toml`, main menu prototype |
| 11/26 | Design of the `GameData` structure, enums | – |
| 11/27 | Validation, `GameData` methods, parser finished | Start / end menus, menu design, maze drawer |
| 11/28 | Game loop design, `Character.update()`, wall checks, ghost A* | – |
| 11/29 | Ghosts, Pac-Man, pacgums; fixed ghost targets outside the maze | – |
| 11/30 | `GameData` / `Level` skeleton; PR #4 merged | Main loop pipeline, play loop, highscore |
| 12/01 | `Level` (collisions, score), pacgum placement, bug list | – |
| 12/02 | Bug fixes (Clyde, speed, eaten ghosts), rendering, `flake8` / `mypy`; PR #7 merged | – |
| 12/03 | HUD, README, fixes to meet the subject; PRs #9, #11, #12, #13 merged | Menu screens, highscore, README (`merged` branch) |
| 12/05 | – | Integration with the backend, packaging script, Itch.io upload |
| 12/06 | Review against the subject: README, config error handling, cheat level skip, lint | `.gitignore` for build files; PR #14 merged |

"–" means no commit on that day.

## Pull Requests

| PR | Merged | Branch | Contents |
| --- | --- | --- | --- |
| #1 | 11/25 | `tsugimot-1` | Initial setup (assets, directories, Makefile) |
| #2 | 11/25 | `feat/my-changes` | Maze package test, `pyproject.toml` |
| #4 | 11/30 | `tsugimot-1` | Backend skeleton |
| #7 | 12/02 | `tsugimot-2` | Game logic and rendering |
| #9 | 12/03 | `tsugimot-3` | HUD |
| #11 | 12/03 | `tsugimot-4` | README |
| #12 | 12/03 | `tsugimot-5` | Fixes to meet the subject requirements |
| #13 | 12/03 | `tsugimot-6` | Wall color in cheat mode |
| #14 | 12/06 | `merged` | Frontend (menus, highscore, packaging) merged with the backend |
