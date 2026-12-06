# Acceptance Tests

**English** | [日本語](acceptance_tests_ja.md)

[← Project Management](README.md)

Each feature is tested against the subject.

- **Auto**: checked on 12/06 with a script that runs the game logic without a
  window (`SDL_VIDEODRIVER=dummy`) and with `config.json`. The script is not
  part of the repository.
- **Manual**: checked by playing the game.

## Test Plan and Results

### Configuration and Error Handling (V.1–V.4)

| # | Test | Method | Result |
| --- | --- | --- | --- |
| C1 | `make lint` passes (`flake8` + `mypy`) | Auto | Pass |
| C2 | An unknown key is ignored | Auto | Pass |
| C3 | A wrong type or out-of-range value prints `[Error] ...` and uses the default | Auto | Pass |
| C4 | `levels` missing, not an array, or empty: message, then one default level | Auto | Pass |
| C5 | An invalid `levels` entry is skipped; if none is left, a default level is used | Auto | Pass |
| C6 | Missing file or wrong number of arguments: `Error: ...`, exit code 1, no traceback | Auto | Pass |
| C7 | The first level (`"level": 0`) has the same maze on every run; the other levels change | Auto | Pass |

### Level, Player, Ghosts and Scoring (VI.1–VI.6)

| # | Test | Method | Result |
| --- | --- | --- | --- |
| G1 | Pac-Man starts in the middle of the maze | Auto | Pass |
| G2 | 4 ghosts, one in each corner | Auto | Pass |
| G3 | Super-pacgums in the 4 corners; the number of pacgums matches `pacgum` | Auto | Pass |
| G4 | The player starts with 3 lives | Auto | Pass |
| G5 | Eating a pacgum / super-pacgum / frightened ghost adds 10 / 50 / 200 points | Auto | Pass |
| G6 | A super-pacgum makes the ghosts frightened; an eaten ghost becomes `EATEN` | Auto | Pass |
| G7 | Touched by a ghost: −1 life, respawn in the middle, score kept | Auto | Pass |
| G8 | Time limit reached: −1 life, timer reset | Auto | Pass |
| G9 | No lives left: game over | Auto | Pass |
| G10 | All pacgums eaten: level cleared | Auto | Pass |
| G11 | Cheat mode: one press of `N` skips exactly one level; all levels can be reached up to the victory screen | Auto | Pass |
| G12 | Pac-Man moves with arrow keys and WASD and never passes through walls | Manual | 【 】 |
| G13 | Ghosts chase Pac-Man, flee when frightened, and an eaten ghost goes back to its corner | Manual | 【 】 |
| G14 | Cheat mode: `C` toggles it, and ghosts do not take lives | Manual | 【 】 |

### Highscore (V.5)

| # | Test | Method | Result |
| --- | --- | --- | --- |
| H1 | Missing file or broken JSON: empty ranking, no crash | Auto | Pass |
| H2 | Invalid entries in the file are skipped | Auto | Pass |
| H3 | Only the top 10 are kept, sorted by score | Auto | Pass |
| H4 | Negative scores are rejected; names are up to 10 letters, digits or spaces | Auto | Pass |
| H5 | The name can be entered on the end screen, and the score is shown in the main menu | Manual | 【 】 |

### User Interface and Packaging (VI.7, VI.8, VII)

| # | Test | Method | Result |
| --- | --- | --- | --- |
| U1 | Main menu: start, instructions, highscores, exit | Manual | 【 】 |
| U2 | HUD shows score, lives, level and remaining time | Manual | 【 】 |
| U3 | Pause, resume, and return to the main menu | Manual | 【 】 |
| U4 | Game loop: main menu → game → win or lose → name entry → main menu | Manual | 【 】 |
| U5 | The build downloaded from Itch.io starts and can be played | Manual | 【 】 |

## Bugs Found and Fixed

| Date | Bug | Fix |
| --- | --- | --- |
| 11/29 | Ghost targets outside the maze caused an index error | Targets are moved back inside the maze |
| 12/01–12/02 | Bugs found after writing `Level` (Clyde's chase, speeds, eaten ghosts) | Fixed on 12/02 |
| 12/02 | Walls hid the corridors in large mazes (Issue #5) | Wall thickness depends on the cell size |
| 12/06 | A missing or invalid `levels` crashed the game | Default level and messages (`adf5ef4`) |
| 12/06 | A regenerated maze stored the generator object instead of the maze | Store `.maze` (`adf5ef4`) |
| 12/06 | Holding `N` in cheat mode skipped every level (Issue #15) | React only when the key is first pressed (`a3b9b56`) |
| 12/06 | `make debug` failed (`-pdb` instead of `-m pdb`) | Fixed (`5aa5bb7`) |
| 12/06 | `make lint` failed because of two unused `type: ignore` comments | Removed them (`82e884b`) |
