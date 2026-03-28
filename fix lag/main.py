#!/usr/bin/env python3
"""
╔══════════════════════════════════════╗
║   🔥 GAMER PANEL — BLOOD EDITION 🔥  ║
╚══════════════════════════════════════╝
"""
import tkinter as tk
from tkinter import messagebox
import threading
import time
import sys
import os
import ctypes
import winsound
from pynput import keyboard as kb, mouse as ms
import psutil
import subprocess
import math
import atexit
import json
import tempfile

# ============================================================================
# ADMIN
# ============================================================================
def is_admin():
    try:
        return ctypes.windll.shell32.IsUserAnAdmin()
    except:
        return False

if not is_admin():
    ctypes.windll.shell32.ShellExecuteW(
        None, "runas", sys.executable, " ".join(sys.argv), None, 1)
    sys.exit()

# ============================================================================
# CONSTANTES
# ============================================================================
RULE_NAME   = "GamerPanel_Block"
CONFIG_FILE = os.path.join(tempfile.gettempdir(), "GamerPanel_cfg.json")

EMULADORES = frozenset((
    'HD-Player.exe', 'BlueStacks.exe', 'BlueStacksHelper.exe',
    'Nox.exe', 'LDPlayer.exe', 'dnplayer.exe',
    'MEmu.exe', 'MuMuPlayer.exe', 'MSIPlayer.exe',
    'NoxVMHandle.exe', 'LdVBoxHeadless.exe',
))

C = {   # palette
    'bg_dark':   '#050507',
    'bg_main':   '#0a0a0f',
    'bg_card':   '#0f0f18',
    'bg_card2':  '#12121e',
    'bg_hover':  '#1a1a2a',
    'blood':     '#cc0000',
    'blood_hi':  '#ff2222',
    'blood_lo':  '#660000',
    'accent':    '#ff4444',
    'txt_hi':    '#e8e8e8',
    'txt_blood': '#ff3333',
    'txt_gray':  '#666677',
    'txt_dim':   '#333344',
    'green_hi':  '#00ff55',
    'green':     '#00cc44',
    'orange':    '#ff8800',
}

# ============================================================================
# LIMPIEZA GLOBAL
# ============================================================================
def _del_rules():
    subprocess.run(
        f'netsh advfirewall firewall delete rule name="{RULE_NAME}"',
        shell=True, capture_output=True,
        creationflags=subprocess.CREATE_NO_WINDOW,
    )

atexit.register(_del_rules)
_del_rules()   # limpiar residuos del arranque anterior

# ============================================================================
# SONIDOS (no bloquean el hilo principal)
# ============================================================================
def _sound(ev: str):
    _map = {
        "block":   ("SystemExclamation", winsound.SND_ASYNC),
        "unblock": ("SystemAsterisk",    winsound.SND_ASYNC),
        "assign":  ("SystemDefault",     winsound.SND_ASYNC),
    }
    try:
        s = _map.get(ev)
        if s:
            winsound.PlaySound(s[0], s[1])
    except:
        pass

# ============================================================================
# CONFIG PERSISTENTE
# ============================================================================
class Config:
    def __init__(self):
        self._d: dict = {"key": None, "button": None}
        self._load()

    def _load(self):
        try:
            if os.path.exists(CONFIG_FILE):
                with open(CONFIG_FILE, 'r') as f:
                    self._d.update(json.load(f))
        except:
            pass

    def save(self):
        try:
            with open(CONFIG_FILE, 'w') as f:
                json.dump(self._d, f)
        except:
            pass

    def get(self, k, default=None):
        return self._d.get(k, default)

    def set(self, k, v):
        self._d[k] = v
        self.save()

