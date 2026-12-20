import ctypes, datetime, json, math, os, random, sys, time, tkinter as tk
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
DATA_DIR = Path(os.getenv("APPDATA", Path.home())) / APP
CFG = DATA_DIR / "settings.json"
BRK_FILE = DATA_DIR / "breaks.json"
LOG_TXT = DATA_DIR / "breaks_log.txt"
TRANS = "#020304"

BRK_MAX, BRK_PREP, BRK_LEN, BRK_CD, RESET_HR = 4, 120, 900, 3600, 9

WORK_START, WORK_END = 10, 21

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
HOUR_MSGS = {9: "удачной смены!", 10: "с открытием!", 13: "перерыв на чай?", 20: "скоро закрытие~", 21: "всё, закрытие!"}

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


def _restore_fg(hwnd, self_hwnd=None):
    if sys.platform == "win32" and hwnd and hwnd != self_hwnd:
        try:
            _u32.SetForegroundWindow(hwnd)
        except Exception:
            pass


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
                pyw = Path(sys.executable).with_name("pythonw.exe")
                cmd = f'"{Path(sys.executable).resolve()}"' if getattr(sys, "frozen", False) else f'"{pyw if pyw.exists() else sys.executable}" "{Path(__file__).resolve()}"'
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
        DATA_DIR.mkdir(parents=True, exist_ok=True)
        CFG.write_text(json.dumps(cfg, ensure_ascii=False, indent=2), "utf-8")
    except Exception:
        pass


def _shift_day(ts=None):
    lt = time.localtime((time.time() if ts is None else ts) - RESET_HR * 3600)
    return f"{lt.tm_year:04d}-{lt.tm_mon:02d}-{lt.tm_mday:02d}"


def _prev_day(day):
    y, mo, d = map(int, day.split("-"))
    dt = datetime.date(y, mo, d) - datetime.timedelta(days=1)
    return f"{dt.year:04d}-{dt.month:02d}-{dt.day:02d}"


def _fmt_hm(ts):
    lt = time.localtime(ts)
    return f"{lt.tm_hour:02d}:{lt.tm_min:02d}"


def _fmt_date(day):
    p = day.split("-")
    return f"{p[2]}.{p[1]}.{p[0]}" if len(p) == 3 else day


def _day_start_ts(day, h, m):
    y, mo, d = map(int, day.split("-"))
    dt = datetime.date(y, mo, d) + datetime.timedelta(days=1 if h < RESET_HR else 0)
    return int(time.mktime((dt.year, dt.month, dt.day, h, m, 0, 0, 0, -1)))


def _load_breaks():
    try:
        if BRK_FILE.exists():
            raw = json.loads(BRK_FILE.read_text("utf-8"))
            if isinstance(raw, dict):
                out = {}
                for k, v in raw.items():
                    if isinstance(k, str) and isinstance(v, list):
                        clean = [{"s": int(x["s"]), "e": int(x["e"]), "m": bool(x.get("m", False))} for x in v if isinstance(x, dict) and "s" in x and "e" in x]
                        if clean:
                            out[k] = sorted(clean, key=lambda x: x["s"])
                return out
    except Exception:
        pass
    return {}


def _save_breaks(data):
    try:
        DATA_DIR.mkdir(parents=True, exist_ok=True)
        BRK_FILE.write_text(json.dumps(data, ensure_ascii=False, indent=2), "utf-8")
        lines = []
        for day in sorted(data.keys(), reverse=True):
            items = sorted(data[day], key=lambda x: x["s"])
            if not items:
                continue
            mins = sum(max(0, x["e"] - x["s"]) for x in items) // 60
            lines.append(f"=== {_fmt_date(day)} ({len(items)}/{BRK_MAX}, {mins} мин) ===")
            for i, it in enumerate(items, 1):
                lines.append(f"  {i}. {_fmt_hm(it['s'])}–{_fmt_hm(it['e'])} ({'вручную' if it.get('m') else 'таймер'})")
            lines.append("")
        LOG_TXT.write_text("\n".join(lines), "utf-8")
    except Exception:
        pass


