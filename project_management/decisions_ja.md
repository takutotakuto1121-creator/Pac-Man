# Technical Decisions

[English](decisions.md) | **日本語**

[← Project Management](README_ja.md)

主な設計の選択と、検討した案、それを選んだ理由です。開発中に書いた設計メモは
Git の履歴に残っています(`docs/TASK.md`、`docs/data_structure.md`。
コミット `efa66a6` で削除)。

## 1. Where to Keep the Game State

- **案**:
  - (A)すべてを `GameData` に入れ、関数がそれを書き換える。
  - (B)座標は各キャラクターに持たせ、Unity のゲームループのように、
    決まった名前のメソッド(`update()`)をゲームループから呼ぶ。
- **選んだ案**:(B)。座標は各 `Character` が持ち、キャラクターのリストは
  `LevelState` が持ちます。`Level` は毎フレーム、全キャラクターの `update()` を
  呼び、次に当たり判定をして、最後に描画します。

## 2. Splitting `GameData` by When It Is Reset

`GameData` を3つに分けました。

- `GameConfig`:変わらない(frozen)。
- `SessionState`:新しいゲームでリセットする。
- `LevelState`:新しいレベルでリセットする。

新しいゲームやレベルを始めるときは、対応する部分だけを作り直します。

## 3. Frame-rate Independent Movement

移動量に、前のフレームからの経過時間 `dt` を掛けます
(`dt = clock.tick(fps) / 1000`)。速さは1秒あたりのセル数で決めているので、
フレームレートが変わってもゲームの速さは変わりません。

## 4. Ghost Pathfinding with A*

すべてのゴーストは迷路の上で A* を使います。ゴーストごとに違うのは目標の
セルだけです。迷路の外に出てしまう目標(Pinky、Inky)は、迷路の中に戻します。
この修正の前は、インデックスのエラーが起きていました。

## 5. Pacgums in Clusters

すべてをランダムに置くと単調に見えたので、いくつかのかたまりに分けて置くことに
しました。こうすると、取りに行きたくなる場所ができます。

## 6. Config Validation with Defaults

設定ファイルは `pydantic` のモデルに読み込みます。不正な値はゲームを止めずに、
メッセージを出して既定値に置き換えます。課題の「安全な既定値に置き換え、
わかりやすいメッセージを出して続ける」に従っています。

## 7. Highscores in a JSON File

標準ライブラリだけで済み、ファイルを開いて中身を確認できます。ファイルを
読むときのエラーでゲームが止まることはありません。
[README の Highscore](../README_ja.md#highscore) を参照してください。

## 8. Packaging with PyInstaller and Itch.io

PyInstaller で、Python がなくても動く実行ファイルを作ります。ビルドは
Itch.io で、無料・限定公開のビルドとして配信しています。
