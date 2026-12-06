# Project Management

**English** | [日本語](README_ja.md)

[← Back to the main README](../README.md#project-management)

This directory contains the project management documents for Pac-Man
(tsugimot, ykojima).

## How We Managed the Project

| What | Tool |
| --- | --- |
| Task management and planning | Jira |
| Communication and decisions | Discord |
| Source code, reviews, bug tracking | GitHub (feature branches, pull requests, Issues) |

- Each member owned one part of the game: **tsugimot** the backend,
  **ykojima** the frontend, entry point, highscores and packaging
  (see [Team Organization](team_organization.md)).
- Each feature was developed on its own branch and merged into `main` through a
  pull request.
- The Git history of this repository is the record of the actual progress.

## Documents

| Document | Contents |
| --- | --- |
| [Timeline and Progress](timeline.md) | Gantt chart and day-by-day progress, built from the Git history |
| [Team Organization](team_organization.md) | Who did what, tools, workflow, how issues were handled |
| [Technical Decisions](decisions.md) | Main design choices and the reasons for them |
| [Risk Analysis](risk_analysis.md) | Risks, mitigations, and what actually happened |
| [Acceptance Tests](acceptance_tests.md) | Features tested against the subject, bugs found and fixed |
