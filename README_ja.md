*This project has been created as part of the 42 curriculum by tsugimot, ykojima.*

# Pac-Man

[English](README.md) | **日本語**

`pygame` で作った、Python で遊べるパックマンです。迷路は外部の *A-Maze-ing*
パッケージで作ります。4体のゴーストがプレイヤーを追いかけ、追いかける目標の
決め方はゴーストごとに違います。

![image](assets/picture.png)


## Table of Contents

- [Description](#description)
- [Instructions](#instructions)
- [Configuration](#configuration)
- [Highscore](#highscore)
- [Maze Generation](#maze-generation)
- [Implementation](#implementation)
- [General Software Architecture](#general-software-architecture)
- [Project Management](#project-management)
- [Resources](#resources)

---

## Description

このプロジェクトの目的は、アーケードの名作 *Pac-Man* を、オブジェクト指向で
整理された Python のゲームとして作り直すことです。`mypy` による型チェック、
`flake8` への準拠、エラーで落ちないこと、公開のゲーム配信サイトから
インストールできることが求められています。

ゲームの流れ:

- パックマンは迷路の中央から始まります。通路を進み、**パックガム**をすべて
  食べるとレベルクリアです。
- 四隅には**スーパーパックガム**があります。食べるとゴーストが数秒間
  *frightened*(逃げる状態)になり、その間はゴーストを食べてボーナス点を
  得られます。
- **4体のゴースト**は迷路の四隅から始まります。それぞれ自分のルールで
  パックマンを追いかけ、一定時間ごとに *chase*(追跡)と *scatter*(散開)を
  切り替えます。
- 各レベルには**制限時間**があります。スコアと残機は次のレベルに引き継がれます。
  すべてのレベルをクリアするか、残機がなくなるとゲーム終了です。
- レビューをしやすくするための**チートモード**があります(無敵、レベルスキップ)。

---

## Instructions

### Requirements

- Python **3.10** 以上
- `make`
- 画面(ディスプレイ)。`pygame` がウィンドウを開くため、画面のない
  ターミナルだけの環境では動きません。

Python の依存パッケージは、割り当てられた迷路生成パッケージ
(`mazegenerator-2.1.0-py3-none-any.whl`)も含めてすべて `requirements.txt` に
書いてあります。`make install` で、ローカルの仮想環境にまとめて入ります。

### Installation and Execution

```bash
make install    # .venv/ を作り、requirements.txt(迷路生成パッケージを含む)を入れる
make run        # python3 pac-man.py config.json
```

手で実行することもできます。引数は設定ファイル**ちょうど1つ**です。

```bash
.venv/bin/python3 pac-man.py config.json
```

### Makefile Rules

| ルール | 内容 |
| --- | --- |
| `install` | 仮想環境 `.venv/` を作り、依存パッケージをすべて入れる |
| `run` | `config.json` でゲームを起動する |
| `debug` | Python の標準デバッガ(`pdb`)のもとでゲームを起動する |
| `clean` | `__pycache__/`、`.mypy_cache/`、`build/`、`dist/` を消す |
| `fclean` | `clean` に加えて仮想環境も消す |
| `package` | `package.sh` を実行し、配布用アーカイブ `dist/Pac-Man-linux.tar.gz` を生成する |
| `lint` | 課題で指定されたフラグで `flake8` と `mypy` を実行する |
| `lint-strict` | `flake8` と `mypy --strict` を実行する |

### Controls

#### In Game

| キー | 動作 |
| --- | --- |
| `↑` `↓` `←` `→` または `W` `A` `S` `D` | パックマンを動かす。入力は先行して受け付け、曲がれる分かれ道に着いたときに曲がる。 |
| `P` / `E` / `ESC` | 一時停止する |
| `C` | チートモードのオン / オフを切り替える |
| `N` または `Q` *(チートモード中のみ)* | 今のレベルをスキップする(クリア扱い) |

#### Cheat Mode

チートモードは、評価者がすべての機能をすぐに確かめられるようにするためのものです。

- **無敵**:ゴーストとの当たり判定を行わないので、残機が減りません。
- **レベルスキップ**:`N` / `Q` で今のレベルをすぐにクリアします。最後の
  レベルなら、クリア画面に進みます。

#### Menus

| 画面 | キー | 動作 |
| --- | --- | --- |
| メインメニュー | `SPACE` | 新しいゲームを始める |
| メインメニュー | `H` | 遊び方画面を開く |
| メインメニュー | `ESC` | アプリを終了する |
| 遊び方画面 | `SPACE` または `ESC` | メインメニューに戻る |
| 一時停止画面 | `SPACE` / `P` / `E` | ゲームを再開する |
| 一時停止画面 | `ESC` | メインメニューに戻る |
| 終了画面(名前入力) | 英数字 / `SPACE` | プレイヤー名を入力する(10文字以内) |
| 終了画面(名前入力) | `BACKSPACE` | 末尾の1文字を消す |
| 終了画面(名前入力) | `ENTER` | スコアを保存し、メインメニューに戻る(空欄時は `PLAYER`) |
| 終了画面(名前入力) | `ESC` | 保存せずにメインメニューに戻る |

### Packaging

Python 環境がないマシンでもダウンロードしてそのまま起動できるよう、**PyInstaller** を使って実行ファイル一式にパッケージ化し、**Itch.io** の無料・限定公開(Restricted)ビルドとして配信する構成にしています。

- **配信プラットフォーム**: Itch.io(無料・限定公開ビルド)
  - 配信ページ URL: https://ykojima.itch.io/pac-man-yk-ts
  - 閲覧パスワード: `42`
- **パッケージ化ツール / スクリプト**: PyInstaller + リポジトリルートの `package.sh`
- **同梱物(`dist/Pac-Man/`)**:
  - `Pac-Man`: 実行ファイル(引数なしで起動すると同じフォルダの `config.json` を自動読み込み)
  - `assets/`: ゲーム用画像一式
  - `config.json`: ゲーム設定ファイル
  - `INSTRUCTIONS.txt`: 起動方法・操作キー・設定方法の簡易説明書

#### Rebuilding the Package

```bash
make package
# または
sh package.sh
```

`dist/Pac-Man/` に実行ファイル一式が生成され、そのままアップロードできる `dist/Pac-Man-linux.tar.gz` が出力されます。

---

## Configuration

プログラムは、コマンドライン引数で渡された JSON ファイルを読み込みます。
通常の JSON に加えて、**空白を除いた最初の文字が `#` の行はコメント**として
読み飛ばします。コメントは1行まるごとに書く必要があり、値の後ろに同じ行で
`#` を書く書き方には対応していません。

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

### Top-level Keys

どのキーも省略でき、省略したときは既定値を使います。

| キー | 型 | 制約 | 既定値 | 意味 |
| --- | --- | --- | --- | --- |
| `highscore_filename` | 文字列 | 空でない | `"highscore.json"` | ハイスコアを保存するファイル |
| `lives` | 整数 | `>= 1` | `3` | ゲーム開始時の残機 |
| `pacgum` | 整数 | `>= 0` | `42` | 1レベルに置く普通のパックガムの数。スーパーパックガムは含まない。迷路の空きセルの数が上限。 |
| `points_per_pacgum` | 整数 | `>= 0` | `10` | パックガム1個の得点 |
| `points_per_super_pacgum` | 整数 | `>= 0` | `50` | スーパーパックガム1個の得点 |
| `points_per_ghost` | 整数 | `>= 0` | `200` | frightened のゴーストを食べたときの得点 |
| `seed` | 整数 | `>= 1` | `42` | 迷路生成パッケージに渡すシード値([Maze Generation](#maze-generation)を参照) |
| `level_max_time` | 整数 | `>= 1` | `90` | 1レベルの制限時間(秒) |
| `levels` | 配列 | 1つ以上 | `[{"level": 1, "width": 20, "height": 20}]` | レベルの一覧。**配列の順番**に遊ぶ |

### Keys of Each `levels` Entry

| キー | 型 | 制約 | 既定値 | 意味 |
| --- | --- | --- | --- | --- |
| `level` | 整数 | `>= 0` | `1` | HUD に表示するレベル番号。`0` は迷路生成で特別な意味を持つ。 |
| `width` | 整数 | `>= 3` | `20` | 迷路の幅(セル数) |
| `height` | 整数 | `>= 3` | `20` | 迷路の高さ(セル数) |

迷路生成パッケージが迷路の中央に描く「42」の模様には、**14 × 10** セル以上の
迷路が必要です。それより小さい迷路では、模様なしで作られます。

### Validation and Error Handling

設定ファイルの各部分は、変更できない(frozen な)`pydantic` のモデル
(`JsonConfig`、`LevelConfig`)に読み込まれ、読み込み時に型と範囲が
チェックされます。誤りの種類ごとの動作は次のとおりです。

| 誤りの種類 | 動作 |
| --- | --- |
| 知らないキー | 無視する。余分なキーを書いても問題ない。 |
| キーがない | 既定値を使う。 |
| 型が違う、範囲外の値 | `[Error] ...` というメッセージを標準出力に出し、そのキーだけ既定値を使ってゲームを続ける。 |
| `levels` がない、配列でない、空 | `[Error] ...` を標準出力に出し、既定のレベル1つでゲームを続ける。 |
| `levels` の要素がオブジェクトでない | `[Error] ...` を標準出力に出し、その要素を飛ばす。有効な要素が1つも残らなければ、既定のレベル1つを使う。 |
| 引数の数が違う、ファイルがない、JSON として読めない | `Error: ...` というメッセージを標準エラー出力に出して終了する(終了コード `1`)。 |

どの場合も Python のトレースバックは表示しません。

### Fixed Settings

次の値は設定ファイルのキーではなく、コード内の定数です。

| 設定 | 値 | 定義している場所 |
| --- | --- | --- |
| ウィンドウの大きさ | 800 × 600 px | `WindowConfig`(`src/data/datas.py`) |
| フレームレートの上限 | 120 FPS | `WindowConfig` |
| パックマンの速さ(通常 / ゴーストが frightened の間) | 5.2 / 6.4 セル/秒 | `Speed`(`src/data/enums.py`) |
| ゴーストの速さ(通常 / eaten) | 3.6 / 12.8 セル/秒 | `Speed` |
| chase / scatter / frightened の長さ | 20 秒 / 8 秒 / 6 秒 | `Time`(`src/data/enums.py`) |

---

## Highscore

### How It Works

ハイスコアの読み書きとランキング描画は `src/data/highscore.py` にまとめています。

- 保存先と形式:設定ファイルの `highscore_filename` で指定されたファイルに、
  `[{"name": "ito", "score": 240}, ...]` の JSON 配列として保存します。
- ファイルがない・壊れているときの処理:`load_scores()` は、ファイル未作成・
  空ファイル・壊れた JSON(`JSONDecodeError`)・読み込みエラー(`OSError`)の
  いずれでも例外で落とさず空リスト `[]` を返します。配列内に不正なエントリが
  混ざっていても、妥当なエントリだけを残して読み飛ばします。
- 名前とスコアのルール:
  - 名前:10文字以内の ASCII 英数字と空白のみ(`is_valid_name()` / `sanitize_name()`)。
    入力画面(`menu_end.py`)でも同じ文字種のみ受け付け、空欄で確定したときは
    `"PLAYER"` として保存します。
  - スコア:0以上の整数のみ(`is_valid_score()`、`bool` は除外)。不正なスコアは
    保存しません。
- スコアの保持:`save_score()` は既存データに今回のスコアを追加したあと、
  スコア降順に並べて上位10件(`MAX_RANKING_ENTRIES = 10`)だけを残して書き出します。
- 読み書きのタイミング:メインメニューを開くたびに `get_ranking()` で読み込み、
  ゲームクリア / ゲームオーバー画面で名前を確定したときに `save_score()` で
  保存します。
- 表示場所:メインメニュー画面(`menu_start.py`)の下部に、`create_ranking()` で
  枠付き2列レイアウト(左:1〜5位、右:6〜10位)として表示します。スコアがまだ
  ないときは `No scores yet` と表示します。

### Why We Chose This Design

- **JSON ファイルにした理由**:Python の標準ライブラリ(`json`)だけで読み書きでき、
  追加のパッケージやデータベースがいりません。テキストなので、中身を直接開いて
  確認したり、わざと壊して動作を試したりすることもできます。
- **読み込みで落ちないようにした理由**:ハイスコアはゲームの本体ではないので、
  ファイルに問題があってもゲームは遊べるべきだと考えました。そのため、
  どんなエラーでも空のランキングとして扱います。書き込みに失敗したとき
  (`OSError`)も、例外で落とさず、保存しないままゲームを続けます。
- **読み込み時と保存時の両方でチェックする理由**:ファイルは手で書き換えられる
  ので、保存したときに正しかったデータが、次に読むときも正しいとは限りません。
- **保存時に上位10件に絞る理由**:ファイルが遊ぶたびに大きくなるのを防ぎ、
  表示する内容とファイルの中身を一致させるためです。

---

## Maze Generation

迷路は、**私たちに割り当てられた A-Maze-ing パッケージ**
(`mazegenerator` バージョン 2.1.0)で作ります。リポジトリ直下に wheel として
置いてあり、`make install` でそのままの形でインストールされます。迷路を作る
コードは自分たちでは書いていません。読み込む側のコードを、パッケージの
インターフェースに合わせています。

### Calling the Package

`Parser._make_levelconfig()`(`src/data/parse.py`)が、`levels` の要素ごとに
迷路生成器を1つ作ります。

```python
from mazegenerator import MazeGenerator

mazegen = MazeGenerator(
    size=(entry.width, entry.height),
    seed=0 if entry.level != 0 else config.seed,
)
maze = mazegen.maze          # list[list[int]]、maze[y][x] で参照する
```

- `perfect` はパッケージの既定値 `False` のままです。perfect でない迷路は
  ループがあり行き止まりがないので、パックマンの通路に合っています。
- **シード値**:パッケージは `seed = 0` を「シードなし」として扱い、毎回
  ランダムな迷路を作ります。`"level": 0` の要素だけは設定ファイルの `seed` を
  使うので、毎回同じ迷路になります。それ以外の要素は `seed = 0` で作るので、
  実行するたびに違う迷路になります。
- **迷路生成のエラー処理**:`level`・`width`・`height` は、迷路を作る前に
  `LevelEntry` でチェックし、不正な値は既定値に置き換えます。そのため、
  迷路生成器には常に正しい大きさが渡ります。さらに `LevelConfig` は、受け取った迷路の行数・列数が
  `height`・`width` と合うかを確かめます。合わないときは `[Error] Invalid Maze`
  と出力し、`seed = 0` で作り直します。迷路生成器が例外を出したときは、
  ほかの設定エラーと同じく `Error: ...` を表示して終了します。
- 迷路は**起動時に1回だけ**全レベル分作られ、各レベルの `LevelConfig` に
  保存されます。

### Maze Format

各セルは整数で、下位4ビットがそのセルの壁を表します。

| ビット | 値 | 壁の位置 |
| --- | --- | --- |
| 0 | `1` | 上(北) |
| 1 | `2` | 右(東) |
| 2 | `4` | 下(南) |
| 3 | `8` | 左(西) |

値が `15` のセルは四方が壁で閉じています。このセルが「42」の模様になり、
塗りつぶしたブロックとして描画されます。移動の処理、ゴーストの経路探索、
パックガムの配置は、すべてこのビットで迷路を読みます
(`maze[y][x] & bit == 0` なら「通れる」)。

---

## Implementation

### Game Loop and Frame-rate Independent Movement

`Level.update()` は1フレームに1回呼ばれます。前のフレームからの経過時間
(`dt`、秒)を測り、すべてのキャラクターに渡します。`dt` の上限は 0.1 秒で、
処理が一時的に止まってもキャラクターが大きく飛ばないようにしています。
速さはすべて**1秒あたりのセル数**で決めているので、フレームレートが変わっても
ゲームの速さは同じです。

各フレームでは、次の順に処理します。

1. キーボードを読む(一時停止、チートの切り替え、レベルスキップ)。
2. すべてのキャラクター(パックマン、次に4体のゴースト)の `update()` を呼ぶ。
3. パックマンが触れているパックガムを食べる。残りがなくなればレベルクリア。
4. ゴーストとの当たり判定をする(チートモード中は行わない)。
5. ゴーストのモードのタイマーと、レベルの制限時間を進める。

### Grid Movement with Fractional Coordinates

座標は**セル単位**の小数で、セルの中心が整数の座標になります。
`Character._move()` は次のように動かします。

1. 真後ろ(180度)への方向転換は、どの位置でもすぐに行う。
2. それ以外は、`current_dir` の方向に次のセルの中心まで進む。中心に着いたら、
   先行入力された `next_dir` に壁がなければ曲がる。曲がれなければ直進し、
   どちらも壁なら止まる。
3. 1フレームの移動でセルの中心を通り過ぎるときは、余った距離を新しい方向に
   進む。そのため、曲がっても速さは落ちない。

壁の判定はセルの中心でだけ行うので、キャラクターが壁を通り抜けたり、角を
斜めに横切ったりすることはありません。

### Ghost AI

すべてのゴーストは、迷路をグラフとみなした **A\*** で道を探します
(1マスの移動コストは1、ヒューリスティックはマンハッタン距離、優先度付き
キューは `heapq`)。経路は、今の方向で**次に着くセルの中心**から計算するので、
そこに着いたときには進む方向が決まっています。ゴーストごとに違うのは
**目標のセル**です。

| ゴースト | 隅(スポーン地点・scatter の目標) | chase の目標 |
| --- | --- | --- |
| **Blinky** | 左上 | パックマンのいるセル |
| **Pinky** | 右上 | パックマンの4マス先(迷路の範囲内に収める) |
| **Inky** | 右下 | パックマンの2マス先を中心に、Blinky の位置を点対称に移したセル(範囲内に収める) |
| **Clyde** | 左下 | パックマンとの距離が8マス以上ならパックマン、それより近ければ自分の隅 |

モードはゴーストごとに持っています(`Ghost.mode`)。レベル全体の今の段階は
`LevelState.ghost_mode` にあります。

| モード | 動き | 終わる条件 |
| --- | --- | --- |
| `CHASE` | chase の目標に向かう | 20秒後 → `SCATTER` |
| `SCATTER` | 自分の隅に戻る | 8秒後 → `CHASE` |
| `FRIGHTEN` | 分かれ道ごとにランダムな方向に進む。行き止まり以外では引き返さない。パックマンは速くなる。 | 6秒後 → 中断していた段階に戻る |
| `EATEN` | 自分の隅に急いで戻る(12.8 セル/秒) | 着いたら → 今の chase / scatter の段階に戻る |

レベルは `CHASE` から始まります。スーパーパックガムを食べると、`EATEN` でない
すべてのゴーストが frightened になります。

### Pacgum Placement

パックガムは均等には置きません。`GameData._get_pacgums()` は、迷路の中に
取りに行きたくなる場所ができるように、パックガムを**かたまり**にして置きます。

1. 四隅に**スーパーパックガム**を1つずつ置く。
2. 迷路を縦横3つずつの 3 × 3 の区画に分け、各区画の中心に元になる
   パックガムを置く。「42」の模様のセルは飛ばす。
3. 設定の個数に届くまで、置いたパックガムからランダムに1つ選び、壁を通らずに
   行ける**隣の空きセル**のうちランダムな1つに新しいパックガムを置く。新しく
   置いたパックガムも、次に広げる元になる。

個数は空きセルの数が上限なので、小さい迷路に大きな `pacgum` の値を書いても
問題ありません。

### Collisions, Lives and Time Limit

- 2つの物体の距離が、x 方向と y 方向のどちらも**半セル未満**なら当たりです。
- frightened のゴーストに当たると、`+points_per_ghost` 点で、そのゴーストは
  `EATEN` になります。すでに `EATEN` のゴーストに当たっても何も起きません。
- それ以外のゴーストに当たるか、**時間切れ**になると残機が1減ります。
  すべてのキャラクターがスポーン地点に戻り、ゴーストは `CHASE` からやり直し、
  制限時間もリセットされます。食べたパックガムは戻りません。
- 残機がなくなると、画面は `GAME_OVER` になります。スコアが減ることは
  ありません。

### Rendering and HUD

- 1セルの大きさは、迷路全体が上下左右 40 px 以上の余白を残して収まるように、
  ウィンドウの大きさから計算します。迷路は中央に置きます。
- 壁はビットの情報から線で描きます。「42」のセルは塗りつぶします。
- 画像は `assets/` にあります。パックマンは向きごとに4コマで口が動きます
  (`1 → 2 → 3 → 2`、1コマ100ミリ秒)。frightened のゴーストは
  `blue_ghost.png`、eaten のゴーストは `dead_ghost.png` で描きます。
  スーパーパックガムは普通のパックガムの2倍の大きさです。
- 画面下の HUD には、**スコア、残機、レベル、残り時間**を表示します。各項目は
  ウィンドウの幅の4分の1を使い、はみ出しそうな文字は縮めます。

### Code Quality

- すべての関数とクラスに型ヒントと docstring(Google スタイル)を書いています。
- 開発中は `make lint`(`flake8` + `mypy`)でチェックしています。
- ゲーム中に変わってはいけないデータ(`JsonConfig`、`WindowConfig`、
  `GameConfig`)は **frozen** にしています。

---

## General Software Architecture

### Directory Layout

```text
.
├── README.md                  # この文書(英語版)
├── README_ja.md               # この文書(日本語版)
├── pac-man.py                 # エントリーポイント(メインループとシーン切り替え)
├── config.json                # 設定ファイルの例
├── highscore.json             # ハイスコア保存先(実行時に作成。Git には含めない)
├── Makefile
├── requirements.txt
├── mazegenerator-2.1.0-py3-none-any.whl   # 割り当てられた A-Maze-ing パッケージ
├── package.sh                 # パッケージ化のスクリプト(PyInstaller)
├── INSTRUCTIONS.txt           # パッケージに同梱する簡易説明書
├── assets/                    # 画像
│   ├── pacman-up/             # パックマンのアニメーション(向きごとのフォルダ)
│   ├── pacman-down/
│   ├── pacman-left/
│   ├── pacman-right/
│   ├── ghosts/                # Blinky、Pinky、Inky、Clyde、frightened、eaten
│   └── other/                 # パックガム
├── project_management/        # プロジェクト管理の資料(英語・日本語)
└── src/
    ├── data/
    │   ├── enums.py           # GameScene, Direction, GhostMode, Speed, Time
    │   ├── datas.py           # データ構造: GameData とその中身
    │   ├── highscore.py       # ハイスコアの検証・読み書き・ランキング描画
    │   └── parse.py           # Parser: 設定ファイル → GameData
    ├── character/
    │   ├── character.py       # Character(抽象クラス): 座標とマス目上の移動
    │   ├── pacman.py          # PacMan: キーボードで動く
    │   ├── ghosts.py          # Ghost(抽象クラス)+ Blinky, Pinky, Inky, Clyde
    │   └── pacgums.py         # PacGum, SuperPacGum
    ├── game/
    │   └── level.py           # Level: フレームごとの更新、当たり判定、描画
    └── menu/
        ├── menu_start.py      # スタートメニューとランキング表示
        ├── menu_guide.py      # 遊び方(操作方法・ルール)画面
        ├── menu_pause.py      # 一時停止画面
        └── menu_end.py        # クリア / ゲームオーバー画面と名前入力
```

### Data Structures

ゲームの状態はすべて**1つの `GameData`** にまとめています。中身は
**リセットされるタイミング**で分けているので、新しいゲームや新しいレベルを
始めるときは、その部分を作り直すだけで済みます。

```text
GameData
├── config  : GameConfig     – 読み込んだ後は変わらない
│   ├── setting : JsonConfig          (設定ファイルの全体のキー)
│   ├── window  : WindowConfig        (ウィンドウの大きさ、FPS)
│   └── levels  : list[LevelConfig]   (各レベルの大きさと生成した迷路)
├── scene   : GameScene      – 今どの画面か(MENU、GAME、PAUSE など)
├── session : SessionState   – 新しいゲームでリセット(スコア、残機、レベル番号、チート)
└── level   : LevelState     – 新しいレベルでリセット(キャラクター、パックガム、タイマー、キー)
```

座標は `Character` が持ち、レベル全体の状態(ゴーストの段階、タイマー、
押されているキー)は `LevelState` が持ちます。`Level` 自身はゲームの状態を
持たず、`GameData` を**読んで書き換えるだけ**です。そのため、画面側は必要な
情報をすべて1か所から読めます。

### Class Diagram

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
    class MainLoop {
        +main()
    }
    class MenuScreens {
        +menu_start(data, screen) GameScene
        +menu_guide(data, screen) GameScene
        +menu_pause(screen, level) GameScene
        +menu_end(data, screen) GameScene
    }
    class Highscore {
        +get_ranking(filename) list
        +save_score(name, score, filename) int
        +create_ranking(w, h, scores) Surface
    }

    Parser ..> GameData : builds
    GameData *-- LevelState
    LevelState o-- Character
    Level --> GameData : reads / updates
    MainLoop --> Parser : initializes
    MainLoop --> Level : drives
    MainLoop --> MenuScreens : switches scenes
    MenuScreens --> GameData : reads
    MenuScreens --> Highscore : loads / saves
```

パックガムは動きませんが、`Character` のサブクラスにしています。こうすると、
座標の扱いと当たり判定をほかのキャラクターと共通にできます。

### Interface Between Game Logic and Screens

`Level` は `data.scene == GameScene.GAME` の間だけ動きます。ゲームやレベルの
終わりは `data.scene` を変えて知らせ、メインループがそれに応じて処理します。

| `Level` が設定する `scene` | タイミング | メインループがすること |
| --- | --- | --- |
| `PAUSE` | `P` / `E` が押された | 一時停止メニューを出し、再開するときに `scene` を `GAME` に戻す |
| `LEVEL_CLEARE` | パックガムをすべて食べた、またはチートでスキップした | `Level.start_next_level()` を呼ぶ |
| `GAME_CLEAR` | 最後のレベルをクリアした | クリア画面と名前入力を出す |
| `GAME_OVER` | 残機がなくなった | ゲームオーバー画面と名前入力を出す |

メインループは毎フレーム `level.update()`、`level.draw(screen)`、
`pygame.display.flip()` の順に呼びます。

### Main Loop and Screen Modules

エントリーポイントの `pac-man.py` は `Parser` で `GameData` を構築し、
`data.scene` の値に応じて各画面関数と `Level` を切り替えます。

- `src/menu/menu_start.py`(`menu_start`):タイトル・操作案内と
  `highscore.py` のランキングを描画し、`SPACE` で `GameScene.GAME`、
  `H` で `GameScene.INSTRUCTION` を返します。ゲーム開始時には
  `pac-man.py` の `_reset_session()` でスコア・残機・レベルを初期化します。
- `src/menu/menu_guide.py`(`menu_guide`):操作方法と、`data.config.setting`
  から取得した得点・残機・制限時間を表示し、キー入力で `GameScene.MENU` に戻ります。
- `src/menu/menu_pause.py`(`menu_pause`):現在のゲーム画面の上に半透明の
  オーバーレイを重ねて一時停止を表示し、再開(`GAME`)またはタイトル復帰(`MENU`)を
  返します。
- `src/menu/menu_end.py`(`menu_end`):`data.scene` に応じて `GAME CLEAR` /
  `GAME OVER` とスコアを表示し、プレイヤー名入力後に `save_score()` を呼んで
  `GameScene.MENU` に戻ります。

各メニュー関数は個別の設定値をバラバラに受け取るのではなく `GameData` と
描画先の `screen` を受け取り、次に遷移する `GameScene` を返すインターフェースに
揃えています。

---

## Project Management

### Team Organization

| メンバー | 担当 | 担当ファイル |
| --- | --- | --- |
| **tsugimot** | **バックエンドを担当**。設定ファイルの読み込みとチェック、データ構造(`GameData`)、迷路生成パッケージの組み込み、キャラクターの移動、ゴーストの AI、パックガムの配置、レベルの処理(衝突判定、スコア、残機、制限時間、チートモード)、ゲーム画面の描画と HUD | `src/character/*`, `src/data/*`, `src/game/level.py` |
| **ykojima** | **フロントエンド・エントリーポイント・ハイスコア・パッケージ化を担当**。`pac-man.py` のメインループと画面遷移、スタート / 遊び方 / 一時停止 / 終了の各メニュー画面、ハイスコアの検証・保存・ランキング描画、実行ファイルのパッケージ化と配信 | `pac-man.py`, `src/menu/*`, `src/data/highscore.py` |

タスクは Jira で管理し、連絡は Discord で取りました。作業は機能ごとに Git の
ブランチを分けて進め、プルリクエストで `main` にマージしています。実際の
進み具合は Git の履歴に残っています。

### Project Management Directory

スケジュール(ガントチャート付き)、担当と進め方、設計の選択、リスク分析の
資料は
[`project_management/`](project_management/README_ja.md) にまとめています。

---

## Resources

### References

#### tsugimot
- [pygame のドキュメント](https://www.pygame.org/docs/):画面表示、描画、
  キーボード入力、時計
- [pydantic のドキュメント](https://docs.pydantic.dev/):`BaseModel` と
  `Field` による値のチェック
- [Python のドキュメント](https://docs.python.org/ja/3/):`abc`、`enum`、
  `dataclasses`、`heapq`、`json`
- [パックマン 解析プログラム動画から見る 追跡アルゴリズム](https://www.webcyou.com/?p=10440)(Jamey Pittman):
  元のゲームのゴーストがどう目標を決め、どうモードを切り替えるか。私たちの
  ゴーストの AI はこれをもとにしています。
- [[まとめ] A*アルゴリズムとその発展](https://zenn.dev/uamea/articles/a8fb9966fdfb93)
  (Red Blob Games):ゴーストの経路探索に使っているアルゴリズム
- [mypy のドキュメント](https://mypy.readthedocs.io/)と
  [flake8 のドキュメント](https://flake8.pycqa.org/)

#### ykojima
- [pygame のドキュメント](https://www.pygame.org/docs/):`pygame.font` によるテキスト描画、`pygame.event`(`KEYDOWN` / `event.unicode`)による名前入力、メニュー画面の描画
- [pygameで画面遷移を行うには? (Qiita)](https://qiita.com/macaronkunkun/items/d18388db2b7ea5bdcabf):スタート・遊び方・一時停止・終了画面を切り替えるシーン遷移の設計参考
- [Python 標準ライブラリ (`json` / `pathlib`)](https://docs.python.org/ja/3/library/):ハイスコアの JSON 永続化とファイルパス解決
- [PyInstaller 公式マニュアル](https://pyinstaller.org/en/stable/):`--windowed`・`--specpath` オプションおよび `sys.frozen` を使った実行時パス解決
- [【Python初心者】exe化して納品する手順まとめ (Qiita)](https://qiita.com/erinko1108/items/ea0986880f3cc78fc7c7):PyInstaller でのビルド手順と外部ファイル同梱時の注意点
- [itch.io Creator Documentation](https://itch.io/docs/creators/):限定公開(Restricted)ビルドのアップロードと配布手順

### AI Usage

#### tsugimot
AI(Claude Code)は、繰り返しの多い作業の補助として使いました。出力はすべて
自分で確認し、テストしています。

- **ドキュメント**:docstring を書く・整える作業と、既存のコードをもとにした
  この README の下書き。
- **静的解析**:`flake8` と `mypy` の警告の修正。
- **テスト**:本番のメインループができる前に、ゲームの処理を試すための一時的な
  エントリーポイント。プロジェクトには含めていません。

設計とゲームのロジック(データ構造、移動、ゴーストの AI、パックガムの配置、
レベルのルール)は自分で書きました。

#### ykojima
AI は調査やリファクタリングなどの補助として使用し、出力や修正内容はすべて自分で確認したうえで動作確認を行っています。

- **エラー原因特定と解析**:実行時エラーやパッケージ化時のパス・モジュール読み込みエラーの原因調査と切り分け。
- **リファクタリング・品質確認**:メニュー画面やハイスコア処理の重複整理、例外処理の追加、`flake8` / `mypy` のチェック。
- **ドキュメント**:README の担当セクションおよび docstringの作成補助。
- **コードリーディングの補助**:ペアが作成したバックエンド側の実装内容やインターフェースの把握。
- **マージの補助**:`main` ブランチとの差分確認およびブランチ統合時の確認作業。