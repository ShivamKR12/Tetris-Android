import json
import os
import sys
from random import randrange
import pygame

from settings import (
    RESOLUTION, GAME_RESOLUTION, FPS,
    resource_path
)
from game import TetrisGame
from android_lifecycle import LifecycleManager, is_back_event, is_edge_touch, open_url

SPEED_TABLE = {'SLOW': 42, 'NORMAL': 60, 'FAST': 88}


class App:
    """Neon space-arcade Tetris wrapper with Main Menu, Settings, Pause & Quit."""

    def __init__(self):
        pygame.init()

        _info = pygame.display.Info()
        _pw = _info.current_w if _info.current_w > 0 else 1080
        _ph = _info.current_h if _info.current_h > 0 else 2340
        if _ph >= _pw:
            self.full_w = RESOLUTION[0]
            self.full_h = max(RESOLUTION[1], int(round(RESOLUTION[0] * (_ph / float(_pw)))))
        else:
            self.full_h = RESOLUTION[1]
            self.full_w = max(RESOLUTION[0], int(round(RESOLUTION[1] * (_pw / float(_ph)))))
        self.offset_x = (self.full_w - RESOLUTION[0]) // 2
        self.offset_y = (self.full_h - RESOLUTION[1]) // 2

        self.screen = pygame.display.set_mode((self.full_w, self.full_h), pygame.SCALED | pygame.FULLSCREEN)
        self.window_width, self.window_height = self.screen.get_size()
        self.virtual_screen = pygame.Surface(RESOLUTION).convert()
        self.game_screen = pygame.Surface(GAME_RESOLUTION).convert()
        self.clock = pygame.time.Clock()

        try:
            icon_img = pygame.image.load(resource_path('img/Tetris-icon.png')).convert_alpha()
            pygame.display.set_icon(icon_img)
        except Exception:
            pass

        self.calculate_scale_and_margins()

        try:
            self.bg = pygame.image.load(resource_path('img/bg.jpg')).convert()
            self.game_bg = pygame.image.load(resource_path('img/bg2.jpg')).convert()
        except Exception:
            self.bg = pygame.Surface(RESOLUTION)
            self.bg.fill((16, 18, 32))
            self.game_bg = pygame.Surface(GAME_RESOLUTION)
            self.game_bg.fill((5, 5, 12))

        # Pre-baked seamless full-screen space backdrop (zero black bars on tall phones!)
        self._outer_bg = pygame.transform.smoothscale(self.bg, (self.full_w, self.full_h)).convert()
        _outer_dim = pygame.Surface((self.full_w, self.full_h), pygame.SRCALPHA, 32)
        _outer_dim.fill((6, 8, 22, 130))
        self._outer_bg.blit(_outer_dim, (0, 0))
        _frame = pygame.Rect(self.offset_x - 3, self.offset_y - 3, RESOLUTION[0] + 6, RESOLUTION[1] + 6)
        pygame.draw.rect(self._outer_bg, (0, 175, 220), _frame, 2, 10)

        try:
            self.main_font = pygame.font.Font(resource_path('font/font.ttf'), 65)
            self.font = pygame.font.Font(resource_path('font/font.ttf'), 42)
            self.small_font = pygame.font.Font(resource_path('font/font.ttf'), 28)
        except Exception:
            self.main_font = pygame.font.SysFont('sans-serif', 65, bold=True)
            self.font = pygame.font.SysFont('sans-serif', 42)
            self.small_font = pygame.font.SysFont('sans-serif', 28)

        self.title_tetris = self.main_font.render('TETRIS', True, pygame.Color('darkorange'))
        self.title_score = self.font.render('score:', True, pygame.Color('green'))
        self.title_record = self.font.render('record:', True, pygame.Color('purple'))

        self.settings_path = os.path.join(os.path.expanduser("~"), ".tetris_settings.json")
        self.settings = self._load_settings()

        self.game = TetrisGame()
        self.screen_state = 'MENU'  # 'MENU', 'SETTINGS', 'PLAYING', 'PAUSED', 'GAMEOVER_ANIM', 'GAMEOVER'
        self._settings_return = 'MENU'
        self._buttons = {}
        self._pressed_pos = None
        self._pause_rect = pygame.Rect(496, 28, 228, 66)
        self._anim_idx = 0
        self._anim_hold = 0
        self._anim_colors = []
        self._shade_menu = pygame.Surface(RESOLUTION, pygame.SRCALPHA, 32)
        self._shade_menu.fill((8, 10, 24, 175))
        self._shade_settings = pygame.Surface(RESOLUTION, pygame.SRCALPHA, 32)
        self._shade_settings.fill((6, 8, 20, 205))
        self._shade_pause = pygame.Surface(RESOLUTION, pygame.SRCALPHA, 32)
        self._shade_pause.fill((8, 10, 24, 195))
        self._shade_gameover = pygame.Surface(RESOLUTION, pygame.SRCALPHA, 32)
        self._shade_gameover.fill((8, 8, 20, 205))
        self._social_icons = {}
        for _k in ('itch', 'github'):
            try:
                _s = pygame.image.load(resource_path(f'img/social/{_k}.png')).convert_alpha()
                self._social_icons[_k] = pygame.transform.scale(_s, (78, 78))
            except Exception:
                pass

        self.sounds = {}
        for _name, _fn in (('click', 'click.ogg'), ('drop', 'drop.ogg'), ('clear', 'clear.wav'), ('gameover', 'gameover.ogg'), ('bgm', 'bgm.ogg')):
            try:
                self.sounds[_name] = pygame.mixer.Sound(resource_path(f'audio/{_fn}'))
            except Exception:
                pass

        self.lifecycle = LifecycleManager(
            has_audio=True,
            on_pause=self._on_pause,
            on_volume_scale=lambda _s: self._apply_audio(),
        )
        self._apply_audio()
        if 'bgm' in self.sounds:
            try:
                self.sounds['bgm'].play(-1)
            except Exception:
                pass

    def _apply_audio(self):
        base = 1.0 if self.settings.get('sound', True) else 0.0
        duck = self.lifecycle.volume_scale if hasattr(self, 'lifecycle') else 1.0
        for name, snd in self.sounds.items():
            try:
                snd.set_volume(max(0.0, min(1.0, base * duck * (0.28 if name == 'bgm' else 0.85))))
            except Exception:
                pass

    def _play_sfx(self, name):
        snd = self.sounds.get(name)
        if snd and self.settings.get('sound', True):
            try:
                snd.play()
            except Exception:
                pass

    def _load_settings(self):
        defaults = {'speed': 'NORMAL', 'sound': True}
        try:
            if os.path.exists(self.settings_path):
                with open(self.settings_path, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    if data.get('speed') in SPEED_TABLE:
                        defaults['speed'] = data['speed']
                    if 'sound' in data:
                        defaults['sound'] = bool(data['sound'])
        except Exception:
            pass
        return defaults

    def _save_settings(self):
        try:
            with open(self.settings_path, 'w', encoding='utf-8') as f:
                json.dump(self.settings, f)
        except Exception:
            pass

    def _on_pause(self):
        self.game.set_record()
        self._save_settings()
        if self.screen_state == 'PLAYING':
            self.screen_state = 'PAUSED'

    def calculate_scale_and_margins(self):
        scale_width = self.window_width / RESOLUTION[0]
        scale_height = self.window_height / RESOLUTION[1]
        self.scale = min(scale_width, scale_height)
        self.scaled_width = int(RESOLUTION[0] * self.scale)
        self.scaled_height = int(RESOLUTION[1] * self.scale)
        self.margin_x = (self.window_width - self.scaled_width) // 2
        self.margin_y = (self.window_height - self.scaled_height) // 2

    def _start_new_game(self):
        self.game.reset_game()
        self.game.animation_speed = SPEED_TABLE[self.settings['speed']]
        self.screen_state = 'PLAYING'

    def _draw_neon_btn(self, label, rect, bg=(22, 26, 48), border=(0, 215, 255), text_col=(255, 255, 255)):
        pressed = bool(self._pressed_pos and rect.collidepoint(self._pressed_pos))
        elev = 6
        if pressed:
            face = rect.move(0, elev)
            bg_c = tuple(min(255, c + 26) for c in bg)
            b_c = tuple(min(255, c + 35) for c in border)
        else:
            lip_col = tuple(max(0, c // 2) for c in border)
            pygame.draw.rect(self.virtual_screen, lip_col, rect.move(0, elev), 0, 16)
            face = rect
            bg_c = bg
            b_c = border
        pygame.draw.rect(self.virtual_screen, bg_c, face, 0, 16)
        # Subtle neon arcade top gloss bar
        gloss = pygame.Rect(face.left + 12, face.top + 6, max(1, face.width - 24), max(4, face.height // 4))
        pygame.draw.rect(self.virtual_screen, tuple(min(255, c + 28) for c in bg_c), gloss, 0, 8)
        pygame.draw.rect(self.virtual_screen, b_c, face, 4, 16)
        txt = self.small_font.render(label, True, text_col)
        self.virtual_screen.blit(txt, txt.get_rect(center=face.center))
        self._buttons[label] = rect

    def _draw_menu(self):
        self.virtual_screen.blit(self.bg, (0, 0))
        self.virtual_screen.blit(self._shade_menu, (0, 0))

        cx = RESOLUTION[0] // 2
        t_sh = self.main_font.render("TETRIS", True, (60, 24, 0))
        t_fg = self.main_font.render("TETRIS", True, pygame.Color('darkorange'))
        tr = t_fg.get_rect(center=(cx, 195))
        self.virtual_screen.blit(t_sh, tr.move(4, 4))
        self.virtual_screen.blit(t_fg, tr)

        rec = self.small_font.render(f"RECORD: {self.game.record}", True, (220, 160, 255))
        self.virtual_screen.blit(rec, rec.get_rect(center=(cx, 268)))

        # Colorful tetromino block strip accent
        colors = [(0, 220, 255), (255, 165, 0), (120, 255, 100), (200, 80, 255), (255, 70, 70)]
        start_x = cx - (len(colors) * 44) // 2
        for i, col in enumerate(colors):
            pygame.draw.rect(self.virtual_screen, col, (start_x + i * 44, 314, 36, 36), 0, 6)

        self._buttons.clear()
        bw, bh = 420, 86
        self._draw_neon_btn("PLAY", pygame.Rect(cx - bw // 2, 415, bw, bh), bg=(28, 70, 48), border=(80, 255, 130))
        self._draw_neon_btn("SETTINGS", pygame.Rect(cx - bw // 2, 535, bw, bh), bg=(24, 40, 72), border=(0, 215, 255))
        self._draw_neon_btn("QUIT", pygame.Rect(cx - bw // 2, 655, bw, bh), bg=(76, 26, 36), border=(255, 95, 110))
        if 'itch' in self._social_icons:
            _ir = self._social_icons['itch'].get_rect(center=(cx - 72, 818))
            self.virtual_screen.blit(self._social_icons['itch'], _ir)
            self._buttons['__ITCH__'] = _ir.inflate(16, 16)
        if 'github' in self._social_icons:
            _gr = self._social_icons['github'].get_rect(center=(cx + 72, 818))
            self.virtual_screen.blit(self._social_icons['github'], _gr)
            self._buttons['__GITHUB__'] = _gr.inflate(16, 16)

    def _draw_settings(self):
        self.virtual_screen.blit(self.bg, (0, 0))
        self.virtual_screen.blit(self._shade_settings, (0, 0))

        cx = RESOLUTION[0] // 2
        panel = pygame.Rect(cx - 270, 150, 540, 650)
        pygame.draw.rect(self.virtual_screen, (16, 20, 38), panel, 0, 20)
        pygame.draw.rect(self.virtual_screen, (0, 215, 255), panel, 4, 20)

        t = self.font.render("SETTINGS", True, pygame.Color('darkorange'))
        self.virtual_screen.blit(t, t.get_rect(center=(cx, 224)))

        self._buttons.clear()
        bw, bh = 440, 82
        self._draw_neon_btn(f"SPEED: {self.settings['speed']}", pygame.Rect(cx - bw // 2, 298, bw, bh))
        self._draw_neon_btn(f"SOUND: {'ON' if self.settings.get('sound', True) else 'OFF'}", pygame.Rect(cx - bw // 2, 404, bw, bh), bg=(28, 70, 48), border=(80, 255, 130))
        self._draw_neon_btn("RESET RECORD", pygame.Rect(cx - bw // 2, 510, bw, bh), bg=(72, 28, 60), border=(220, 120, 255))
        self._draw_neon_btn("BACK", pygame.Rect(cx - 150, 646, 300, 80), bg=(36, 42, 66), border=(255, 165, 0))

    def _draw_pause(self):
        self.virtual_screen.blit(self._shade_pause, (0, 0))

        cx = RESOLUTION[0] // 2
        t = self.main_font.render("PAUSED", True, (0, 225, 255))
        self.virtual_screen.blit(t, t.get_rect(center=(cx, 220)))

        self._buttons.clear()
        bw, bh = 400, 80
        self._draw_neon_btn("RESUME", pygame.Rect(cx - bw // 2, 325, bw, bh), bg=(28, 70, 48), border=(80, 255, 130))
        self._draw_neon_btn("SETTINGS", pygame.Rect(cx - bw // 2, 428, bw, bh), bg=(24, 40, 72), border=(0, 215, 255))
        self._draw_neon_btn("MAIN MENU", pygame.Rect(cx - bw // 2, 531, bw, bh), bg=(40, 38, 66), border=(255, 165, 0))
        self._draw_neon_btn("QUIT", pygame.Rect(cx - bw // 2, 634, bw, bh), bg=(76, 26, 36), border=(255, 95, 110))

    def _draw_gameover(self):
        self.virtual_screen.blit(self._shade_gameover, (0, 0))

        cx = RESOLUTION[0] // 2
        t = self.main_font.render("GAME OVER", True, (255, 88, 96))
        self.virtual_screen.blit(t, t.get_rect(center=(cx, 260)))
        sc = self.font.render(f"SCORE: {self.game.score}", True, (255, 255, 255))
        self.virtual_screen.blit(sc, sc.get_rect(center=(cx, 355)))
        rc = self.small_font.render(f"RECORD: {self.game.record}", True, (220, 160, 255))
        self.virtual_screen.blit(rc, rc.get_rect(center=(cx, 415)))

        self._buttons.clear()
        bw, bh = 380, 82
        self._draw_neon_btn("PLAY AGAIN", pygame.Rect(cx - bw // 2, 495, bw, bh), bg=(28, 70, 48), border=(80, 255, 130))
        self._draw_neon_btn("MAIN MENU", pygame.Rect(cx - bw // 2, 602, bw, bh), bg=(24, 40, 72), border=(0, 215, 255))

    def _handle_btn_tap(self, pos):
        for label, rect in list(self._buttons.items()):
            if rect.inflate(14, 14).collidepoint(pos):
                self._play_sfx('click')
                if self.screen_state == 'MENU':
                    if label == 'PLAY':
                        self._start_new_game()
                    elif label == 'SETTINGS':
                        self._settings_return = 'MENU'
                        self.screen_state = 'SETTINGS'
                    elif label == 'QUIT':
                        return 'quit'
                    elif label == '__ITCH__':
                        open_url('https://shivamkr12.itch.io/')
                    elif label == '__GITHUB__':
                        open_url('https://github.com/ShivamKR12/Tetris-Android')
                elif self.screen_state == 'SETTINGS':
                    if label.startswith('SPEED:'):
                        cycle = {'SLOW': 'NORMAL', 'NORMAL': 'FAST', 'FAST': 'SLOW'}
                        self.settings['speed'] = cycle[self.settings['speed']]
                        self._save_settings()
                    elif label.startswith('SOUND:'):
                        self.settings['sound'] = not self.settings.get('sound', True)
                        self._apply_audio()
                        self._save_settings()
                    elif label == 'RESET RECORD':
                        self.game.record = '0'
                        try:
                            p = os.path.join(os.path.expanduser("~"), ".tetris_record")
                            if os.path.exists(p): os.remove(p)
                        except Exception:
                            pass
                    elif label == 'BACK':
                        self.screen_state = self._settings_return
                elif self.screen_state == 'PAUSED':
                    if label == 'RESUME':
                        self.screen_state = 'PLAYING'
                    elif label == 'SETTINGS':
                        self._settings_return = 'PAUSED'
                        self.screen_state = 'SETTINGS'
                    elif label == 'MAIN MENU':
                        self.screen_state = 'MENU'
                    elif label == 'QUIT':
                        return 'quit'
                    elif label == '__ITCH__':
                        open_url('https://shivamkr12.itch.io/')
                    elif label == '__GITHUB__':
                        open_url('https://github.com/ShivamKR12/Tetris-Android')
                elif self.screen_state == 'GAMEOVER':
                    if label == 'PLAY AGAIN':
                        self._start_new_game()
                    elif label == 'MAIN MENU':
                        self.screen_state = 'MENU'
                elif self.screen_state == 'PLAYING' and label == 'PAUSE':
                    self.screen_state = 'PAUSED'
                return 'handled'
        return None

    def run(self):
        running = True
        while running:
            res = self.lifecycle.wait_if_paused(self.screen, self.clock)
            if res == 'quit':
                break

            if self.screen_state in ('MENU', 'SETTINGS', 'PAUSED', 'GAMEOVER'):
                for event in pygame.event.get():
                    if self.lifecycle.handle_event(event): continue
                    if event.type == pygame.QUIT:
                        running = False
                        break
                    if is_back_event(event):
                        if self.screen_state == 'SETTINGS':
                            self.screen_state = self._settings_return
                        elif self.screen_state == 'PAUSED':
                            self.screen_state = 'PLAYING'
                        elif self.screen_state == 'GAMEOVER':
                            self.screen_state = 'MENU'
                        else:
                            running = False
                            break
                    tap = None
                    if event.type == pygame.FINGERUP and not is_edge_touch(event, bottom_margin=0.05, top_margin=0.02):
                        self._pressed_pos = None
                        tap = (event.x * self.full_w - self.offset_x, event.y * self.full_h - self.offset_y)
                    elif event.type == pygame.MOUSEBUTTONUP and not getattr(event, 'touch', False):
                        self._pressed_pos = None
                        tap = (event.pos[0] - self.offset_x, event.pos[1] - self.offset_y)
                    if event.type == pygame.FINGERDOWN and not is_edge_touch(event, bottom_margin=0.05, top_margin=0.02):
                        self._pressed_pos = (event.x * self.full_w - self.offset_x, event.y * self.full_h - self.offset_y)
                    elif event.type == pygame.MOUSEBUTTONDOWN and not getattr(event, 'touch', False):
                        self._pressed_pos = (event.pos[0] - self.offset_x, event.pos[1] - self.offset_y)
                    if tap and self._handle_btn_tap(tap) == 'quit':
                        running = False
                        break

                if self.screen_state == 'MENU':
                    self._draw_menu()
                elif self.screen_state == 'SETTINGS':
                    self._draw_settings()
                elif self.screen_state == 'PAUSED':
                    self.virtual_screen.blit(self.bg, (0, 0))
                    self.virtual_screen.blit(self.game_screen, (20, 20))
                    self._draw_pause()
                elif self.screen_state == 'GAMEOVER':
                    self.virtual_screen.blit(self.bg, (0, 0))
                    self.virtual_screen.blit(self.game_screen, (20, 20))
                    self._draw_gameover()

                self.screen.blit(self._outer_bg, (0, 0))
                self.screen.blit(self.virtual_screen, (self.offset_x, self.offset_y))
                pygame.display.flip()
                self.clock.tick(60)
                continue

            if self.screen_state == 'GAMEOVER_ANIM':
                for event in pygame.event.get():
                    if self.lifecycle.handle_event(event): continue
                    if event.type == pygame.QUIT:
                        running = False
                        break

                self.virtual_screen.blit(self.bg, (0, 0))
                self.game_screen.blit(self.game_bg, (0, 0))
                self.game.draw(
                    self.game_screen, self.virtual_screen, self.font, self.main_font,
                    self.title_tetris, self.title_score, self.title_record
                )
                # Paint colorful rainbow wave across the grid cells (classic reset animation)
                total_cells = len(self.game.grid)
                if self._anim_idx < total_cells:
                    self._anim_idx = min(total_cells, self._anim_idx + 4)
                else:
                    self._anim_hold += 1

                for i in range(self._anim_idx):
                    pygame.draw.rect(self.game_screen, self._anim_colors[i], self.game.grid[i])

                self.virtual_screen.blit(self.game_screen, (20, 20))
                self._draw_neon_btn("PAUSE", self._pause_rect, bg=(20, 26, 48), border=(0, 215, 255))

                if self._anim_idx >= total_cells and self._anim_hold >= 14:
                    self.screen_state = 'GAMEOVER'

                self.screen.blit(self._outer_bg, (0, 0))
                self.screen.blit(self.virtual_screen, (self.offset_x, self.offset_y))
                pygame.display.flip()
                self.clock.tick(60)
                continue

            # Active gameplay
            inp = self.game.process_input(
                self.lifecycle, pause_rect=self._pause_rect,
                view_size=(self.full_w, self.full_h),
                view_offset=(self.offset_x, self.offset_y),
            )
            if inp == 'pause' or not inp:
                # Top-right PAUSE button or Back key opens Pause menu
                self.screen_state = 'PAUSED'
                self.game.is_tap = False
                self.game.ignored_fingers.clear()
                running = True
                continue

            if self.game.lines_cleared_this_frame > 0:
                self._play_sfx('clear')
            for _ in range(self.game.lines_cleared_this_frame):
                pygame.time.wait(160)

            if not self.game.game_over_flag:
                prev_piece = self.game.current_piece
                self.game.update()
                if self.game.current_piece is not prev_piece and not self.game.game_over_flag:
                    self._play_sfx('drop')
            else:
                self._play_sfx('gameover')
                self.game.set_record()
                self._anim_idx = 0
                self._anim_hold = 0
                self._anim_colors = [
                    (randrange(60, 256), randrange(60, 256), randrange(60, 256))
                    for _ in range(len(self.game.grid))
                ]
                self.screen_state = 'GAMEOVER_ANIM'
                continue

            self.virtual_screen.blit(self.bg, (0, 0))
            self.game_screen.blit(self.game_bg, (0, 0))

            self.game.draw(
                self.game_screen, self.virtual_screen, self.font, self.main_font,
                self.title_tetris, self.title_score, self.title_record
            )
            self.virtual_screen.blit(self.game_screen, (20, 20))

            # Pause button moved to top-right above TETRIS title & next piece
            self._buttons.clear()
            self._draw_neon_btn("PAUSE", self._pause_rect, bg=(20, 26, 48), border=(0, 215, 255))

            self.screen.blit(self._outer_bg, (0, 0))
            self.screen.blit(self.virtual_screen, (self.offset_x, self.offset_y))
            pygame.display.flip()
            self.clock.tick(FPS)

        self.game.set_record()
        self._save_settings()
        self.lifecycle.shutdown()
        pygame.quit()
        sys.exit()


if __name__ == "__main__":
    app = App()
    app.run()
