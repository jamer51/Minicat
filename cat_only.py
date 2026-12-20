import ctypes, json, math, os, random, sys, time, tkinter as tk
import ctypes.wintypes as wt
from pathlib import Path

if sys.platform == "win32":
    import winreg
    _u32, _k32 = ctypes.windll.user32, ctypes.windll.kernel32
    _LRES, _WP, _LP = ctypes.c_ssize_t, ctypes.c_size_t, ctypes.c_ssize_t
    _WNDPROC = ctypes.WINFUNCTYPE(_LRES, wt.HWND, wt.UINT, _WP, _LP)
    _GLP = _u32.GetWindowLongPtrW if hasattr(_u32, "GetWindowLongPtrW") else _u32.GetWindowLongW
    _SLP = _u32.SetWindowLongPtrW if hasattr(_u32, "SetWindowLongPtrW") else _u32.SetWindowLongW
    _GLP.argtypes, _GLP.restype = [wt.HWND, ctypes.c_int], ctypes.c_ssize_t
    _SLP.argtypes, _SLP.restype = [wt.HWND, ctypes.c_int, ctypes.c_ssize_t], ctypes.c_ssize_t
    _u32.CallWindowProcW.argtypes = [ctypes.c_ssize_t, wt.HWND, wt.UINT, _WP, _LP]
    _u32.CallWindowProcW.restype = _LRES
    _u32.GetAncestor.argtypes, _u32.GetAncestor.restype = [wt.HWND, wt.UINT], wt.HWND
    _u32.GetForegroundWindow.restype = wt.HWND
    _u32.SetForegroundWindow.argtypes, _u32.SetForegroundWindow.restype = [wt.HWND], wt.BOOL
    _u32.SetWindowPos.argtypes = [wt.HWND, wt.HWND, ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_int, wt.UINT]
    _u32.GetClipboardSequenceNumber.restype = wt.DWORD
    _k32.GetTickCount.restype = wt.DWORD

APP = "MiniCat"
REG = r"Software\Microsoft\Windows\CurrentVersion\Run"
CFG = Path(os.getenv("APPDATA", Path.home())) / APP / "settings.json"
TRANS = "#020304"

