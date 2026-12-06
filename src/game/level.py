"""
1つのレベルのゲーム進行と描画を行うモジュール。

Level       : 毎フレームの更新と描画を行うクラス
MAX_DT      : 1フレームで進める時間の上限(秒)
HIT_PACGUM  : パックガムを食べたと判定する距離
HIT_GHOST   : ゴーストに当たったと判定する距離
"""

from typing import cast
from src.data.datas import GameData
from src.data.enums import GhostMode, Time, GameScene, Direction
from src.character.character import Character
from src.character.pacman import PacMan
from src.character.pacgums import PacGum, SuperPacGum
from src.character.ghosts import Ghost
import pygame as pg

MAX_DT = 0.1
HIT_PACGUM = 0.5
HIT_GHOST = 0.5


class Level:
    """
    1つのレベルのゲーム進行と描画を行うクラス。

    ゲームの状態はGameDataに置き、このクラスはそれを更新する。

    Attributes:
        data: ゲーム全体のデータ
    """

    def __init__(self, data: GameData) -> None:
        """
        GameDataを受け取り、フレームの時間を測る時計を用意する。

        Args:
            data: ゲーム全体のデータ
        """
        self.data = data
        self._clock = pg.time.Clock()

    def update(self) -> None:
        """
        1フレーム分、レベルの状態を更新する。手順は以下の通り。

        1. 前のフレームからの経過時間(dt)を求める。上限はMAX_DT。
        2. ゲーム画面でなければ何もしない。
        3. キー入力を取得し、一時停止(P/E)とチートの切り替え(C)を行う。
           チート中にN/Qが押されたら、レベルクリアにする。
        4. 各キャラクターを動かす。
        5. パックガムを食べる。すべて食べたら、レベルクリアにする。
        6. チート中でなければ、ゴーストとの当たり判定をする。
        7. ゲーム画面のままなら、ゴーストのモードとレベルの残り時間を更新する。
        """
        dt = self._clock.tick(self.data.config.window.fps) / 1000
        dt = min(dt, MAX_DT)
        if self.data.scene != GameScene.GAME:
            return

        prev_keys = self.data.level.current_keys
        self.data.level.current_keys = pg.key.get_pressed()
        keys = self.data.level.current_keys
        # 押した瞬間だけ切り替える
        was_pressed = prev_keys is not None and prev_keys[pg.K_c]

        if keys[pg.K_p] or keys[pg.K_e]:
            self.data.scene = GameScene.PAUSE

        if keys[pg.K_c] and not was_pressed:
            self.data.session.cheat = not self.data.session.cheat

        # 押した瞬間だけスキップする。
        was_skip_pressed = (
            prev_keys is None or prev_keys[pg.K_n] or prev_keys[pg.K_q]
        )
        is_skip_pressed = keys[pg.K_n] or keys[pg.K_q]
        if (self.data.session.cheat and is_skip_pressed
                and not was_skip_pressed):
            self._clear_level()
            return

        for character in self.data.level.characters:
            character.update(dt, self.data.level)

        self._eat_pacgums()
        if self._all_pacgums_eaten():
            self._clear_level()
            return

        if not self.data.session.cheat:
            self._hit_ghosts()

        if self.data.scene != GameScene.GAME:
            return

        self._update_ghost_mode(dt)
        self._update_game_time(dt)

    def draw(self, screen: pg.Surface) -> None:
        """
        迷路とキャラクターをscreenに描画する。

        画面への反映(pg.display.flip())は、このメソッドの外で行う。

        Args:
            screen: 描画先のSurface
        """
        self._draw_maze(screen)
        self._draw_characters(screen)
        self._draw_hud(screen)

    def start_next_level(self) -> None:
        """
        次のレベルの状態を作り、ゲーム画面にする。

        最後のレベルだった場合は、ゲームクリア画面にする。
        """
        next_level = self.data.session.level_index + 1
        if next_level >= len(self.data.config.levels):
            self.data.scene = GameScene.GAME_CLEAR
            return

        self.data.session.level_index = next_level
        self.data.level = self.data.reset_level_as(next_level)
        self.data.scene = GameScene.GAME

    def _draw_maze(self, screen: pg.Surface) -> None:
        """
        画面を黒で塗りつぶし、迷路の壁を描画する。

        1セルの大きさは、画面の上下左右に40ピクセル以上の余白を残して
        迷路が収まる大きさにし、迷路を画面の中央に置く。

        Args:
            screen: 描画先のSurface
        """
        if not self.data.session.cheat:
            WALL_COL = (180, 235, 255)
        else:
            WALL_COL = (255, 20, 147)

        config = self.data.config.levels[self.data.session.level_index]
        maze = config.maze
        width, height = screen.get_size()
        rows = len(maze)
        cols = len(maze[0])
        tile = max(1, min((width - 80) // cols, (height - 80) // rows))
        THICK = max(1, tile // 6)

        offset_x = (screen.get_width() - cols * tile) // 2
        offset_y = (screen.get_height() - rows * tile) // 2

        screen.fill((0, 0, 0))

        for y, row in enumerate(maze):
            for x, cell in enumerate(row):
                px = offset_x + x * tile
                py = offset_y + y * tile
                if cell == 15:
                    pg.draw.rect(screen, WALL_COL, (px, py, tile, tile))
                if cell & 1:
                    pg.draw.line(screen, WALL_COL, (px, py),
                                 (px + tile, py), THICK)
                if cell & 2:
                    pg.draw.line(screen, WALL_COL, (px + tile, py),
                                 (px + tile, py + tile), THICK)
                if cell & 4:
                    pg.draw.line(screen, WALL_COL, (px, py + tile),
                                 (px + tile, py + tile), THICK)
                if cell & 8:
                    pg.draw.line(screen, WALL_COL, (px, py),
                                 (px, py + tile), THICK)

    def _draw_characters(self, screen: pg.Surface) -> None:
        """
        パックガム、パックマン、ゴーストの順に描画する。

        Args:
            screen: 描画先のSurface
        """
        config = self.data.config.levels[self.data.session.level_index]
        level = self.data.level
        maze = config.maze
        width, height = screen.get_size()
        rows = len(maze)
        cols = len(maze[0])
        tile = max(1, min((width - 80) // cols, (height - 80) // rows))
        offset_x = (screen.get_width() - cols * tile) // 2
        offset_y = (screen.get_height() - rows * tile) // 2

        for pacgum in level.pacgums:
            px = offset_x + pacgum.x * tile
            py = offset_y + pacgum.y * tile
            self._draw_pacgum(pacgum, screen, px, py, tile)

        for character in level.characters:
            px = offset_x + character.x * tile
            py = offset_y + character.y * tile
            if character.__class__.__name__ == "PacMan":
                self._draw_pacman(
                    cast(PacMan, character), screen, px, py, tile)
            elif character.__class__.__name__ in (
                "Blinky", "Pinky", "Inky", "Clyde"
            ):
                self._draw_ghost(
                    cast(Ghost, character), screen, px, py, tile)

    def _draw_hud(self, screen: pg.Surface) -> None:
        """
        画面の下に、スコア・残機・レベル・残り時間を横に並べて描画する。

        画面の幅を4等分し、それぞれの中央に「項目名 値」を1つずつ置く。
        文字の幅が枠の幅-10ピクセルより広いときは、その幅まで縮めて
        はみ出しと隣の項目との重なりを防ぐ。
        高さは、迷路の下にある40ピクセルの余白の中央に合わせる。
        残り時間は秒の整数部分を表示する。

        Args:
            screen: 描画先のSurface
        """
        TEXT_COL = (255, 255, 255)

        session = self.data.session
        config = self.data.config.levels[session.level_index]
        level = self.data.level

        items = [
            ("Score:", f"{session.score}"),
            ("Life:", f"{session.lives_left}"),
            ("Level:", f"{config.level}"),
            ("Time:", f"{int(level.game_time_left)}"),
        ]

        font = pg.font.Font(None, 40)
        width, height = screen.get_size()
        slot = width // len(items)
        center_y = height - 20

        for i, (label, value) in enumerate(items):
            text = font.render(f"{label} {value}", True, TEXT_COL)
            max_w = slot - 10
            if text.get_width() > max_w:
                h = text.get_height() * max_w // text.get_width()
                text = pg.transform.smoothscale(text, (max_w, h))
            center_x = slot * i + slot // 2
            screen.blit(text, text.get_rect(center=(center_x, center_y)))

    def _draw_pacman(
        self, pacman: PacMan, screen: pg.Surface,
        px: float, py: float, tile: int
    ) -> None:
        """
        パックマンを向いている方角の画像で描画する。

        100ミリ秒ごとに画像を切り替えて、口を開け閉めさせる。

        Args:
            pacman: 描画するパックマン
            screen: 描画先のSurface
            px: 描画する位置のx座標(ピクセル)
            py: 描画する位置のy座標(ピクセル)
            tile: 1セルの大きさ(ピクセル)
        """
        if pacman.current_dir == Direction.UP:
            path = "assets/pacman-up/"
        elif pacman.current_dir == Direction.DOWN:
            path = "assets/pacman-down/"
        elif pacman.current_dir == Direction.RIGHT:
            path = "assets/pacman-right/"
        elif pacman.current_dir == Direction.LEFT:
            path = "assets/pacman-left/"

        order = ["1.png", "2.png", "3.png", "2.png"]
        step = pg.time.get_ticks() // 100
        num = order[step % 4]

        path = path + num
        image = pg.image.load(path)
        image = pg.transform.scale(image, (tile, tile))
        screen.blit(image, (px, py))

    def _draw_ghost(
        self, ghost: Ghost, screen: pg.Surface,
        px: float, py: float, tile: int
    ) -> None:
        """
        ゴーストをモードに応じた画像で描画する。

        FRIGHTENモードではblue_ghost.png、EATENとHOUSEモードでは
        dead_ghost.png、それ以外ではゴーストごとの画像を使う。

        Args:
            ghost: 描画するゴースト
            screen: 描画先のSurface
            px: 描画する位置のx座標(ピクセル)
            py: 描画する位置のy座標(ピクセル)
            tile: 1セルの大きさ(ピクセル)
        """
        if ghost.__class__.__name__ == "Blinky":
            path = "assets/ghosts/blinky.png"
        elif ghost.__class__.__name__ == "Pinky":
            path = "assets/ghosts/pinky.png"
        elif ghost.__class__.__name__ == "Inky":
            path = "assets/ghosts/inky.png"
        elif ghost.__class__.__name__ == "Clyde":
            path = "assets/ghosts/clyde.png"

        if ghost.mode == GhostMode.FRIGHTEN:
            path = "assets/ghosts/blue_ghost.png"
        elif ghost.mode in (GhostMode.EATEN, GhostMode.HOUSE):
            path = "assets/ghosts/dead_ghost.png"

        image = pg.image.load(path)
        image = pg.transform.scale(image, (tile, tile))
        screen.blit(image, (px, py))

    def _draw_pacgum(
        self, pacgum: PacGum | SuperPacGum, screen: pg.Surface,
        px: float, py: float, tile: int
    ) -> None:
        """
        まだ食べられていないパックガムを描画する。

        スーパーパックガムは普通のパックガムの2倍の大きさにし、
        セルの中央に置く。

        Args:
            pacgum: 描画するパックガム
            screen: 描画先のSurface
            px: 描画する位置のx座標(ピクセル)
            py: 描画する位置のy座標(ピクセル)
            tile: 1セルの大きさ(ピクセル)
        """
        if not pacgum.exist:
            return

        path = "assets/other/dot.png"

        if pacgum.__class__.__name__ == "PacGum":
            size = tile
        elif pacgum.__class__.__name__ == "SuperPacGum":
            size = tile * 2

        image = pg.image.load(path)
        image = pg.transform.scale(image, (size, size))
        screen.blit(image, (px + (tile - size) // 2, py + (tile - size) // 2))

    def _eat_pacgums(self) -> None:
        """
        パックマンと重なっているパックガムを食べ、スコアを加える。

        スーパーパックガムを食べたときは、ゴーストをFRIGHTENモードにする。
        """
        pacman = self.data.level.pacman
        setting = self.data.config.setting

        for pacgum in self.data.level.pacgums:
            if pacgum.exist and self._is_hit(pacman, pacgum, HIT_PACGUM):
                pacgum.exist = False
                if isinstance(pacgum, SuperPacGum):
                    self.data.session.score += setting.points_per_super_pacgum
                    self._frighten_ghosts()
                else:
                    self.data.session.score += setting.points_per_pacgum

    def _all_pacgums_eaten(self) -> bool:
        """
        パックガムがすべて食べられたかを判定する。

        Returns:
            すべて食べられていればTrue
            そうでなければFalse
        """
        for pacgum in self.data.level.pacgums:
            if pacgum.exist:
                return False
        return True

    def _clear_level(self) -> None:
        """レベルクリア画面にする。最後のレベルならゲームクリア画面にする。"""
        if self.data.session.level_index + 1 >= len(self.data.config.levels):
            self.data.scene = GameScene.GAME_CLEAR
        else:
            self.data.scene = GameScene.LEVEL_CLEARE

    def _hit_ghosts(self) -> None:
        """
        パックマンとゴーストの当たり判定をする。

        FRIGHTENモードのゴーストに当たったら、スコアを加えてEATENモードにする。
        EATENモードのゴーストは無視する。
        それ以外のゴーストに当たったら、残機を減らす。
        """
        level = self.data.level
        pacman = level.pacman

        for character in level.characters:
            if not isinstance(character, Ghost):
                continue
            elif self._is_hit(pacman, character, HIT_GHOST):
                if character.mode == GhostMode.FRIGHTEN:
                    self.data.session.score += (
                        self.data.config.setting.points_per_ghost
                    )
                    character.mode = GhostMode.EATEN
                elif character.mode == GhostMode.EATEN:
                    continue
                else:
                    self._lose_life()
                    return

    def _frighten_ghosts(self) -> None:
        """
        ゴーストをFRIGHTENモードにし、FRIGHTENの残り時間を設定する。

        EATENモードのゴーストはそのままにする。
        """
        level = self.data.level
        level.ghost_mode = GhostMode.FRIGHTEN
        self._set_ghosts_mode(GhostMode.FRIGHTEN)
        level.frighten_time_left = Time.FRIGHTEN

    def _update_ghost_mode(self, dt: float) -> None:
        """
        今のモードの残り時間をdtだけ減らし、0以下になったらモードを切り替える。

        SCATTERが終わるとCHASE、CHASEが終わるとSCATTERになる。
        FRIGHTENとEATENが終わると、元のモードに戻る。
        HOUSEが終わるとSCATTERになる。

        Args:
            dt: 1フレームで経過する秒数。単位は秒。
        """
        level = self.data.level
        mode = level.ghost_mode

        if mode == GhostMode.SCATTER:
            level.scatter_time_left -= dt
            if level.scatter_time_left <= 0:
                self._set_chase()
        elif mode == GhostMode.CHASE:
            level.chase_time_left -= dt
            if level.chase_time_left <= 0:
                self._set_scatter()
        elif mode == GhostMode.FRIGHTEN:
            level.frighten_time_left -= dt
            if level.frighten_time_left <= 0:
                level.frighten_time_left = 0
                self._resume_mode()
        elif mode == GhostMode.EATEN:
            level.eaten_time_left -= dt
            if level.eaten_time_left <= 0:
                level.eaten_time_left = 0
                self._resume_mode()
        elif mode == GhostMode.HOUSE:
            level.house_time_left -= dt
            if level.house_time_left <= 0:
                level.house_time_left = 0
                self._set_scatter()

    def _set_scatter(self) -> None:
        """
        ゴーストをSCATTERモードにし、SCATTERの残り時間を設定する。

        CHASEの残り時間は0にする。EATENモードのゴーストはそのままにする。
        """
        level = self.data.level
        level.ghost_mode = GhostMode.SCATTER
        self._set_ghosts_mode(GhostMode.SCATTER)
        level.scatter_time_left = Time.SCATTER
        level.chase_time_left = 0

    def _set_chase(self) -> None:
        """
        ゴーストをCHASEモードにし、CHASEの残り時間を設定する。

        SCATTERの残り時間は0にする。EATENモードのゴーストはそのままにする。
        """
        level = self.data.level
        level.ghost_mode = GhostMode.CHASE
        self._set_ghosts_mode(GhostMode.CHASE)
        level.chase_time_left = Time.CHASE
        level.scatter_time_left = 0

    def _resume_mode(self) -> None:
        """
        FRIGHTENやEATENが終わったあと、元のモードに戻す。

        CHASEの残り時間があればCHASE、SCATTERの残り時間があればSCATTERに
        戻す。どちらもなければ、新しくSCATTERモードを始める。
        """
        level = self.data.level
        if level.chase_time_left > 0:
            level.ghost_mode = GhostMode.CHASE
            self._set_ghosts_mode(GhostMode.CHASE)
        elif level.scatter_time_left > 0:
            level.ghost_mode = GhostMode.SCATTER
            self._set_ghosts_mode(GhostMode.SCATTER)
        else:
            self._set_scatter()

    def _set_ghosts_mode(self, mode: GhostMode) -> None:
        """
        EATENモード以外のゴーストのモードをmodeにする。

        Args:
            mode: 設定するモード
        """
        for character in self.data.level.characters:
            if (isinstance(character, Ghost)
                    and character.mode != GhostMode.EATEN):
                character.mode = mode

    def _update_game_time(self, dt: float) -> None:
        """
        レベルの残り時間をdtだけ減らす。

        残り時間がなくなったら、残り時間を元に戻して残機を1減らす。

        Args:
            dt: 1フレームで経過する秒数。単位は秒。
        """
        level = self.data.level
        level.game_time_left -= dt
        if level.game_time_left > 0:
            return

        level.game_time_left = self.data.config.setting.level_max_time
        self._lose_life()

    def _lose_life(self) -> None:
        """
        残機を1減らす。

        残機が0になったら、ゲームオーバー画面にする。そうでなければ、
        キャラクターをスポーン地点に戻し、ゴーストをCHASEモードから始め直す。
        """
        session = self.data.session
        session.lives_left -= 1
        if session.lives_left <= 0:
            session.lives_left = 0
            self.data.scene = GameScene.GAME_OVER
            return

        for character in self.data.level.characters:
            self._respawn(character)

        level = self.data.level
        level.frighten_time_left = 0
        level.eaten_time_left = 0
        level.house_time_left = 0
        self._set_chase()

    @staticmethod
    def _is_hit(a: Character, b: Character, distance: float) -> bool:
        """
        aとbが当たっているかを判定する。

        Args:
            a: 1つ目のキャラクター
            b: 2つ目のキャラクター
            distance: 当たりとみなす距離(x方向・y方向それぞれ)

        Returns:
            x方向とy方向の距離がどちらもdistance未満ならTrue
            そうでなければFalse
        """
        return abs(a.x - b.x) < distance and abs(a.y - b.y) < distance

    @staticmethod
    def _respawn(character: Character) -> None:
        """
        キャラクターをスポーン地点に戻し、向きを右にする。

        Args:
            character: 戻すキャラクター
        """
        character.x, character.y = character.spawn
        character.current_dir = Direction.RIGHT
        character.next_dir = Direction.RIGHT
