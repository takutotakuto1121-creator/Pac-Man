# Team Organization

[English](team_organization.md) | **日本語**

[← Project Management](README_ja.md)

## Who Did What

| メンバー | 担当 | 担当ファイル |
| --- | --- | --- |
| **tsugimot** | **バックエンドを担当**。設定ファイルの読み込みとチェック、データ構造(`GameData`)、迷路生成パッケージの組み込み、キャラクターの移動、ゴーストの AI、パックガムの配置、レベルの処理(衝突判定、スコア、残機、制限時間、チートモード)、ゲーム画面の描画と HUD | `src/character/*`, `src/data/*`, `src/game/level.py` |
| **ykojima** | **フロントエンド・エントリーポイント・ハイスコア・パッケージ化を担当**。`pac-man.py` のメインループと画面遷移、スタート / 遊び方 / 一時停止 / 終了の各メニュー画面、ハイスコアの検証・保存・ランキング描画、実行ファイルのパッケージ化と配信 | `pac-man.py`, `src/menu/*`, `src/data/highscore.py` |

## Tools

| ツール | 使い方 |
| --- | --- |
| **Jira** | タスク管理と計画 |
| **Discord** | 2人の間の連絡と相談 |
| **GitHub** | ソースコード、機能ごとのブランチ、プルリクエスト、Issue |

## Workflow

1. タスクは Jira で管理しました。
2. 各メンバーは機能ごとのブランチで作業しました(`tsugimot-1`〜`tsugimot-6`、
   `feat/my-changes`、`merged`)。
3. できた作業は、プルリクエストで `main` にマージしました
   ([プルリクエストの一覧](timeline_ja.md#pull-requests) を参照)。

## How the Work Was Split

2つの部分は並行して作り、共有のオブジェクト `GameData` と、今の画面を表す
`data.scene` でつなぎました。

- バックエンド(`Level`)は `GameData` を読んで書き換えるだけです。
  レベルやゲームの終わりは、`data.scene` を変えて知らせます。
- フロントエンド(メインループとメニュー)は、`data.scene` に応じて画面を
  切り替えます。どのメニュー関数も `GameData` と描画先の `screen` を受け取り、
  次の `GameScene` を返します。

## How Issues Were Handled

- バグや残りの作業は GitHub の Issue に記録しました。たとえば
  #5(迷路の描画の問題、解決済み)、#6(画像を毎フレーム読み込んでいる)、
  #15(チートモード)です。
- 12/01 に、`Level` を書いたあとに見つかったバグを洗い出し、12/02 にほとんどを
  修正しました(コミット「諸々のバグ修正とissueの洗い出し」「issue色々解決」)。
- 12/06 に、プロジェクト全体を課題の要件と照らし合わせました。見つかった問題
  (`levels` がないときに落ちる、チートのレベルスキップ、`make debug`、
  `make lint`)は、同じ日に修正しました。[Risk Analysis](risk_analysis_ja.md) を
  参照してください。