# Спрайты (20x12)
GRIDS = {
    "walk1": "..........OO.....OO. .........OBPO...OPBO .........OBBBBSBBBBO .........OBBBBBBBBBO .........OBBEBBBEBBO .OO......OBBBWPWBBBO OBBO.OOOOOBBBBBBBBO. .OBOOBBBBSBBBSBBBBO. ..OOBBBBBBBBBBBBBBO. ...OBBBWWWWWWWWBBBO. ...OBBOOOOOOOOOOBBO. ...OWWO........OWWO.".split(),
    "walk2": "..........OO.....OO. .........OBPO...OPBO .........OBBBBSBBBBO .........OBBBBBBBBBO .........OBBEBBBEBBO ..OO.....OBBBWPWBBBO .OBO.OOOOOBBBBBBBBO. ..OOOBBBBSBBBSBBBBO. ..OOBBBBBBBBBBBBBBO. ...OBBBWWWWWWWWBBBO. ...OOOBBOOOOOOBBBOO. .....OWWO....OWWO...".split(),
    "sit": "..........OO.....OO. .........OBPO...OPBO .........OBBBBSBBBBO .........OBBBBBBBBBO .........OBBEBBBEBBO .........OBBBWPWBBBO ..OOO...OOBBBBBBBBO. .OBBBOOBBBBWWWWBBBO. .OBO..OBBBBWWWWBBBO. ..OBOOBBBBBWWWWBBBO. ...OOBBBBBBBBBBBBBO. ....OOOOOOWWOOOWWOO.".split(),
    "sleep": ".................... .................... .................... .................... .................... ......OO...OO....... .....OBPO.OPBO...... ....OBBBBSBBBBOOO... ...OBBBBBBBBBBBBSO.. ..OBBBOOBBOOBBBBBBO. ..OBBBBWWBBBWWWWBO.. ...OOOOOOOOOOOOOO...".split(),
    "drag": "......OO.....OO..... .....OBPO...OPBO.... .....OBBBBSBBBBO.... .....OBBEBBBEBBO.... .....OBBBWPWBBBO.... ......OBBBBBBBBO.... ......OBBWWWWBBO.... ......OBBWWWWBBO.... ......OBBWWWWBBO.... .....OBBBO..OBBBO... .....OWWO....OWWO... ......OO......OO....".split(),
    "groom": "..........OO.....OO. .........OBPO...OPBO .........OBBBBSBBBBO .........OBBBBBBBBBO .........OBBOBBBOBBO .........OBBBWPOWWBO ..OOO...OOBBBBOWWBO. .OBBBOOBBBBWWWWOBBO. .OBO..OBBBBWWWWBBBO. ..OBOOBBBBBWWWWBBBO. ...OOBBBBBBBBBBBBBO. ....OOOOOOWWOOOWWOO.".split(),
    "stretch": ".................... ..OO................ .OBBO............... .OBO..OOOO...OO..OO. ..OOOBBBBBO.OBPOOPBO ...OBBBBSBOOBBBBSBBO ...OBBBBBBBOBBBBOBBO ...OBBBWWWBBBBWPWBBO ...OBBO..OOBBBBBBBBO ...OBBO...OOBBBBBBOO ...OWWO...OWWO.OWWO. ...OOOO...OOOO.OOOO.".split(),
}
COATS = {
    "Рыжик": {"O": "#3B2314", "B": "#F2994A", "S": "#C96A28", "W": "#FFF4E6", "P": "#F5A3B5", "E": "#1E293B"},
    "Чёрный": {"O": "#0A0C10", "B": "#252A34", "S": "#171A21", "W": "#E2E8F0", "P": "#E88DA2", "E": "#FACC15"},
    "Белый": {"O": "#475569", "B": "#F1F5F9", "S": "#CBD5E1", "W": "#FFFFFF", "P": "#F5A3B5", "E": "#38BDF8"},
    "Серый": {"O": "#1F2937", "B": "#94A3B8", "S": "#64748B", "W": "#F1F5F9", "P": "#F5A3B5", "E": "#34D399"},
    "Крем": {"O": "#4A3525", "B": "#EED6B8", "S": "#C69C72", "W": "#FFFDF7", "P": "#F29EA8", "E": "#1E293B"},
}
PET_PHRASES = ("мррр…", "мур!", "ещё чуток", "кайф ♥")
COPY_PHRASES = ("в карман!", "скопировано!", "оп, готово!")
WAKE_PHRASES = ("о, клиент!", "потянушки~", "за работу!")
HOUR_MSGS = {
    9: "удачной смены!",
    10: "с открытием!",
    13: "перерыв на чай?",
    20: "скоро закрытие~",
    22: "всё, закрытие!",
}


class _RECT(ctypes.Structure):
    _fields_ = [("left", wt.LONG), ("top", wt.LONG), ("right", wt.LONG), ("bottom", wt.LONG)]


class _LII(ctypes.Structure):
    _fields_ = [("cbSize", wt.UINT), ("dwTime", wt.DWORD)]


def _work_area(root):
    if sys.platform == "win32":
        try:
            r = _RECT()
            if _u32.SystemParametersInfoW(0x30, 0, ctypes.byref(r), 0) and r.right > r.left and r.bottom > r.top:
                return int(r.left), int(r.top), int(r.right), int(r.bottom)
        except Exception:
            pass
    return 0, 0, root.winfo_screenwidth(), root.winfo_screenheight() - 48


def _idle_sec():
    if sys.platform == "win32":
        try:
            lii = _LII()
            lii.cbSize = ctypes.sizeof(_LII)
            if _u32.GetLastInputInfo(ctypes.byref(lii)):
                return ((_k32.GetTickCount() - lii.dwTime) & 0xFFFFFFFF) / 1000.0
        except Exception:
            pass
    return 0.0