# ============================================================================
# BLOQUEADOR
# ============================================================================
class InternetBlocker:
    def __init__(self):
        self.active      = False
        self._lock       = threading.Lock()
        self._processing = False
        self._closing    = False

    def find_emulators(self) -> list:
        found = []
        for p in psutil.process_iter(['name', 'exe']):
            try:
                if p.info['name'] in EMULADORES:
                    exe = p.info['exe']
                    if exe and os.path.exists(exe) and exe not in found:
                        found.append(exe)
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                pass
        return found

    def _block(self):
        exes = self.find_emulators()
        if not exes:
            return "⚠  NO HAY EMULADORES ABIERTOS", False

        ok = 0
        for exe in exes:
            for d in ("out", "in"):
                r = subprocess.run(
                    f'netsh advfirewall firewall add rule '
                    f'name="{RULE_NAME}" dir={d} action=block '
                    f'program="{exe}" enable=yes',
                    shell=True, capture_output=True,
                    timeout=6, creationflags=subprocess.CREATE_NO_WINDOW,
                )
                if r.returncode == 0:
                    ok += 1

        if ok:
            self.active = True
            _sound("block")
            n = len(exes)
            return f"🔒  BLOQUEADO  •  {n} EMULADOR{'ES' if n > 1 else ''}", True
        return "⚠  ERROR AL BLOQUEAR", False

    def _unblock(self):
        _del_rules()
        self.active = False
        _sound("unblock")
        return "🟢  INTERNET ENCENDIDO", False

    def toggle(self, callback=None):
        with self._lock:
            if self._processing or self._closing:
                return
            self._processing = True

        def _run():
            try:
                msg, state = self._unblock() if self.active else self._block()
            except Exception as e:
                msg, state = f"ERROR: {e}", self.active
            finally:
                with self._lock:
                    self._processing = False
            if callback and not self._closing:
                callback(msg, state)

        threading.Thread(target=_run, daemon=True).start()

    def shutdown(self):
        self._closing = True
        try:
            if self.active:
                self._unblock()
            else:
                _del_rules()
        except:
            pass

    @property
    def busy(self) -> bool:
        with self._lock:
            return self._processing

