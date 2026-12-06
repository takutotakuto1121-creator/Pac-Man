# Risk Analysis

**English** | [日本語](risk_analysis_ja.md)

[← Project Management](README.md)

| # | Risk | Impact | Mitigation | What happened / Status |
| --- | --- | --- | --- | --- |
| 1 | The assigned A-Maze-ing package has an unknown interface, and it is re-installed during the review | Mazes cannot be generated | Test the package first; keep the wheel in the repository and install it from `requirements.txt`; adapt our loader to its interface | Tested on 11/25 (PR #2). Used as-is. |
| 2 | The config file is changed during the review, and a wrong value crashes the game | The game is judged non-functional | `pydantic` validation with a default for every key; clear error messages, no traceback | On 12/06, a missing or invalid `levels` still crashed the game. Fixed the same day (`adf5ef4`). |
| 3 | Ghost targets fall outside the maze | Index error, crash | Move the target back inside the maze | Happened on 11/29. Fixed the same day. |
| 4 | The game speed depends on the frame rate | Different speed on each machine | Movement multiplied by `dt`, capped at 0.1 s | Built into the movement code from the start (11/28). |
| 5 | The backend and the frontend are developed in parallel and do not fit together | Integration takes long | One shared `GameData`; screens switched only through `data.scene`; feature branches and pull requests | Integrated on 12/05 and merged on 12/06 (PR #14). |
| 6 | File paths are different in the packaged executable | The packaged game cannot find its files | Move to the executable's folder at startup (`sys.frozen`); bundle `assets/` and `config.json` | Path and module loading errors happened during packaging and were fixed before the upload on 12/05. |
| 7 | Holding a cheat key skips more than one level | The reviewer cannot check every level | React only when the key is first pressed | Found on 12/06, fixed the same day (`a3b9b56`). |
| 8 | `make lint` fails | The code is judged non-compliant | Check the code with `make lint` | On 12/06, two unused `type: ignore` comments made `mypy` fail. Fixed (`82e884b`). |
| 9 | Images are loaded from disk every frame | Lower performance | Load images once and reuse them | Open (Issue #6). |
| 10 | A very large `width` / `height` in the config file | Slow maze generation and drawing | – | Accepted. No upper limit is set. |