def _clip_seq():
    if sys.platform == "win32":
        try:
            return int(_u32.GetClipboardSequenceNumber())
        except Exception:
            pass
    return 0


def _autostart(on=None):
    if sys.platform != "win32":
        return False
    try:
        if on is None:
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER, REG, 0, winreg.KEY_READ) as k:
                winreg.QueryValueEx(k, APP)
                return True
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, REG, 0, winreg.KEY_SET_VALUE) as k:
            if on:
                cmd = f'"{Path(sys.executable).resolve()}"' if getattr(sys, "frozen", False) else f'"{Path(sys.executable).with_name("pythonw.exe") if Path(sys.executable).with_name("pythonw.exe").exists() else sys.executable}" "{Path(__file__).resolve()}"'
                winreg.SetValueEx(k, APP, 0, winreg.REG_SZ, cmd)
            else:
                try:
                    winreg.DeleteValue(k, APP)
                except FileNotFoundError:
                    pass
    except OSError:
        pass
    return False


def _load_cfg():
    d = {"coat": "Рыжик", "scale": 4, "auto_sleep": True, "walk": True, "react": True}
    try:
        if CFG.exists():
            d.update(json.loads(CFG.read_text("utf-8")))
    except Exception:
        pass
    if d.get("coat") not in COATS:
        d["coat"] = "Рыжик"
    d["scale"] = max(3, min(6, int(d.get("scale", 4))))
    return d


def _save_cfg(cfg):
    try:
        CFG.parent.mkdir(parents=True, exist_ok=True)
        CFG.write_text(json.dumps(cfg, ensure_ascii=False, indent=2), "utf-8")
    except Exception:
        pass


