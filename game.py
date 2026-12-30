import os
from copy import deepcopy
import pygame
from settings import WIDTH, HEIGHT, TILE, SCORES_TABLE
from tetromino import Tetromino
from android_lifecycle import is_back_event, is_edge_touch

class TetrisGame:
    """Manages the board state, scores, rules, and touch gestures."""
    def __init__(self):
        self.field = [[0 for _ in range(WIDTH)] for _ in range(HEIGHT)]
        self.grid = [pygame.Rect(x * TILE, y * TILE, TILE, TILE) for x in range(WIDTH) for y in range(HEIGHT)]
        self.figure_rect = pygame.Rect(0, 0, TILE - 2, TILE - 2)
        
        self.score = 0
        self.lines_cleared_this_frame = 0
        self.record = self.get_record()
        
        self.animation_count = 0
        self.animation_speed = 60
        self.animation_limit = 2000
        
        self.current_piece = Tetromino()
        self.next_piece = Tetromino()
        
        # Touch mechanics variables
        self.touch_start_x = 0
        self.touch_start_y = 0
        self.is_tap = False
        self.ignored_fingers = set()
        
        self.game_over_flag = False

    def get_record(self):
        record_file = os.path.join(os.path.expanduser("~"), ".tetris_record")
        try:
            if os.path.exists(record_file):
                with open(record_file, 'r', encoding='utf-8') as f:
                    return f.readline().strip() or '0'
            elif os.path.exists('record'):
                with open('record', 'r', encoding='utf-8') as f:
                    return f.readline().strip() or '0'
            return '0'
        except Exception:
            return '0'

    def set_record(self):
        rec = max(int(self.record), self.score)
        record_file = os.path.join(os.path.expanduser("~"), ".tetris_record")
        try:
            with open(record_file, 'w', encoding='utf-8') as f:
                f.write(str(rec))
        except Exception:
            try:
                with open('record', 'w', encoding='utf-8') as f:
                    f.write(str(rec))
            except Exception:
                pass
        self.record = str(rec)

    def check_borders(self, blocks):
        for block in blocks:
            if block.x < 0 or block.x > WIDTH - 1:
                return False
            if block.y > HEIGHT - 1 or (block.y >= 0 and self.field[block.y][block.x]):
                return False
        return True

    def process_input(self, lifecycle=None, pause_rect=None, view_size=(750, 940), view_offset=(0, 0)):
        dx, rotate_piece = 0, False
        vw, vh = view_size
        ox, oy = view_offset
        
        for event in pygame.event.get():
            if lifecycle is not None and lifecycle.handle_event(event):
                continue
            if event.type == pygame.QUIT or is_back_event(event):
                self.set_record()
                return False
                
            elif event.type == pygame.FINGERDOWN:
                px = event.x * vw - ox
                py = event.y * vh - oy
                if pause_rect is not None and pause_rect.inflate(22, 22).collidepoint(px, py):
                    self.is_tap = False
                    self.ignored_fingers.add(event.finger_id)
                    return 'pause'
                if is_edge_touch(event, bottom_margin=0.09, top_margin=0.03):
                    self.ignored_fingers.add(event.finger_id)
                    continue
                self.touch_start_x = event.x
                self.touch_start_y = event.y
                self.is_tap = True

            elif event.type == pygame.MOUSEBUTTONUP and not getattr(event, 'touch', False):
                mpos = (event.pos[0] - ox, event.pos[1] - oy)
                if pause_rect is not None and pause_rect.inflate(16, 16).collidepoint(mpos):
                    return 'pause'
                
            elif event.type == pygame.FINGERMOTION:
                if event.finger_id in self.ignored_fingers:
                    continue
                diff_x = event.x - self.touch_start_x
                diff_y = event.y - self.touch_start_y
                
                if abs(diff_x) > 0.07:
                    dx = 1 if diff_x > 0 else -1
                    self.touch_start_x = event.x
                    self.is_tap = False
                    
                if diff_y > 0.07:
                    self.animation_limit = 100
                    self.is_tap = False
                    
            elif event.type == pygame.FINGERUP:
                if event.finger_id in self.ignored_fingers:
                    self.ignored_fingers.discard(event.finger_id)
                    continue
                if self.is_tap:
                    rotate_piece = True
                self.animation_limit = 2000

        # Handle requested horizontal movement
        if dx != 0:
            old_blocks = deepcopy(self.current_piece.blocks)
            self.current_piece.move(dx, 0)
            if not self.check_borders(self.current_piece.blocks):
                self.current_piece.blocks = old_blocks
                
        # Handle requested rotation
        if rotate_piece:
            old_blocks = deepcopy(self.current_piece.blocks)
            self.current_piece.rotate()
            if not self.check_borders(self.current_piece.blocks):
                self.current_piece.blocks = old_blocks
                
        return True

    def update(self):
        if self.game_over_flag:
            return

        # Advance down by tick speed
        self.animation_count += self.animation_speed
        if self.animation_count > self.animation_limit:
            self.animation_count = 0
            old_blocks = deepcopy(self.current_piece.blocks)
            self.current_piece.move(0, 1)
            
            # If hit bottom/grid structure
            if not self.check_borders(self.current_piece.blocks):
                for block in old_blocks:
                    self.field[block.y][block.x] = self.current_piece.color
                
                # Cycle onto next piece
                self.current_piece = self.next_piece
                self.next_piece = Tetromino()
                self.animation_limit = 2000
                
                # Check game over conditions
                for x in range(WIDTH):
                    if self.field[0][x]:
                        self.game_over_flag = True
                        self.set_record()
                        return

        # Check completed lines
        target_line = HEIGHT - 1
        self.lines_cleared_this_frame = 0
        for row in range(HEIGHT - 1, -1, -1):
            count = 0
            for x in range(WIDTH):
                if self.field[row][x]:
                    count += 1
                self.field[target_line][x] = self.field[row][x]
            if count < WIDTH:
                target_line -= 1
            else:
                self.animation_speed += 3
                self.lines_cleared_this_frame += 1
                
        self.score += SCORES_TABLE[self.lines_cleared_this_frame]

    def reset_game(self):
        self.field = [[0 for _ in range(WIDTH)] for _ in range(HEIGHT)]
        self.animation_count, self.animation_speed, self.animation_limit = 0, 60, 2000
        self.score = 0
        self.game_over_flag = False
        self.current_piece = Tetromino()
        self.next_piece = Tetromino()

    def draw(self, game_screen, virtual_screen, font, main_font, title_tetris, title_score, title_record):
        # Draw background grids
        for i_rect in self.grid:
            pygame.draw.rect(game_screen, (40, 40, 40), i_rect, 1)
            
        # Draw current active figure blocks
        for block in self.current_piece.blocks:
            self.figure_rect.x = block.x * TILE
            self.figure_rect.y = block.y * TILE
            pygame.draw.rect(game_screen, self.current_piece.color, self.figure_rect)
            
        # Draw settled field blocks
        for y, row in enumerate(self.field):
            for x, col in enumerate(row):
                if col:
                    self.figure_rect.x, self.figure_rect.y = x * TILE, y * TILE
                    pygame.draw.rect(game_screen, col, self.figure_rect)
                    
        # Draw upcoming figure preview panel (shifted below TETRIS title)
        sidebar_cx = 610
        preview_box = pygame.Rect(496, 224, 228, 178)
        pygame.draw.rect(virtual_screen, (14, 18, 34), preview_box, 0, 12)
        pygame.draw.rect(virtual_screen, (60, 72, 110), preview_box, 2, 12)
        xs = [b.x for b in self.next_piece.blocks]
        ys = [b.y for b in self.next_piece.blocks]
        piece_cx = (min(xs) + max(xs) + 1) * TILE / 2
        piece_cy = (min(ys) + max(ys) + 1) * TILE / 2
        ox = preview_box.centerx - piece_cx
        oy = preview_box.centery - piece_cy
        for block in self.next_piece.blocks:
            self.figure_rect.x = int(block.x * TILE + ox)
            self.figure_rect.y = int(block.y * TILE + oy)
            pygame.draw.rect(virtual_screen, self.next_piece.color, self.figure_rect)
            
        # Draw metadata fonts/titles (PAUSE sits at top-right y=28..94)
        virtual_screen.blit(title_tetris, title_tetris.get_rect(midtop=(sidebar_cx, 116)))
        virtual_screen.blit(title_record, title_record.get_rect(midtop=(sidebar_cx, 540)))
        rec_surf = font.render(self.record, True, pygame.Color('gold'))
        virtual_screen.blit(rec_surf, rec_surf.get_rect(midtop=(sidebar_cx, 600)))
        virtual_screen.blit(title_score, title_score.get_rect(midtop=(sidebar_cx, 700)))
        score_surf = font.render(str(self.score), True, pygame.Color('white'))
        virtual_screen.blit(score_surf, score_surf.get_rect(midtop=(sidebar_cx, 760)))