class MiniCat:
    def __init__(self, root):
        self.root, self.cfg, self.running = root, _load_cfg(), True
        self.breaks = _load_breaks()
        self.coat, self.scale = self.cfg["coat"], self.cfg["scale"]
        self.auto_sleep, self.allow_walk = bool(self.cfg["auto_sleep"]), bool(self.cfg["walk"])
        self.react = bool(self.cfg.get("react", True))
        self._hwnd = self._wp_ref = self._add_win = self._log_win = self._log_refresh = None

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
        self.bubble, self.bubble_end, self.bubble_col, self.parts = "", 0.0, "#5EEAD4", []
        self._brk_badge, self._brk_col, self._brk_phase = "", "#5EEAD4", None
        act = self._active_break(time.time())
        if act:
            self._brk_phase = "prep" if time.time() < act[1]["s"] else "active"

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
        self._sync_break(now)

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
            _SLP(hwnd, -20, _GLP(hwnd, -20) | 0x80 | 0x08000000)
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
        self.w, self.h = max(172, 22 * self.scale + 40), max(116, 12 * self.scale + 44)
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

    def say(self, txt, sec=2.2, col="#5EEAD4"):
        self.bubble, self.bubble_end, self.bubble_col, self.fx_dirty = txt, time.monotonic() + sec, col, True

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

    # ---------- Перерывы ----------
    def _day_items(self, day):
        return sorted(self.breaks.get(day, []), key=lambda x: x["s"])

    def _active_break(self, now_t):
        today = _shift_day(now_t)
        for day in (today, _prev_day(today)):
            for it in self._day_items(day):
                if it["e"] > now_t:
                    return day, it
        return None

    def _can_take(self, now_t):
        if self._active_break(now_t):
            return False, "уже запущен"
        s = int(now_t) + BRK_PREP
        day = _shift_day(s)
        items = self._day_items(day)
        if len(items) >= BRK_MAX:
            return False, f"лимит {BRK_MAX}/{BRK_MAX}"
        if s < _day_start_ts(day, WORK_START + 1, 0):
            return False, f"с {WORK_START + 1}:00"
        if s + BRK_LEN > _day_start_ts(day, WORK_END - 1, 0):
            return False, f"до {WORK_END - 1}:00"
        if items:
            wait = int(items[-1]["e"] + BRK_CD - now_t)
            if wait > 0:
                return False, f"через {(wait + 59) // 60} мин"
        return True, ""

    def _take_break(self):
        now_t = time.time()
        ok, why = self._can_take(now_t)
        if not ok:
            self.say(f"нельзя: {why}", 2.8, "#FB7185")
            return
        s = int(now_t) + BRK_PREP
        e = s + BRK_LEN
        day = _shift_day(s)
        self.breaks.setdefault(day, []).append({"s": s, "e": e, "m": False})
        self.breaks[day].sort(key=lambda x: x["s"])
        _save_breaks(self.breaks)
        self._brk_phase = "prep"
        self.manual_sleep = False
        self.hop_t0 = time.monotonic()
        self.say(f"старт {_fmt_hm(s)}, до {_fmt_hm(e)}", 3.6, "#FBBF24")
        self._sync_break(time.monotonic())
        if self._log_refresh:
            self._log_refresh()

    def _stop_break(self):
        now_t = time.time()
        act = self._active_break(now_t)
        if not act:
            return
        day, it = act
        if now_t < it["s"]:
            self.breaks[day] = [x for x in self.breaks.get(day, []) if x is not it]
            if not self.breaks[day]:
                self.breaks.pop(day, None)
            msg = "перерыв отменён"
        else:
            it["e"] = int(now_t)
            msg = "перерыв завершён"
        _save_breaks(self.breaks)
        self._brk_phase, self._brk_badge, self.fx_dirty = None, "", True
        self.say(msg, 2.6, "#5EEAD4")
        if self._log_refresh:
            self._log_refresh()

    def _add_manual(self, day, h, m):
        now_t = time.time()
        s = _day_start_ts(day, h, m)
        e = s + BRK_LEN
        if s > now_t:
            return "Время ещё не наступило"
        if s < _day_start_ts(day, WORK_START + 1, 0):
            return f"Нельзя в 1-й час (с {WORK_START + 1}:00)"
        if e > _day_start_ts(day, WORK_END - 1, 0):
            return f"Нельзя в последний час (до {WORK_END - 1}:00)"
        items = self._day_items(day)
        if len(items) >= BRK_MAX:
            return f"Уже записано {BRK_MAX}/{BRK_MAX} за смену"
        for it in items:
            if s < it["e"] + BRK_CD and it["s"] < e + BRK_CD:
                return f"Меньше часа от {_fmt_hm(it['s'])}–{_fmt_hm(it['e'])}"
        self.breaks.setdefault(day, []).append({"s": s, "e": e, "m": True})
        self.breaks[day].sort(key=lambda x: x["s"])
        _save_breaks(self.breaks)
        self.say(f"+{_fmt_hm(s)}–{_fmt_hm(e)}", 3.0, "#5EEAD4")
        self._sync_break(time.monotonic())
        if self._log_refresh:
            self._log_refresh()
        return None

    def _sync_break(self, now):
        now_t = time.time()
        act = self._active_break(now_t)
        if act:
            _, it = act
            if now_t < it["s"]:
                rem = int(math.ceil(it["s"] - now_t))
                badge, bcol = f"{_fmt_hm(it['s'])}→{_fmt_hm(it['e'])} ({rem // 60}:{rem % 60:02d})", "#FBBF24"
                self._brk_phase = "prep"
            else:
                rem = int(math.ceil(it["e"] - now_t))
                badge, bcol = f"до {_fmt_hm(it['e'])} ({rem // 60}:{rem % 60:02d})", "#FB7185" if rem <= 120 else "#34D399"
                if self._brk_phase == "prep":
                    self.say(f"перерыв до {_fmt_hm(it['e'])}!", 3.6, "#34D399")
                    self.hop_t0 = now
                self._brk_phase = "active"
            if badge != self._brk_badge or bcol != self._brk_col:
                self._brk_badge, self._brk_col, self.fx_dirty = badge, bcol, True
        else:
            if self._brk_phase == "active":
                self.say("время! перерыв всё", 20.0, "#FB7185")
                self.hop_t0 = now
                self.manual_sleep = False
            self._brk_phase = None
            if self._brk_badge:
                self._brk_badge, self.fx_dirty = "", True

    def _win_style(self, title, w, h):
        win = tk.Toplevel(self.root)
        win.title(title)
        win.configure(bg="#0F141E")
        win.resizable(False, False)
        win.attributes("-topmost", True)
        sw, sh = self.root.winfo_screenwidth(), self.root.winfo_screenheight()
        win.geometry(f"{w}x{h}+{(sw - w) // 2}+{(sh - h) // 2}")
        return win

    def _open_add(self, prev_fg=None):
        if self._add_win and self._add_win.winfo_exists():
            self._add_win.lift()
            self._add_win.focus_force()
            return
        win = self._win_style("Добавить перерыв", 290, 210)
        self._add_win = win
        today = _shift_day()
        yday = _prev_day(today)
        opts = {f"Сегодня ({_fmt_date(today)})": today, f"Вчера ({_fmt_date(yday)})": yday}
        v_day = tk.StringVar(value=list(opts.keys())[0])
        lt = time.localtime(time.time() - BRK_LEN)
        v_h, v_m = tk.StringVar(value=f"{lt.tm_hour:02d}"), tk.StringVar(value=f"{lt.tm_min:02d}")

        tk.Label(win, text="Смена (сброс в 09:00):", bg="#0F141E", fg="#94A3B8", font=("Segoe UI", 9)).pack(anchor="w", padx=16, pady=(12, 2))
        om = tk.OptionMenu(win, v_day, *opts.keys())
        om.config(bg="#141925", fg="#F1F5F9", activebackground="#1C2434", activeforeground="#5EEAD4", highlightthickness=0, relief="flat", bd=1, font=("Segoe UI", 9))
        om["menu"].config(bg="#141925", fg="#F1F5F9", activebackground="#1C2434", activeforeground="#5EEAD4", relief="flat")
        om.pack(fill="x", padx=16)

        fr = tk.Frame(win, bg="#0F141E")
        fr.pack(pady=(12, 4))
        tk.Label(fr, text="Начало:", bg="#0F141E", fg="#F1F5F9", font=("Segoe UI", 9)).pack(side="left", padx=(0, 8))
        sb_kw = dict(width=3, wrap=True, bg="#141925", fg="#F1F5F9", buttonbackground="#1C2434", insertbackground="#5EEAD4", relief="flat", font=("Consolas", 11, "bold"), justify="center")
        tk.Spinbox(fr, from_=0, to=23, format="%02.0f", textvariable=v_h, **sb_kw).pack(side="left")
        tk.Label(fr, text=":", bg="#0F141E", fg="#F1F5F9", font=("Consolas", 11, "bold")).pack(side="left", padx=3)
        tk.Spinbox(fr, from_=0, to=59, format="%02.0f", textvariable=v_m, **sb_kw).pack(side="left")

        prev_lbl = tk.Label(win, text="", bg="#0F141E", fg="#5EEAD4", font=("Segoe UI", 9))
        prev_lbl.pack()
        err_lbl = tk.Label(win, text="", bg="#0F141E", fg="#FB7185", font=("Segoe UI", 8))
        err_lbl.pack(pady=(2, 4))

        def _upd(*_):
            try:
                h, m = int(v_h.get()), int(v_m.get())
                if 0 <= h <= 23 and 0 <= m <= 59:
                    em = (h * 60 + m + 15) % 1440
                    prev_lbl.config(text=f"Конец: {em // 60:02d}:{em % 60:02d} (+15 мин)")
                    return
            except ValueError:
                pass
            prev_lbl.config(text="Введите ЧЧ:ММ")

        v_h.trace_add("write", _upd)
        v_m.trace_add("write", _upd)
        _upd()

        def _close():
            self._add_win = None
            win.destroy()
            _restore_fg(prev_fg, self._hwnd)

        def _submit(_e=None):
            try:
                h, m = int(v_h.get()), int(v_m.get())
                if not (0 <= h <= 23 and 0 <= m <= 59):
                    raise ValueError
            except ValueError:
                err_lbl.config(text="Неверное время (00–23 : 00–59)")
                return
            err = self._add_manual(opts[v_day.get()], h, m)
            if err:
                err_lbl.config(text=err)
            else:
                _close()

        bf = tk.Frame(win, bg="#0F141E")
        bf.pack(pady=(4, 10))
        tk.Button(bf, text="Добавить", command=_submit, bg="#5EEAD4", fg="#0B0F17", activebackground="#2DD4BF", relief="flat", width=11, font=("Segoe UI", 9, "bold")).pack(side="left", padx=6)
        tk.Button(bf, text="Отмена", command=_close, bg="#1C2434", fg="#F1F5F9", activebackground="#263147", relief="flat", width=9, font=("Segoe UI", 9)).pack(side="left", padx=6)
        win.bind("<Return>", _submit)
        win.bind("<Escape>", lambda _e: _close())
        win.protocol("WM_DELETE_WINDOW", _close)
        win.focus_force()

    def _open_log(self, prev_fg=None):
        if self._log_win and self._log_win.winfo_exists():
            if self._log_refresh:
                self._log_refresh()
            self._log_win.lift()
            self._log_win.focus_force()
            return
        win = self._win_style("Журнал перерывов", 330, 390)
        self._log_win = win
        head = tk.Label(win, text="", bg="#0F141E", fg="#5EEAD4", font=("Segoe UI", 10, "bold"))
        head.pack(anchor="w", padx=12, pady=(10, 6))

        mid = tk.Frame(win, bg="#0F141E")
        mid.pack(fill="both", expand=True, padx=12)
        sb = tk.Scrollbar(mid)
        sb.pack(side="right", fill="y")
        lb = tk.Listbox(mid, bg="#141925", fg="#F1F5F9", selectbackground="#1C2434", selectforeground="#5EEAD4", activestyle="none", relief="flat", bd=0, highlightthickness=1, highlightbackground="#263147", font=("Consolas", 9), yscrollcommand=sb.set)
        lb.pack(side="left", fill="both", expand=True)
        sb.config(command=lb.yview)
        row_map = []

        def _refresh():
            if not win.winfo_exists():
                return
            now_t = time.time()
            today = _shift_day(now_t)
            t_it = self._day_items(today)
            t_min = sum(max(0, x["e"] - x["s"]) for x in t_it) // 60
            head.config(text=f"Смена {_fmt_date(today)}: {len(t_it)}/{BRK_MAX} ({t_min} мин)")
            lb.delete(0, "end")
            row_map.clear()
            days = sorted(self.breaks.keys(), reverse=True)
            if not days:
                lb.insert("end", "  Пока нет записей")
                row_map.append(None)
                return
            for day in days:
                items = self._day_items(day)
                if not items:
                    continue
                mins = sum(max(0, x["e"] - x["s"]) for x in items) // 60
                lb.insert("end", f"{_fmt_date(day)} — {len(items)}/{BRK_MAX} ({mins} мин)")
                lb.itemconfig("end", fg="#5EEAD4")
                row_map.append(None)
                for i, it in enumerate(items, 1):
                    st = "ждём" if now_t < it["s"] else "идёт" if now_t < it["e"] else ("вручную" if it.get("m") else "таймер")
                    lb.insert("end", f"  {i}. {_fmt_hm(it['s'])}–{_fmt_hm(it['e'])}  ({st})")
                    row_map.append((day, it))

        def _del():
            sel = lb.curselection()
            if not sel or sel[0] >= len(row_map) or row_map[sel[0]] is None:
                return
            day, it = row_map[sel[0]]
            self.breaks[day] = [x for x in self.breaks.get(day, []) if x is not it]
            if not self.breaks[day]:
                self.breaks.pop(day, None)
            _save_breaks(self.breaks)
            self._brk_phase = None
            self._sync_break(time.monotonic())
            _refresh()

        def _open_txt():
            _save_breaks(self.breaks)
            if sys.platform == "win32" and LOG_TXT.exists():
                try:
                    os.startfile(str(LOG_TXT))
                except Exception:
                    pass

        def _close():
            self._log_win = self._log_refresh = None
            win.destroy()
            _restore_fg(prev_fg, self._hwnd)

        bf = tk.Frame(win, bg="#0F141E")
        bf.pack(fill="x", padx=12, pady=10)
        bkw = dict(bg="#1C2434", fg="#F1F5F9", activebackground="#263147", relief="flat", font=("Segoe UI", 8))
        tk.Button(bf, text="+ Добавить", command=lambda: self._open_add(prev_fg), bg="#5EEAD4", fg="#0B0F17", activebackground="#2DD4BF", relief="flat", font=("Segoe UI", 8, "bold")).pack(side="left", padx=(0, 4))
        tk.Button(bf, text="Удалить", command=_del, **bkw).pack(side="left", padx=4)
        tk.Button(bf, text=".txt", command=_open_txt, **bkw).pack(side="left", padx=4)
        tk.Button(bf, text="Закрыть", command=_close, **bkw).pack(side="right")

        self._log_refresh = _refresh
        _refresh()
        win.bind("<Escape>", lambda _e: _close())
        win.protocol("WM_DELETE_WINDOW", _close)
        win.focus_force()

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
        prev_fg = _u32.GetForegroundWindow() if sys.platform == "win32" else None
        opened = [False]
        def _launch(fn):
            opened[0] = True
            self.root.after(30, lambda: fn(prev_fg))

        now_t = time.time()
        today_n = len(self._day_items(_shift_day(now_t)))
        kw = dict(tearoff=0, bg="#141925", fg="#F1F5F9", activebackground="#1C2434", activeforeground="#5EEAD4", relief="flat", bd=1)
        m = tk.Menu(self.root, font=("Segoe UI", 9), **kw)
        m.add_command(label=f"Перерывы сегодня: {today_n}/{BRK_MAX}", state="disabled")
        act = self._active_break(now_t)
        if act:
            _, it = act
            if now_t < it["s"]:
                rem = int(math.ceil(it["s"] - now_t))
                m.add_command(label=f"Старт {_fmt_hm(it['s'])} (до {_fmt_hm(it['e'])})", state="disabled")
                m.add_command(label=f"Отменить старт ({rem // 60}:{rem % 60:02d})", command=self._stop_break)
            else:
                rem = int(math.ceil(it["e"] - now_t))
                m.add_command(label=f"Идёт до {_fmt_hm(it['e'])} ({rem // 60}:{rem % 60:02d})", state="disabled")
                m.add_command(label="Завершить сейчас", command=self._stop_break)
        else:
            ok, why = self._can_take(now_t)
            m.add_command(label="Взять перерыв (через 2 мин)" if ok else f"Перерыв ({why})", command=self._take_break, state="normal" if ok else "disabled")
        m.add_command(label="Добавить прошлый перерыв…", command=lambda: _launch(self._open_add))
        m.add_command(label="Журнал перерывов…", command=lambda: _launch(self._open_log))
        m.add_separator()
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
        try:
            m.tk_popup(e.x_root, e.y_root)
        finally:
            m.grab_release()
            if not opened[0]:
                _restore_fg(prev_fg, self._hwnd)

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
        if self.tick_n % 12 == 0:
            self._sync_break(now)
        if now >= self.next_blink and self.state in ("idle", "walk"):
            self.blink_end, self.next_blink = now + 0.16, now + random.uniform(3.2, 6.4)
        sleep = self.manual_sleep or (self.auto_sleep and _idle_sec() > 90.0)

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
        txt = self.bubble or self._brk_badge
        if txt:
            tcol = self.bubble_col if self.bubble else self._brk_col
            bdr = tcol if (not self.bubble and self._brk_badge) or tcol == "#FB7185" else "#263147"
            tid = c.create_text(self.w / 2, max(13, self._oy() - 15), text=txt, fill=tcol, font=("Segoe UI", 8, "bold"), tags="fx")
            bb = c.bbox(tid)
            if bb:
                x0, y0, x1, y1 = bb[0] - 6, bb[1] - 3, bb[2] + 6, bb[3] + 3
                dx = (2 - x0) if x0 < 2 else ((self.w - 2) - x1) if x1 > self.w - 2 else 0
                if dx:
                    c.move(tid, dx, 0)
                    x0 += dx
                    x1 += dx
                c.tag_lower(c.create_rectangle(x0, y0, x1, y1, fill="#141925", outline=bdr, width=1, tags="fx"), tid)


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