class MiniCat:
    def __init__(self, root):
        self.root, self.cfg, self.running = root, _load_cfg(), True
        self.coat, self.scale = self.cfg["coat"], self.cfg["scale"]
        self.auto_sleep, self.allow_walk = bool(self.cfg["auto_sleep"]), bool(self.cfg["walk"])
        self.react = bool(self.cfg.get("react", True))
        self._hwnd = self._wp_ref = None

        root.title(APP)
        root.overrideredirect(True)
        root.wm_attributes("-topmost", True)
        root.configure(bg=TRANS)
        if sys.platform == "win32":
            root.wm_attributes("-transparentcolor", TRANS)

        self.cv = tk.Canvas(root, bg=TRANS, highlightthickness=0, bd=0, cursor="hand2", takefocus=0)
        self.cv.pack()
        now = time.monotonic()
        self.state = "walk" if self.allow_walk else "idle"
        self.manual_sleep, self.right, self.wf = False, random.choice([True, False]), 0
        self.blink_end, self.next_blink = 0.0, now + 3.5
        self.state_end, self.hop_t0 = now + random.uniform(3.5, 6.5), 0.0
        self.last_pet, self.pet_n = 0.0, 0
        self._hlx, self._hacc, self._hcd = None, 0, 0.0
        self._clip_seq, self._last_hour = _clip_seq(), time.localtime().tm_hour
        self.bubble, self.bubble_end, self.parts = "", 0.0, []
        self.drag, self.moved, self.px, self.py, self.wsx, self.wsy, self.samples = False, 0, 0, 0, 0.0, 0.0, []
        self.x = self.y = self.vx = self.vy = 0.0
        self.last_xy, self.tick_n, self.sprite_key, self.fx_dirty = None, 0, None, False

        self.v_coat = tk.StringVar(value=self.coat)
        self.v_scale = tk.IntVar(value=self.scale)
        self.v_sleep = tk.BooleanVar(value=self.auto_sleep)
        self.v_walk = tk.BooleanVar(value=self.allow_walk)
        self.v_react = tk.BooleanVar(value=self.react)
        self.v_auto = tk.BooleanVar(value=_autostart())

        self._resize()
        lx, rx, gy = self._bounds()
        self.x, self.y = lx + (rx - lx) * 0.72, float(gy)
        self._move(True)
        self._apply_noactivate()
        root.after(200, self._apply_noactivate)

        self.cv.bind("<ButtonPress-1>", self._press)
        self.cv.bind("<B1-Motion>", self._motion)
        self.cv.bind("<ButtonRelease-1>", self._release)
        self.cv.bind("<ButtonRelease-3>", self._menu)
        root.protocol("WM_DELETE_WINDOW", self.quit)
        self._draw_cat(True)
        self._tick()

    def _apply_noactivate(self):
        if sys.platform != "win32":
            return
        try:
            self.root.update_idletasks()
            raw = wt.HWND(self.root.winfo_id())
            hwnd = _u32.GetAncestor(raw, 2) or raw
            self._hwnd = hwnd
            _SLP(hwnd, -20, _GLP(hwnd, -20) | 0x80 | 0x08000000)  # TOOLWINDOW | NOACTIVATE
            _u32.SetWindowPos(hwnd, wt.HWND(-1), 0, 0, 0, 0, 0x0033)
            old_wp = _GLP(hwnd, -4)
            if old_wp and not self._wp_ref:
                def _proc(h, msg, wp, lp):
                    return 3 if msg == 0x0021 else _u32.CallWindowProcW(old_wp, h, msg, wp, lp)
                self._wp_ref = _WNDPROC(_proc)
                _SLP(hwnd, -4, ctypes.cast(self._wp_ref, ctypes.c_void_p).value)
        except Exception:
            pass

    def _resize(self):
        self.w, self.h = max(144, 22 * self.scale + 28), max(112, 12 * self.scale + 44)
        self.cv.config(width=self.w, height=self.h)

    def _oy(self):
        return self.h - 12 * self.scale - 2

    def _bounds(self):
        al, _, ar, ab = _work_area(self.root)
        return al, max(al, ar - self.w), ab - self.h

    def _move(self, force=False):
        xy = (int(round(self.x)), int(round(self.y)))
        if force or xy != self.last_xy:
            self.last_xy = xy
            self.root.geometry(f"{self.w}x{self.h}+{xy[0]}+{xy[1]}")

    def say(self, txt, sec=2.2):
        self.bubble, self.bubble_end, self.fx_dirty = txt, time.monotonic() + sec, True

    def _hearts(self, n=2):
        for _ in range(n):
            self.parts.append({"k": "h", "x": self.w / 2 + random.uniform(-18, 18), "y": self._oy() - 4, "vx": random.uniform(-0.4, 0.4), "vy": random.uniform(-1.3, -0.7), "l": 1.0})
        self.fx_dirty = True

    def pet(self):
        now = time.monotonic()
        if self.state == "sleep":
            self.manual_sleep, self.state, self.state_end = False, "stretch", now + 1.5
            self.say("потянушки~", 1.8)
        self.pet_n = self.pet_n + 1 if now - self.last_pet < 2.2 else 1
        self.last_pet, self.hop_t0 = now, now
        self._hearts(4 if self.pet_n >= 3 else 2)
        if self.pet_n >= 3:
            self.say(random.choice(PET_PHRASES), 2.0)

    def toggle_sleep(self):
        self.manual_sleep = not self.manual_sleep
        self.state = "sleep" if self.manual_sleep else "stretch"
        self.state_end = time.monotonic() + 1.6
        self.say("бай-бай…" if self.manual_sleep else "доброе утро!", 1.8)

    def _set_coat(self, name):
        self.coat = self.cfg["coat"] = name
        _save_cfg(self.cfg)
        self.sprite_key = None
        self._draw_cat(True)

    def _set_scale(self, sc):
        self.scale = self.cfg["scale"] = max(3, min(6, int(sc)))
        _save_cfg(self.cfg)
        self._resize()
        lx, rx, gy = self._bounds()
        self.x, self.y = max(float(lx), min(float(rx), self.x)), float(gy)
        self._move(True)
        self.sprite_key, self.fx_dirty = None, True
        self._draw_cat(True)

    def _press(self, e):
        self.drag, self.moved, self.px, self.py, self.wsx, self.wsy = True, 0, int(e.x_root), int(e.y_root), self.x, self.y
        self.samples = [(time.monotonic(), float(e.x_root), float(e.y_root))]

    def _motion(self, e):
        if not self.drag:
            return
        dx, dy = int(e.x_root) - self.px, int(e.y_root) - self.py
        self.moved = max(self.moved, abs(dx) + abs(dy))
        if self.moved > 5:
            self.state, self.x, self.y = "drag", self.wsx + dx, self.wsy + dy
            self._move()
            self.samples = (self.samples + [(time.monotonic(), float(e.x_root), float(e.y_root))])[-20:]

    def _release(self, _e):
        if not self.drag:
            return
        self.drag = False
        if self.moved <= 5:
            self.pet()
            return
        now = time.monotonic()
        rec = [s for s in self.samples if now - s[0] <= 0.16]
        if len(rec) >= 2:
            dt = max(0.016, rec[-1][0] - rec[0][0])
            self.vx = max(-15.0, min(15.0, (rec[-1][1] - rec[0][1]) / dt * 0.022))
            self.vy = max(-12.0, min(9.0, (rec[-1][2] - rec[0][2]) / dt * 0.018))
        else:
            self.vx = self.vy = 0.0
        self.state = "fall"

    def _menu(self, e):
        kw = dict(tearoff=0, bg="#141925", fg="#F1F5F9", activebackground="#1C2434", activeforeground="#5EEAD4", relief="flat", bd=1)
        m = tk.Menu(self.root, font=("Segoe UI", 9), **kw)
        m.add_command(label="Погладить", command=self.pet)
        m.add_command(label="Разбудить" if self.state == "sleep" else "Спать", command=self.toggle_sleep)
        m.add_separator()
        cm = tk.Menu(m, **kw)
        for n in COATS:
            cm.add_radiobutton(label=n, variable=self.v_coat, value=n, command=lambda x=n: self._set_coat(x), selectcolor="#5EEAD4")
        m.add_cascade(label="Окрас", menu=cm)
        sm = tk.Menu(m, **kw)
        for sc in (3, 4, 5, 6):
            sm.add_radiobutton(label=f"{sc}×", variable=self.v_scale, value=sc, command=lambda v=sc: self._set_scale(v), selectcolor="#5EEAD4")
        m.add_cascade(label="Размер", menu=sm)
        m.add_checkbutton(label="Гулять самому", variable=self.v_walk, selectcolor="#5EEAD4", command=self._save_flags)
        m.add_checkbutton(label="Авто-сон", variable=self.v_sleep, selectcolor="#5EEAD4", command=self._save_flags)
        m.add_checkbutton(label="Реакции", variable=self.v_react, selectcolor="#5EEAD4", command=self._save_flags)
        if sys.platform == "win32":
            m.add_checkbutton(label="Автозапуск с Windows", variable=self.v_auto, selectcolor="#5EEAD4", command=lambda: _autostart(bool(self.v_auto.get())))
        m.add_separator()
        m.add_command(label="Выход", command=self.quit)
        prev_fg = _u32.GetForegroundWindow() if sys.platform == "win32" else None
        try:
            m.tk_popup(e.x_root, e.y_root)
        finally:
            m.grab_release()
            if sys.platform == "win32" and prev_fg and prev_fg != self._hwnd:
                try:
                    _u32.SetForegroundWindow(prev_fg)
                except Exception:
                    pass

    def _save_flags(self):
        self.allow_walk = self.cfg["walk"] = bool(self.v_walk.get())
        self.auto_sleep = self.cfg["auto_sleep"] = bool(self.v_sleep.get())
        self.react = self.cfg["react"] = bool(self.v_react.get())
        if not self.allow_walk and self.state == "walk":
            self.state, self.state_end = "idle", time.monotonic() + 4.0
        _save_cfg(self.cfg)

    def quit(self):
        self.running = False
        try:
            self.root.destroy()
        except Exception:
            pass

    def _tick(self):
        if not self.running:
            return
        now, self.tick_n = time.monotonic(), self.tick_n + 1
        lx, rx, gy = self._bounds()
        if now >= self.next_blink and self.state in ("idle", "walk"):
            self.blink_end, self.next_blink = now + 0.16, now + random.uniform(3.2, 6.4)
        sleep = self.manual_sleep or (self.auto_sleep and _idle_sec() > 90.0)

        # Реакции без потери фокуса: буфер обмена, смена часа, поглаживание мышкой
        if self.react:
            if self.tick_n % 10 == 0:
                seq = _clip_seq()
                if seq and seq != self._clip_seq:
                    self._clip_seq = seq
                    if self.state != "drag" and not self.manual_sleep:
                        if self.state == "sleep":
                            self.state, self.state_end = "stretch", now + 1.5
                        self.hop_t0 = now
                        self._hearts(1)
                        self.say(random.choice(COPY_PHRASES), 1.8)
            if self.tick_n % 300 == 0:
                hr = time.localtime().tm_hour
                if hr != self._last_hour:
                    self._last_hour = hr
                    if self.state not in ("sleep", "drag"):
                        self.say(HOUR_MSGS.get(hr, "разомни спину!"), 3.2)
            if not self.drag:
                cx, cy = self.root.winfo_pointerxy()
                if self.state == "idle" and not sleep and abs(cx - (self.x + self.w / 2)) < 320 and abs(cy - (self.y + self.h / 2)) < 250:
                    self.right = cx >= self.x + self.w / 2
                if self.x + 6 <= cx <= self.x + self.w - 6 and self.y + self._oy() <= cy <= self.y + self.h:
                    if self._hlx is not None and abs(cx - self._hlx) >= 3:
                        self._hacc += abs(cx - self._hlx)
                    self._hlx = cx
                    if self._hacc >= 22 * self.scale and now >= self._hcd:
                        self._hacc, self._hcd = 0, now + 1.8
                        self.pet()
                else:
                    self._hlx, self._hacc = None, 0

        if self.state == "fall":
            self.vy += 0.95
            self.x += self.vx
            self.y += self.vy
            self.vx *= 0.985
            if self.x <= lx:
                self.x, self.vx, self.right = float(lx), abs(self.vx) * 0.65, True
            elif self.x >= rx:
                self.x, self.vx, self.right = float(rx), -abs(self.vx) * 0.65, False
            if self.y >= gy:
                self.y = float(gy)
                if self.vy > 5.0:
                    self.vy *= -0.24
                else:
                    self.vx = self.vy = 0.0
                    self.state, self.state_end = ("sleep" if sleep else "idle"), now + random.uniform(2.5, 4.5)
            self._move()
        elif self.state != "drag" and sleep:
            self.state = "sleep"
            if abs(self.y - gy) > 0.5:
                self.y = float(gy)
                self._move()
            if self.tick_n % 34 == 0:
                self.parts.append({"k": "z", "x": self.w / 2 + (8 if self.right else -12), "y": self._oy() + 2 * self.scale - 4, "vx": random.uniform(0.15, 0.35), "vy": -0.55, "l": 1.0})
                self.fx_dirty = True
        elif self.state != "drag":
            if self.state == "sleep":
                self.state, self.state_end, self.hop_t0 = "stretch", now + 1.6, now
                self.say(random.choice(WAKE_PHRASES), 2.0)
            else:
                if now >= self.state_end:
                    if self.state == "idle":
                        r = random.random()
                        if self.allow_walk and r < 0.60:
                            self.state, self.right = "walk", (True if self.x <= lx + 40 else False if self.x >= rx - 40 else random.choice([True, False]))
                            self.state_end = now + random.uniform(3.5, 7.5)
                        else:
                            self.state = "groom" if r < 0.82 else "stretch"
                            self.state_end = now + random.uniform(1.8, 3.2)
                    else:
                        self.state, self.state_end = "idle", now + random.uniform(3.0, 6.5)
                if self.state == "walk":
                    self.x += 1.35 if self.right else -1.35
                    if self.x <= lx:
                        self.x, self.right = float(lx), True
                    elif self.x >= rx:
                        self.x, self.right = float(rx), False
                    if self.tick_n % 8 == 0:
                        self.wf = 1 - self.wf
                    self.y = float(gy)
                    self._move()

        if self.parts:
            self.parts = [{**p, "x": p["x"] + p["vx"], "y": p["y"] + p["vy"], "l": p["l"] - 0.028} for p in self.parts if p["l"] > 0.028]
            self.fx_dirty = True
        if self.bubble and now > self.bubble_end:
            self.bubble, self.fx_dirty = "", True
        self._draw_cat()
        if self.fx_dirty:
            self._draw_fx()
        self.root.after(33, self._tick)

    def _draw_cat(self, force=False):
        now = time.monotonic()
        gname = ("walk1" if self.wf == 0 else "walk2") if self.state == "walk" else self.state if self.state in GRIDS else "sit"
        hop = -int(math.sin((now - self.hop_t0) / 0.34 * math.pi) * 10) if self.hop_t0 and now - self.hop_t0 < 0.34 else 0
        if self.hop_t0 and now - self.hop_t0 >= 0.34:
            self.hop_t0 = 0.0
        blink, flip = now < self.blink_end, (not self.right and self.state != "drag")
        key = (gname, flip, self.coat, self.scale, blink, hop)
        if not force and key == self.sprite_key:
            return
        self.sprite_key = key
        c, col, s = self.cv, COATS[self.coat], self.scale
        c.delete("cat")
        ox, oy = (self.w - 20 * s) // 2, self._oy() + hop
        for ry, row in enumerate(GRIDS[gname]):
            for cx, ch in enumerate(row[::-1] if flip else row):
                if ch != ".":
                    c.create_rectangle(ox + cx * s, oy + ry * s, ox + (cx + 1) * s, oy + (ry + 1) * s, fill=col["O"] if ch == "E" and blink else col[ch], outline="", tags="cat")
        c.tag_raise("fx")

    def _draw_fx(self):
        c, self.fx_dirty = self.cv, False
        c.delete("fx")
        for p in self.parts:
            c.create_text(p["x"], p["y"], text="♥" if p["k"] == "h" else "z", fill="#FB7185" if p["k"] == "h" else "#818CF8", font=("Segoe UI", 9, "bold") if p["k"] == "h" else ("Consolas", 8, "bold"), tags="fx")
        if self.bubble:
            tid = c.create_text(self.w / 2, max(13, self._oy() - 15), text=self.bubble, fill="#5EEAD4", font=("Segoe UI", 8, "bold"), tags="fx")
            bb = c.bbox(tid)
            if bb:
                x0, y0, x1, y1 = bb[0] - 6, bb[1] - 3, bb[2] + 6, bb[3] + 3
                dx = (2 - x0) if x0 < 2 else ((self.w - 2) - x1) if x1 > self.w - 2 else 0
                if dx:
                    c.move(tid, dx, 0)
                    x0 += dx
                    x1 += dx
                c.tag_lower(c.create_rectangle(x0, y0, x1, y1, fill="#141925", outline="#263147", width=1, tags="fx"), tid)
                
                
def main():
    if sys.platform == "win32":
        try:
            ctypes.windll.user32.SetProcessDPIAware()
        except Exception:
            pass
        _mtx = ctypes.windll.kernel32.CreateMutexW(None, False, "MiniCat_SingleInstance")
        if ctypes.windll.kernel32.GetLastError() == 183:
            return
    root = tk.Tk()
    MiniCat(root)
    root.mainloop()
if __name__ == "__main__":
    main()