# ============================================================================
# GLOW BUTTON  — compatible con Python 3.14+ tkinter
# FIX: Canvas recibe width/height como kwargs con nombre explícito
# ============================================================================
class GlowButton(tk.Canvas):
    def __init__(self, parent, text: str, command,
                 btn_w: int = 130, btn_h: int = 34,
                 color: str = None):
        # IMPORTANT: pasar width y height con nombres explícitos al Canvas
        super().__init__(
            parent,
            width=btn_w, height=btn_h,
            highlightthickness=0,
            bd=0,
            bg=parent.cget('bg'),
        )
        self._cmd   = command
        self._bw    = btn_w
        self._bh    = btn_h
        self._glow  = 0.0
        self._anim  = True
        self._dis   = False
        self._color = color or C['blood']

        # Crear items DESPUÉS de que el canvas existe completamente
        self.after(0, self._init_items, text)

    def _init_items(self, text: str):
        w, h = self._bw, self._bh
        self._bg_id   = self.create_rectangle(
            0, 0, w, h, fill=C['bg_card'], outline='', tags='bg')
        self._bord_id = self.create_rectangle(
            1, 1, w-1, h-1, outline=self._color, width=1, tags='bord')
        self._txt_id  = self.create_text(
            w // 2, h // 2, text=text,
            fill=C['txt_blood'], font=("Segoe UI", 8, "bold"), tags='txt')

        self.bind("<Enter>",           self._enter)
        self.bind("<Leave>",           self._leave)
        self.bind("<Button-1>",        self._press)
        self.bind("<ButtonRelease-1>", self._release)
        self._tick()

    def _tick(self):
        if not self._anim:
            return
        try:
            v  = 55 + int((math.sin(self._glow) + 1) * 55)
            cr = int(v * int(self._color[1:3], 16) / 255)
            cg = int(v * int(self._color[3:5], 16) / 255)
            cb = int(v * int(self._color[5:7], 16) / 255)
            self.itemconfig(self._bord_id,
                            outline=f'#{cr:02x}{cg:02x}{cb:02x}', width=2)
        except:
            pass
        self._glow = (self._glow + 0.11) % (2 * math.pi)
        self.after(45, self._tick)

    def _enter(self, _):
        if self._dis: return
        try:
            self.itemconfig(self._bg_id,  fill=C['bg_hover'])
            self.itemconfig(self._txt_id, fill='#ffffff')
        except: pass

    def _leave(self, _):
        try:
            self.itemconfig(self._bg_id,  fill=C['bg_card'])
            self.itemconfig(self._txt_id, fill=C['txt_blood'])
        except: pass

    def _press(self, _):
        if not self._dis:
            try:
                self.scale("all", self._bw // 2, self._bh // 2, 0.96, 0.96)
            except: pass

    def _release(self, _):
        if self._dis: return
        try:
            self.scale("all", self._bw // 2, self._bh // 2, 1 / 0.96, 1 / 0.96)
        except: pass
        if self._cmd:
            self._cmd()

    def set_text(self, t: str):
        try: self.itemconfig(self._txt_id, text=t)
        except: pass

    def set_disabled(self, v: bool):
        self._dis = v
        try:
            self.itemconfig(self._txt_id,
                            fill=C['txt_dim'] if v else C['txt_blood'])
        except: pass

    def stop(self):
        self._anim = False

# ============================================================================
# TOAST
# ============================================================================
class Toast:
    _busy = False
    _lock = threading.Lock()

    @classmethod
    def show(cls, parent, msg: str, dur_ms: int = 950):
        with cls._lock:
            if cls._busy:
                return
            cls._busy = True

        try:
            t = tk.Toplevel(parent)
            t.overrideredirect(True)
            t.attributes('-topmost', True, '-alpha', 0.0)
            t.configure(bg=C['blood'])
            sx = parent.winfo_screenwidth()
            t.geometry(f"270x38+{sx - 285}+28")

            inner = tk.Frame(t, bg=C['bg_card2'])
            inner.pack(fill="both", expand=True, padx=1, pady=1)
            tk.Label(inner, text=msg,
                     font=("Segoe UI", 8, "bold"),
                     bg=C['bg_card2'], fg=C['txt_blood'],
                     anchor='w').pack(side='left', padx=10, pady=6)
        except:
            with cls._lock:
                cls._busy = False
            return

        def _fade():
            steps = 5
            try:
                for i in range(1, steps + 1):
                    t.attributes('-alpha', i / steps)
                    time.sleep(0.012)
                time.sleep(dur_ms / 1000)
                for i in range(steps - 1, -1, -1):
                    t.attributes('-alpha', i / steps)
                    time.sleep(0.012)
                t.destroy()
            except:
                pass
            finally:
                with cls._lock:
                    cls._busy = False

        threading.Thread(target=_fade, daemon=True).start()

# ============================================================================
# SEPARADOR DECORATIVO
# ============================================================================
class _Sep(tk.Canvas):
    def __init__(self, parent, w: int = 428):
        super().__init__(parent, width=w, height=8,
                         highlightthickness=0, bd=0, bg=C['bg_main'])
        self.after(0, self._draw, w)

    def _draw(self, w):
        self.create_line(0, 4, w, 4, fill=C['blood_lo'], width=1)
        mid = w // 2
        self.create_oval(mid - 3, 1, mid + 3, 7,
                         fill=C['blood'], outline='')

# ============================================================================
# APP PRINCIPAL
# ============================================================================
class GamerPanel:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("🔥 GAMER PANEL")
        self.root.geometry("460x430")
        self.root.configure(bg=C['bg_dark'])
        self.root.resizable(False, False)
        self._closing = False

        self.blocker = InternetBlocker()
        self.config  = Config()

        self._listen_key   = False
        self._listen_mouse = False
        self._last_trig    = 0.0
        self._cooldown     = 0.45   # segundos entre activaciones

        self._kb = None
        self._ms = None

        self._build_ui()
        self._center()
        self._start_listeners()
        self.root.protocol("WM_DELETE_WINDOW", self._close)

    # ── centrar ──────────────────────────────────────────────────────────
    def _center(self):
        self.root.update_idletasks()
        sw = self.root.winfo_screenwidth()
        sh = self.root.winfo_screenheight()
        self.root.geometry(f"460x430+{(sw-460)//2}+{(sh-430)//2}")

    # ── construir UI ─────────────────────────────────────────────────────
    def _build_ui(self):
        r = self.root

        # ── header ──
        hdr = tk.Frame(r, bg=C['bg_main'])
        hdr.pack(fill='x')
        tk.Label(hdr, text="🔥 GAMER PANEL",
                 font=("Segoe UI", 13, "bold"),
                 bg=C['bg_main'], fg=C['blood_hi']).pack(side='left', padx=18, pady=12)
        tk.Label(hdr, text="BLOOD EDITION",
                 font=("Segoe UI", 7),
                 bg=C['bg_main'], fg=C['blood_lo']).pack(side='right', padx=18)

        _Sep(r, 460).pack(fill='x')

        # ── main ──
        main = tk.Frame(r, bg=C['bg_main'])
        main.pack(fill='both', expand=True, padx=16, pady=10)

        # STATUS CARD
        sc = tk.Frame(main, bg=C['bg_card'])
        sc.pack(fill='x', pady=(0, 10))

        lsc = tk.Frame(sc, bg=C['bg_card'])
        lsc.pack(side='left', padx=14, pady=10)
        tk.Label(lsc, text="ESTADO", font=("Segoe UI", 7),
                 bg=C['bg_card'], fg=C['txt_gray']).pack(anchor='w')
        self._st_lbl = tk.Label(lsc, text="● ONLINE",
                                 font=("Segoe UI", 14, "bold"),
                                 bg=C['bg_card'], fg=C['green_hi'])
        self._st_lbl.pack(anchor='w')
        self._info_lbl = tk.Label(lsc, text="Sin emuladores bloqueados",
                                   font=("Segoe UI", 7),
                                   bg=C['bg_card'], fg=C['txt_gray'])
        self._info_lbl.pack(anchor='w')

        rsc = tk.Frame(sc, bg=C['bg_card'])
        rsc.pack(side='right', padx=14, pady=10)
        self._main_btn = GlowButton(rsc, "🔒  BLOCK  INTERNET",
                                     self._toggle, btn_w=170, btn_h=38)
        self._main_btn.pack()

        _Sep(main, 428).pack(fill='x', pady=8)

        # ATAJOS
        tk.Label(main, text="ATAJOS DE ACTIVACIÓN",
                 font=("Segoe UI", 7, "bold"),
                 bg=C['bg_main'], fg=C['txt_gray']).pack(anchor='w', pady=(0, 4))

        self._key_lbl   = self._hotkey_row(
            main, "⌨  TECLADO",
            self.config.get("key"),
            self._assign_key,
            lambda: self._clear("key"))

        self._mouse_lbl = self._hotkey_row(
            main, "🖱  MOUSE",
            self.config.get("button"),
            self._assign_mouse,
            lambda: self._clear("button"))

        _Sep(main, 428).pack(fill='x', pady=8)

        # EMULADORES
        tk.Label(main, text="EMULADORES SOPORTADOS",
                 font=("Segoe UI", 7, "bold"),
                 bg=C['bg_main'], fg=C['txt_gray']).pack(anchor='w', pady=(0, 3))
        tk.Label(main,
                 text="HD-Player  ·  BlueStacks  ·  Nox  ·  LDPlayer  ·  MEmu  ·  MuMu",
                 font=("Segoe UI", 7),
                 bg=C['bg_main'], fg=C['txt_dim']).pack(anchor='w')

        # RESET EMERGENCIA
        bot = tk.Frame(main, bg=C['bg_main'])
        bot.pack(fill='x', pady=(12, 0))
        self._rst_btn = GlowButton(bot, "⚡ RESET EMERGENCIA",
                                    self._emergency_reset,
                                    btn_w=178, btn_h=30, color='#884400')
        self._rst_btn.pack(side='right')
        tk.Label(bot,
                 text="Elimina TODAS las reglas\ndel firewall de este programa",
                 font=("Segoe UI", 7), justify='right',
                 bg=C['bg_main'], fg=C['txt_dim']).pack(side='right', padx=8)

    # ── fila de atajo ────────────────────────────────────────────────────
    def _hotkey_row(self, parent, label: str, current,
                    assign_cmd, clear_cmd) -> tk.Label:
        frame = tk.Frame(parent, bg=C['bg_card2'])
        frame.pack(fill='x', pady=3)

        tk.Label(frame, text=label, font=("Segoe UI", 8, "bold"),
                 bg=C['bg_card2'], fg=C['txt_gray'],
                 width=14, anchor='w').pack(side='left', padx=10, pady=7)

        disp = current.upper() if current else "── SIN ASIGNAR ──"
        fg   = C['txt_blood'] if current else C['txt_dim']
        lbl  = tk.Label(frame, text=disp, font=("Segoe UI", 9, "bold"),
                        bg=C['bg_card2'], fg=fg)
        lbl.pack(side='left', padx=6)

        # botón ✕
        tk.Button(frame, text="✕",
                  font=("Segoe UI", 7), bg=C['bg_card'],
                  fg=C['txt_gray'], bd=0, padx=5, pady=2,
                  cursor="hand2",
                  activebackground=C['bg_hover'],
                  activeforeground=C['blood_hi'],
                  command=lambda l=lbl: (clear_cmd(), self._reset_lbl(l))
                  ).pack(side='right', padx=4, pady=7)

        # botón ASIGNAR
        tk.Button(frame, text="ASIGNAR",
                  font=("Segoe UI", 7, "bold"),
                  bg=C['blood'], fg=C['txt_hi'], bd=0,
                  padx=10, pady=3, cursor="hand2",
                  activebackground=C['blood_hi'],
                  activeforeground='white',
                  command=assign_cmd).pack(side='right', padx=4, pady=7)

        return lbl

    def _reset_lbl(self, lbl: tk.Label):
        try:
            lbl.config(text="── SIN ASIGNAR ──", fg=C['txt_dim'])
        except: pass

    # ── limpiar atajo ────────────────────────────────────────────────────
    def _clear(self, cfg_key: str):
        if cfg_key == "key":
            self.config.set("key", None)
        else:
            self.config.set("button", None)
        self._toast("✕  ATAJO ELIMINADO")

    # ── actualizar estado ────────────────────────────────────────────────
    def _update_ui(self, msg: str = None, blocked: bool = None):
        if self._closing:
            return
        if blocked is None:
            blocked = self.blocker.active
        if blocked:
            self._st_lbl.config(text="● BLOQUEADO", fg=C['blood_hi'])
            self._info_lbl.config(text="Internet del emulador cortado")
            self._main_btn.set_text("🔓  ENCENDER  INTERNET")
        else:
            self._st_lbl.config(text="● ONLINE",    fg=C['green_hi'])
            self._info_lbl.config(text="Sin emuladores bloqueados")
            self._main_btn.set_text("🔒  BLOCK  INTERNET")
        if msg:
            self._toast(msg)

    # ── toast ────────────────────────────────────────────────────────────
    def _toast(self, msg: str):
        if not self._closing:
            Toast.show(self.root, msg)

    # ── toggle ───────────────────────────────────────────────────────────
    def _toggle(self):
        if self._closing or self.blocker.busy:
            return
        now = time.time()
        if now - self._last_trig < self._cooldown:
            return
        self._last_trig = now
        self._main_btn.set_disabled(True)

        def _cb(msg: str, blocked: bool):
            self.root.after(0, lambda: self._update_ui(msg, blocked))
            self.root.after(0, lambda: self._main_btn.set_disabled(False))

        self.blocker.toggle(_cb)

    # ── asignar tecla ────────────────────────────────────────────────────
    def _assign_key(self):
        if self._listen_key:
            return
        self._listen_key = True
        self._toast("⌨  PRESIONA CUALQUIER TECLA  (ESC cancela)")

    # ── asignar botón mouse ───────────────────────────────────────────────
    def _assign_mouse(self):
        if self._listen_mouse:
            return
        self._listen_mouse = True
        self._toast("🖱  HAZ CLIC CON EL BOTÓN QUE QUIERAS")

    # ── reset de emergencia ───────────────────────────────────────────────
    def _emergency_reset(self):
        if self._closing:
            return
        if messagebox.askyesno(
                "Reset de emergencia",
                "Elimina TODAS las reglas de firewall\n"
                "creadas por este programa.\n\n¿Continuar?",
                icon='warning'):
            def _do():
                _del_rules()
                self.blocker.active = False
                self.root.after(0, lambda: self._update_ui("✅  REGLAS ELIMINADAS", False))
            threading.Thread(target=_do, daemon=True).start()

    # ── listeners (pynput) ────────────────────────────────────────────────
    def _start_listeners(self):

        def _on_press(key):
            if self._closing:
                return
            try:
                if hasattr(key, 'char') and key.char:
                    k = key.char.lower()
                elif hasattr(key, 'name'):
                    k = key.name.lower()
                else:
                    return

                if self._listen_key:
                    if k in ('esc', 'escape'):
                        self._listen_key = False
                        self.root.after(0, lambda: self._toast("✕  CANCELADO"))
                        return
                    self.config.set("key", k)
                    self._listen_key = False
                    self.root.after(0, lambda: self._key_lbl.config(
                        text=k.upper(), fg=C['txt_blood']))
                    self.root.after(0, lambda: self._toast(f"✓  TECLA: {k.upper()}"))
                    _sound("assign")
                    return

                saved_k = self.config.get("key")
                if saved_k and k == saved_k:
                    self.root.after(0, self._toggle)

            except Exception as e:
                print(f"[kb] {e}")

        def _on_click(x, y, button, pressed):
            if self._closing or not pressed:
                return
            try:
                btn = button.name   # 'left','right','middle','x1','x2'

                if self._listen_mouse:
                    if btn == 'left':
                        self.root.after(0, lambda: self._toast(
                            "✕  NO SE PUEDE ASIGNAR CLIC IZQUIERDO"))
                        return
                    self.config.set("button", btn)
                    self._listen_mouse = False
                    self.root.after(0, lambda: self._mouse_lbl.config(
                        text=btn.upper(), fg=C['txt_blood']))
                    self.root.after(0, lambda: self._toast(f"✓  MOUSE: {btn.upper()}"))
                    _sound("assign")
                    return

                saved_b = self.config.get("button")
                if saved_b and btn == saved_b:
                    self.root.after(0, self._toggle)

            except Exception as e:
                print(f"[ms] {e}")

        self._kb = kb.Listener(on_press=_on_press,  daemon=True)
        self._ms = ms.Listener(on_click=_on_click, daemon=True)
        self._kb.start()
        self._ms.start()

    # ── cierre limpio ─────────────────────────────────────────────────────
    def _close(self):
        if self._closing:
            return
        self._closing = True

        for l in (self._kb, self._ms):
            try:
                if l: l.stop()
            except: pass

        self.blocker.shutdown()

        for btn in (self._main_btn, self._rst_btn):
            try: btn.stop()
            except: pass

        try: self.root.destroy()
        except: pass

        sys.exit(0)

    def run(self):
        self.root.mainloop()

# ============================================================================
# MAIN
# ============================================================================
if __name__ == "__main__":
    try:
        GamerPanel().run()
    except Exception as e:
        print(f"Error fatal: {e}")
        input("Enter para salir...")