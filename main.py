import math
import random
from pygame import Rect  
WIDTH = 640
HEIGHT = 480
TITLE = "RogueLite Tutor Test"

GRID = 16
GRID_W = WIDTH // GRID
GRID_H = HEIGHT // GRID
MOVE_SPEED = 6.0          
ANIM_FPS = 8.0

GROUND_ROWS = max(6, GRID_H // 3)
GROUND_START_ROW = GRID_H - GROUND_ROWS
PLAY_ROW = max(GROUND_START_ROW - 1, 0)

STATE_MENU = "menu"
STATE_PLAY = "play"
STATE_GAMEOVER = "gameover"
STATE_WIN = "win"

audio_enabled = {"music": True, "sfx": True}

class DirectedAnimator:
    def __init__(self, frames_by_state_dir, fps=ANIM_FPS):
        self.frames = frames_by_state_dir
        self.state = "idle"
        self.index = 0.0
        self.fps = fps

    def set_state(self, name):
        if name != self.state:
            self.state = name
            self.index = 0.0

    def update(self, dt):
        base = self.frames.get(self.state, {}).get("right", ["entities/player/idle/00"])
        n = max(1, len(base))
        self.index = (self.index + self.fps * dt) % n

    def image(self, facing):
        options = self.frames.get(self.state, {})
        seq = options.get(facing) or options.get("right") or ["entities/player/idle/00"]
        return seq[int(self.index) % len(seq)]

class Character:
    def __init__(self, col, row, frames_by_state_dir):
        self.col = col
        self.row = row
        self.x = col * GRID + GRID // 2
        self.y = row * GRID + GRID // 2
        self.dest_x = float(self.x)
        self.dest_y = float(self.y)
        self.anim = DirectedAnimator(frames_by_state_dir)
        self.radius = GRID // 2 - 2
        self.facing = "right"

    def is_moving(self):
        return abs(self.x - self.dest_x) > 0.1 or abs(self.y - self.dest_y) > 0.1

    def set_dest_cell(self, col, row):
        self.col = max(0, min(GRID_W - 1, col))
        self.row = max(0, min(GRID_H - 1, row))
        self.dest_x = self.col * GRID + GRID // 2
        self.dest_y = self.row * GRID + GRID // 2

    def update(self, dt):
        self.anim.set_state("walk" if self.is_moving() else "idle")
        self.anim.update(dt)

        dx = self.dest_x - self.x
        dy = self.dest_y - self.y
        dist = math.hypot(dx, dy)
        if dist > 0:
            step = MOVE_SPEED * GRID * dt
            if step >= dist:
                self.x, self.y = self.dest_x, self.dest_y
            else:
                self.x += dx / dist * step
                self.y += dy / dist * step

    def rect(self):
        r = self.radius
        return Rect(int(self.x - r), int(self.y - r), r * 2, r * 2)

class Player(Character):
    GRAVITY = 1200.0
    JUMP_V0 = -320.0

    def __init__(self, col, row, frames_by_state_dir):
        super().__init__(col, row, frames_by_state_dir)
        self.y_base = self.y
        self.y_offset = 0.0
        self.vy = 0.0

    def is_moving(self):
        return abs(self.x - self.dest_x) > 0.1

    def is_airborne(self):
        return self.y_offset < -0.01 or self.vy != 0.0

    def jump(self):
        if not self.is_airborne():
            self.vy = self.JUMP_V0

    def update(self, dt):
        self.anim.set_state("walk" if self.is_moving() else "idle")
        self.anim.update(dt)

        if self.vy != 0.0 or self.y_offset != 0.0:
            self.vy += self.GRAVITY * dt
            self.y_offset += self.vy * dt
            if self.y_offset >= 0.0:
                self.y_offset = 0.0
                self.vy = 0.0
        self.y = self.y_base + self.y_offset

        dx = self.dest_x - self.x
        adx = abs(dx)
        if adx > 0.0:
            step = MOVE_SPEED * GRID * dt
            self.x += step if dx > 0 else -step
            if abs(self.dest_x - self.x) < step:
                self.x = self.dest_x

class Enemy(Character):
    def __init__(self, col, frames_by_state_dir, patrol_rect_cells):
        super().__init__(col, PLAY_ROW, frames_by_state_dir)
        self.patrol = patrol_rect_cells
        self.dir = random.choice([-1, 1])
        self.facing = "left" if self.dir < 0 else "right"
        self._pick_next_cell()

    def _pick_next_cell(self):
        pc, pr, pw, ph = self.patrol
        self.row = pr
        next_c = self.col + self.dir
        if next_c < pc or next_c >= pc + pw:
            self.dir *= -1
            self.facing = "left" if self.dir < 0 else "right"
            next_c = self.col + self.dir
        self.set_dest_cell(next_c, self.row)

    def update(self, dt):
        super().update(dt)
        if self.row != PLAY_ROW or abs(self.dest_y - (PLAY_ROW * GRID + GRID // 2)) > 0.1:
            self.set_dest_cell(self.col, PLAY_ROW)
        if not self.is_moving():
            self._pick_next_cell()

def _verify_and_keep(names):
    ok = []
    for n in names:
        try:
            images.load(n) 
            ok.append(n)
        except KeyError:
            pass
    return ok

p_idle_r = _verify_and_keep([f"entities/player/idle/{i:02d}" for i in range(0, 22)])
p_idle_l = _verify_and_keep([f"entities/player/idle_left/{i:02d}" for i in range(0, 22)])
p_run_r  = _verify_and_keep([f"entities/player/run/{i}"       for i in range(0, 8)])
p_run_l  = _verify_and_keep([f"entities/player/run_left/{i}"  for i in range(0, 8)])

e_idle_r = _verify_and_keep([f"entities/enemy/idle/{i:02d}" for i in range(0, 16)])
e_idle_l = _verify_and_keep([f"entities/enemy/idle_left/{i:02d}" for i in range(0, 16)])
e_run_r  = _verify_and_keep([f"entities/enemy/run/{i}"      for i in range(0, 8)])
e_run_l  = _verify_and_keep([f"entities/enemy/run_left/{i}" for i in range(0, 8)])

hero_frames = {
    "idle": {"right": p_idle_r or ["entities/player/idle/00"],
             "left":  p_idle_l or p_idle_r},
    "walk": {"right": p_run_r  or ["entities/player/run/0"],
             "left":  p_run_l  or p_run_r},
}
slime_frames = {
    "idle": {"right": e_idle_r or ["entities/enemy/idle/00"],
             "left":  e_idle_l or e_idle_r},
    "walk": {"right": e_run_r  or ["entities/enemy/run/0"],
             "left":  e_run_l  or e_run_r},
}

FLOOR_TOP_TILE  = "tiles/grass/0"
FLOOR_FILL_TILE = "tiles/grass/1"
BACKGROUND_NAME = "background"

state = STATE_MENU
hero = None
enemies = []

btn_start = Rect(WIDTH // 2 - 80, 90, 160, 40)
btn_audio = Rect(WIDTH // 2 - 80, 140, 160, 40)
btn_quit  = Rect(WIDTH // 2 - 80, 190, 160, 40)
btn_restart = Rect(WIDTH // 2 - 90, HEIGHT // 2 + 20, 180, 42)
btn_menu    = Rect(WIDTH // 2 - 90, HEIGHT // 2 + 70, 180, 42)

def create_world():
    global hero, enemies
    hero = Player(3, PLAY_ROW, hero_frames)
    patrol1 = Rect(6,  PLAY_ROW, min(10, GRID_W - 6), 1)
    patrol2 = Rect(18, PLAY_ROW, min(6,  GRID_W - 18), 1)
    enemies = [
        Enemy(patrol1.left + 2, slime_frames, patrol1),
        Enemy(patrol2.left + 1, slime_frames, patrol2),
    ]

_sound_cache = {}

def _resolve_sound(name):
    s = _sound_cache.get(name)
    if s is not None:
        return s
    try:
        s = getattr(sounds, name)
        _sound_cache[name] = s
        return s
    except Exception:
        pass
    try:
        s = sounds.load(name)
        _sound_cache[name] = s
        return s
    except Exception:
        return None

def _play_click_tone():
    try:
        from pgzero import tone as _tone
        try:
            _tone.play("C6", 0.06); return True
        except Exception:
            pass
        try:
            beep = _tone.create("C6", 0.06); beep.play(); return True
        except Exception:
            pass
        try:
            beep = _tone.create(2000, 0.06); beep.play(); return True
        except Exception:
            pass
    except Exception:
        pass
    return False

def _safe_play_click(force=False):
    if not force and not audio_enabled["sfx"]:
        return
    click = _resolve_sound("click")
    if click:
        dur = 0.0
        try:
            dur = float(click.get_length())
        except Exception:
            pass
        if dur > 0.0:
            try:
                target = 0.18
                loops = max(0, int(math.ceil(target / dur)) - 1)
                try: click.play(loops)
                except TypeError: click.play(loops=loops)
                return
            except Exception:
                try: click.play(); return
                except Exception: pass
    _play_click_tone()

def _safe_play_gameover():
    if not audio_enabled["sfx"]:
        return
    snd = _resolve_sound("game-over") or _resolve_sound("game_over")
    if snd:
        try: snd.play()
        except Exception: pass

def _safe_play_win():
    if not audio_enabled["sfx"]:
        return
    snd = _resolve_sound("game-won") or _resolve_sound("game_won")
    if snd:
        try: snd.play()
        except Exception: pass

def _start_theme():
    if not audio_enabled["music"]:
        return
    try:
        music.play("theme")  
        music.set_volume(0.5)
    except Exception:
        pass

def _stop_theme():
    try:
        music.stop()
    except Exception:
        pass

def trigger_game_over():
    global state
    state = STATE_GAMEOVER
    _stop_theme()       
    _safe_play_gameover()

def trigger_win():
    global state
    state = STATE_WIN
    _stop_theme()      
    _safe_play_win()

def update(dt):
    global state
    if state == STATE_MENU:
        return

    if state in (STATE_GAMEOVER, STATE_WIN):
        if hero:
            hero.anim.set_state("idle")
            hero.anim.update(dt)
        for e in enemies:
            e.anim.set_state("idle")
            e.anim.update(dt)
        return

    move_c = (-1 if (keyboard.left or keyboard.a) else
               1 if (keyboard.right or keyboard.d) else 0)

    if hero.row != PLAY_ROW:
        hero.set_dest_cell(hero.col, PLAY_ROW)

    if (move_c != 0) and not hero.is_moving():
        hero.facing = "left" if move_c < 0 else "right"
        hero.set_dest_cell(hero.col + move_c, PLAY_ROW)

    hero.update(dt)
    for e in enemies:
        e.update(dt)

    if hero.x >= WIDTH - GRID // 2 - 0.1:
        trigger_win()
        return

    if not hero.is_airborne():
        for e in enemies:
            if hero.rect().colliderect(e.rect()):
                trigger_game_over()
                break

def draw():
    screen.clear()
    if state == STATE_MENU:
        _draw_menu()
    else:
        _draw_world()
        if state == STATE_PLAY:
            _draw_hud()
        elif state == STATE_GAMEOVER:
            _draw_game_over()
        elif state == STATE_WIN:
            _draw_win()

def on_key_down(key):
    if state == STATE_PLAY:
        if key == keys.UP:    
            hero.jump()

def _draw_background_single(name):
    try:
        surf = images.load(name)
        if surf.get_width() == WIDTH and surf.get_height() == HEIGHT:
            screen.blit(name, (0, 0))
        else:
            x = (WIDTH - surf.get_width()) // 2
            y = (HEIGHT - surf.get_height()) // 2
            screen.blit(name, (x, y))
    except Exception:
        pass

def _draw_world():
    _draw_background_single(BACKGROUND_NAME)
    for c in range(GRID_W):
        screen.blit(FLOOR_TOP_TILE, (c * GRID, GROUND_START_ROW * GRID))
        for r in range(GROUND_START_ROW + 1, GRID_H):
            screen.blit(FLOOR_FILL_TILE, (c * GRID, r * GRID))
    for e in enemies:
        img = e.anim.image(e.facing)
        screen.blit(img, (e.x - GRID // 2, e.y - GRID // 2))
    if hero:
        screen.blit(hero.anim.image(hero.facing), (hero.x - GRID // 2, hero.y - GRID // 2))

def _draw_hud():
    screen.draw.text("←/→ ou A/D para mover — ↑ para pular",
                     center=(WIDTH // 2, 12), fontsize=16, color="white")

def _draw_menu():
    screen.draw.text(TITLE, center=(WIDTH // 2, 32), fontsize=28, color="white")
    for rect, label in [
        (btn_start, "Start Game"),
        (btn_audio, f"Audio: {'ON' if (audio_enabled['music'] or audio_enabled['sfx']) else 'OFF'}"),
        (btn_quit,  "Exit"),
    ]:
        _draw_button(rect, label)

def _draw_game_over():
    screen.draw.filled_rect(Rect(0, 0, WIDTH, HEIGHT), (0, 0, 0))
    screen.draw.text("GAME OVER", center=(WIDTH // 2, HEIGHT // 2 - 20),
                     fontsize=48, color="white")
    _draw_button(btn_restart, "Reiniciar")
    _draw_button(btn_menu, "Menu")

def _draw_win():
    screen.draw.filled_rect(Rect(0, 0, WIDTH, HEIGHT), (0, 40, 0))
    screen.draw.text("CONGRATULATIONS!", center=(WIDTH // 2, HEIGHT // 2 - 20),
                     fontsize=42, color="white")
    _draw_button(btn_restart, "Reiniciar")
    _draw_button(btn_menu, "Menu")

def _draw_button(rect, label):
    screen.draw.filled_rect(rect, (30, 30, 30))
    screen.draw.rect(rect, (200, 200, 200))
    screen.draw.text(label, center=(rect.centerx, rect.centery), fontsize=18, color="white")

def on_mouse_down(pos, button):
    global state
    if button != mouse.LEFT:
        return

    if state == STATE_MENU:
        if btn_start.collidepoint(pos):
            _safe_play_click()
            create_world()
            state = STATE_PLAY
            _start_theme()  
        elif btn_audio.collidepoint(pos):
            _safe_play_click(force=True)
            enabled = not (audio_enabled["music"] or audio_enabled["sfx"])
            audio_enabled["music"] = enabled
            audio_enabled["sfx"] = enabled
            if audio_enabled["music"] and state == STATE_PLAY:
                _start_theme()
            else:
                _stop_theme()
        elif btn_quit.collidepoint(pos):
            _safe_play_click()
            _stop_theme()
            raise SystemExit

    elif state in (STATE_GAMEOVER, STATE_WIN):
        if btn_restart.collidepoint(pos):
            _safe_play_click()
            create_world()
            state = STATE_PLAY
            _start_theme()  
        elif btn_menu.collidepoint(pos):
            _safe_play_click()
            state = STATE_MENU
            _stop_theme()  
