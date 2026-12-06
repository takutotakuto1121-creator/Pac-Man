# Timeline and Progress

[English](timeline.md) | **日本語**

[← Project Management](README_ja.md)

このページは、このリポジトリの Git の履歴(コミットの日付とプルリクエスト、
日本時間)から作っています。実際の進み具合は、履歴そのものが証拠です。

```bash
git log --all --date=short --format='%ad %an %s'
```

ykojima の作業は、`feat/my-changes` と `merged` のブランチから取っています。

## Planned Schedule

計画とタスクの状況は Jira で管理しました。
【Jira のスクリーンショットまたはエクスポートへのリンク】

## Gantt Chart (Actual Progress)

各バーは、その作業のコミットがあった日を表します。

```mermaid
gantt
    title Pac-Man - 実際の進み具合(Git の履歴から)
    dateFormat YYYY-MM-DD
    axisFormat %m/%d

    section tsugimot(バックエンド)
    準備、Makefile、設定ファイルの読み込み     :done, t1, 2026-11-25, 1d
    データ構造(GameData)、値のチェック       :done, t2, 2026-11-26, 2d
    キャラクター、移動、ゴーストの A*          :done, t3, 2026-11-28, 2d
    レベルの処理、パックガムの配置             :done, t4, 2026-11-30, 2d
    バグ修正、ゴーストの AI、描画              :done, t5, 2026-12-02, 1d
    HUD、README、要件に合わせた修正            :done, t6, 2026-12-03, 1d
    課題の要件との最終確認                     :done, t7, 2026-12-06, 1d

    section ykojima(フロントエンド)
    迷路パッケージの試験、メインメニュー       :done, y1, 2026-11-25, 1d
    スタート・終了メニュー、迷路の描画         :done, y2, 2026-11-27, 1d
    メインループ、プレイループ、ハイスコア     :done, y3, 2026-11-30, 1d
    メニュー画面、ハイスコア、README           :done, y4, 2026-12-03, 1d
    結合、パッケージ化、Itch.io へアップロード :done, y5, 2026-12-05, 1d
    最終マージ                                 :done, y6, 2026-12-06, 1d

    section マイルストーン
    バックエンドの骨格をマージ(PR 4)          :milestone, m1, 2026-11-30, 0d
    ゲームの処理が完成(PR 7)                  :milestone, m2, 2026-12-02, 0d
    Itch.io にビルドをアップロード             :milestone, m3, 2026-12-05, 0d
    フロントエンドとバックエンドをマージ(PR 14) :milestone, m4, 2026-12-06, 0d
```

## Progress Log

| 日付 | tsugimot(バックエンド) | ykojima(フロントエンド) |
| --- | --- | --- |
| 11/25 | リポジトリの準備、画像、Makefile、迷路パッケージの試験、設定ファイルの読み込みの最初の版 | 迷路パッケージの試験、`pyproject.toml`、メインメニューの試作 |
| 11/26 | `GameData` の構造の設計、列挙型 | – |
| 11/27 | 値のチェック、`GameData` のメソッド、Parser の完成 | スタート・終了メニュー、メニューのデザイン、迷路の描画 |
| 11/28 | ゲームループの設計、`Character.update()`、壁の判定、ゴーストの A* | – |
| 11/29 | ゴースト、パックマン、パックガム。ゴーストの目標が迷路の外に出る問題を修正 | – |
| 11/30 | `GameData` と `Level` の骨格。PR #4 をマージ | メインループの流れ、プレイループ、ハイスコア |
| 12/01 | `Level`(当たり判定、スコア)、パックガムの配置、バグの洗い出し | – |
| 12/02 | バグ修正(Clyde、速さ、食べられたゴースト)、描画、`flake8` / `mypy`。PR #7 をマージ | – |
| 12/03 | HUD、README、課題の要件に合わせた修正。PR #9、#11、#12、#13 をマージ | メニュー画面、ハイスコア、README(`merged` ブランチ) |
| 12/05 | – | バックエンドとの結合、パッケージ化のスクリプト、Itch.io へのアップロード |
| 12/06 | 課題の要件との確認:README、設定ファイルのエラー処理、チートのレベルスキップ、lint | ビルドファイルを `.gitignore` に追加。PR #14 をマージ |

「–」はその日のコミットがないことを表します。

## Pull Requests

| PR | マージ日 | ブランチ | 内容 |
| --- | --- | --- | --- |
| #1 | 11/25 | `tsugimot-1` | 最初の準備(画像、ディレクトリ、Makefile) |
| #2 | 11/25 | `feat/my-changes` | 迷路パッケージの試験、`pyproject.toml` |
| #4 | 11/30 | `tsugimot-1` | バックエンドの骨格 |
| #7 | 12/02 | `tsugimot-2` | ゲームの処理と描画 |
| #9 | 12/03 | `tsugimot-3` | HUD |
| #11 | 12/03 | `tsugimot-4` | README |
| #12 | 12/03 | `tsugimot-5` | 課題の要件に合わせた修正 |
| #13 | 12/03 | `tsugimot-6` | チートモード中の壁の色 |
| #14 | 12/06 | `merged` | フロントエンド(メニュー、ハイスコア、パッケージ化)とバックエンドの統合 |
