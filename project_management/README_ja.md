# Project Management

[English](README.md) | **日本語**

[← メインの README に戻る](../README_ja.md#project-management)

このディレクトリには、Pac-Man(tsugimot、ykojima)のプロジェクト管理の資料を
まとめています。

## How We Managed the Project

| 内容 | ツール |
| --- | --- |
| タスク管理と計画 | Jira |
| 連絡と相談 | Discord |
| ソースコード、レビュー、バグの管理 | GitHub(機能ごとのブランチ、プルリクエスト、Issue) |

- 1人がゲームの1つの部分を担当しました。**tsugimot** がバックエンド、
  **ykojima** がフロントエンド・エントリーポイント・ハイスコア・パッケージ化です
  ([Team Organization](team_organization_ja.md) を参照)。
- 機能ごとにブランチを作り、プルリクエストで `main` にマージしました。
- このリポジトリの Git の履歴が、実際の進み具合の記録です。

## Documents

| 資料 | 内容 |
| --- | --- |
| [Timeline and Progress](timeline_ja.md) | Git の履歴から作ったガントチャートと日ごとの進み具合 |
| [Team Organization](team_organization_ja.md) | 担当、ツール、進め方、問題への対応 |
| [Technical Decisions](decisions_ja.md) | 主な設計の選択とその理由 |
| [Risk Analysis](risk_analysis_ja.md) | リスク、対策、実際に起きたこと |
| [Acceptance Tests](acceptance_tests_ja.md) | 課題の要件に沿ったテスト、見つけたバグと修正 |
