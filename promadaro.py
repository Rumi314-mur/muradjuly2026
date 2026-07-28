"""
Focus — A modern, stylish Pomodoro timer app.

Run with:  python3 pomodoro_app.py

Requires only the Python standard library (tkinter), so no pip installs needed.
"""

import tkinter as tk
from tkinter import font as tkfont
import math

# ----------------------------- Theme ----------------------------------------

class Theme:
    bg           = "#0f1115"   # app background
    panel        = "#171a21"   # card background
    panel_edge   = "#232733"
    text_main    = "#eef1f7"
    text_dim     = "#8b93a7"
    accent       = "#7c9aff"   # focus mode accent (blue-violet)
    accent_dark  = "#5872d1"
    break_accent = "#57d9a3"   # break mode accent (mint green)
    break_dark   = "#3fae82"
    ring_track   = "#232733"
    danger       = "#ff6b6b"
    warn         = "#ffb454"


# ----------------------------- Config ----------------------------------------

FOCUS_MIN = 25
SHORT_BREAK_MIN = 5
LONG_BREAK_MIN = 15
SESSIONS_BEFORE_LONG_BREAK = 4


class PomodoroApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Focus — Pomodoro Timer")
        self.root.configure(bg=Theme.bg)
        self.root.geometry("420x640")
        self.root.minsize(380, 600)

        # --- state ---
        self.mode = "focus"          # focus | short_break | long_break
        self.total_seconds = FOCUS_MIN * 60
        self.remaining = self.total_seconds
        self.running = False
        self.completed_sessions = 0
        self._tick_job = None

        self._load_fonts()
        self._build_ui()
        self._update_display()

    # ---------------------------------------------------------------- fonts
    def _load_fonts(self):
        families = set(tkfont.families())
        preferred = ["Segoe UI", "Helvetica Neue", "Helvetica", "Arial"]
        chosen = next((f for f in preferred if f in families), "TkDefaultFont")

        self.f_title = tkfont.Font(family=chosen, size=15, weight="bold")
        self.f_timer = tkfont.Font(family=chosen, size=52, weight="bold")
        self.f_mode = tkfont.Font(family=chosen, size=12, weight="bold")
        self.f_label = tkfont.Font(family=chosen, size=10)
        self.f_btn = tkfont.Font(family=chosen, size=11, weight="bold")
        self.f_small = tkfont.Font(family=chosen, size=9)

    # ---------------------------------------------------------------- UI
    def _build_ui(self):
        # Header
        header = tk.Frame(self.root, bg=Theme.bg)
        header.pack(fill="x", padx=28, pady=(26, 6))

        tk.Label(
            header, text="FOCUS", font=self.f_title,
            fg=Theme.text_main, bg=Theme.bg
        ).pack(side="left")

        self.session_dots = tk.Frame(header, bg=Theme.bg)
        self.session_dots.pack(side="right")
        self._draw_session_dots()

        # Mode pill row
        pill_row = tk.Frame(self.root, bg=Theme.bg)
        pill_row.pack(pady=(4, 18))

        self.pill_focus = self._make_pill(pill_row, "Focus", "focus")
        self.pill_short = self._make_pill(pill_row, "Short Break", "short_break")
        self.pill_long = self._make_pill(pill_row, "Long Break", "long_break")
        self.pill_focus.pack(side="left", padx=4)
        self.pill_short.pack(side="left", padx=4)
        self.pill_long.pack(side="left", padx=4)

        # Ring canvas
        self.canvas_size = 300
        self.canvas = tk.Canvas(
            self.root, width=self.canvas_size, height=self.canvas_size,
            bg=Theme.bg, highlightthickness=0
        )
        self.canvas.pack(pady=(4, 10))

        # Control buttons
        controls = tk.Frame(self.root, bg=Theme.bg)
        controls.pack(pady=(6, 4))

        self.start_btn = self._make_button(
            controls, "▶  START", self._toggle_running, primary=True
        )
        self.start_btn.pack(side="left", padx=8)

        reset_btn = self._make_button(controls, "↺  RESET", self._reset)
        reset_btn.pack(side="left", padx=8)

        skip_btn = self._make_button(controls, "SKIP ▶▶", self._skip)
        skip_btn.pack(side="left", padx=8)

        # Footer stats
        footer = tk.Frame(self.root, bg=Theme.bg)
        footer.pack(fill="x", padx=28, pady=(18, 20), side="bottom")

        self.stats_label = tk.Label(
            footer, text="", font=self.f_small,
            fg=Theme.text_dim, bg=Theme.bg
        )
        self.stats_label.pack()

        self._update_pill_styles()
        self._draw_ring()

    def _make_pill(self, parent, text, mode_key):
        lbl = tk.Label(
            parent, text=text, font=self.f_label,
            fg=Theme.text_dim, bg=Theme.panel,
            padx=14, pady=6, cursor="hand2"
        )
        lbl.bind("<Button-1>", lambda e, m=mode_key: self._switch_mode(m))
        return lbl

    def _make_button(self, parent, text, command, primary=False):
        bg = Theme.accent if primary else Theme.panel
        fg = "#0f1115" if primary else Theme.text_main
        btn = tk.Label(
            parent, text=text, font=self.f_btn,
            bg=bg, fg=fg, padx=22, pady=12, cursor="hand2"
        )
        btn.bind("<Button-1>", lambda e: command())
        btn.bind("<Enter>", lambda e: btn.configure(
            bg=Theme.accent_dark if primary else Theme.panel_edge))
        btn.bind("<Leave>", lambda e: btn.configure(bg=bg))
        return btn

    def _draw_session_dots(self):
        for w in self.session_dots.winfo_children():
            w.destroy()
        for i in range(SESSIONS_BEFORE_LONG_BREAK):
            filled = i < (self.completed_sessions % SESSIONS_BEFORE_LONG_BREAK
                          or (SESSIONS_BEFORE_LONG_BREAK if self.completed_sessions
                              and self.completed_sessions % SESSIONS_BEFORE_LONG_BREAK == 0 else 0))
            color = self._accent() if filled else Theme.ring_track
            dot = tk.Canvas(self.session_dots, width=10, height=10,
                             bg=Theme.bg, highlightthickness=0)
            dot.create_oval(1, 1, 9, 9, fill=color, outline="")
            dot.pack(side="left", padx=2)

    # ------------------------------------------------------------- helpers
    def _accent(self):
        return Theme.accent if self.mode == "focus" else Theme.break_accent

    def _accent_dark(self):
        return Theme.accent_dark if self.mode == "focus" else Theme.break_dark

    def _mode_label(self):
        return {"focus": "TIME TO FOCUS", "short_break": "SHORT BREAK",
                "long_break": "LONG BREAK"}[self.mode]

    def _mode_minutes(self, mode):
        return {"focus": FOCUS_MIN, "short_break": SHORT_BREAK_MIN,
                "long_break": LONG_BREAK_MIN}[mode]

    def _update_pill_styles(self):
        pills = {"focus": self.pill_focus, "short_break": self.pill_short,
                 "long_break": self.pill_long}
        for key, pill in pills.items():
            if key == self.mode:
                pill.configure(bg=self._accent(), fg="#0f1115")
            else:
                pill.configure(bg=Theme.panel, fg=Theme.text_dim)

    # ------------------------------------------------------------- drawing
    def _draw_ring(self):
        self.canvas.delete("all")
        size = self.canvas_size
        pad = 18
        x0, y0, x1, y1 = pad, pad, size - pad, size - pad

        # background track
        self.canvas.create_oval(x0, y0, x1, y1, outline=Theme.ring_track,
                                 width=14)

        # progress arc
        if self.total_seconds > 0:
            fraction = self.remaining / self.total_seconds
        else:
            fraction = 0
        extent = -360 * fraction
        if fraction > 0:
            self.canvas.create_arc(
                x0, y0, x1, y1, start=90, extent=extent,
                style="arc", outline=self._accent(), width=14
            )

        # inner texts
        mins, secs = divmod(max(self.remaining, 0), 60)
        time_str = f"{mins:02d}:{secs:02d}"

        self.canvas.create_text(
            size / 2, size / 2 - 14, text=time_str,
            font=self.f_timer, fill=Theme.text_main
        )
        self.canvas.create_text(
            size / 2, size / 2 + 34, text=self._mode_label(),
            font=self.f_mode, fill=self._accent()
        )

    def _update_display(self):
        self._draw_ring()
        self._update_pill_styles()
        self._draw_session_dots()
        total_focus_min = self.completed_sessions * FOCUS_MIN
        self.stats_label.configure(
            text=f"Sessions completed: {self.completed_sessions}   ·   "
                 f"Focused today: {total_focus_min} min"
        )
        self.start_btn.configure(
            text="⏸  PAUSE" if self.running else "▶  START",
            bg=self._accent_dark() if self.running else self._accent(),
            fg="#0f1115"
        )
        self.start_btn.unbind("<Enter>")
        self.start_btn.unbind("<Leave>")
        self.start_btn.bind("<Enter>", lambda e: self.start_btn.configure(
            bg=self._accent_dark()))
        self.start_btn.bind("<Leave>", lambda e: self.start_btn.configure(
            bg=self._accent_dark() if self.running else self._accent()))

    # ------------------------------------------------------------- actions
    def _switch_mode(self, mode_key, auto=False):
        self._stop_timer()
        self.mode = mode_key
        self.total_seconds = self._mode_minutes(mode_key) * 60
        self.remaining = self.total_seconds
        self.running = False
        self._update_display()

    def _toggle_running(self):
        if self.running:
            self._stop_timer()
        else:
            self._start_timer()

    def _start_timer(self):
        self.running = True
        self._update_display()
        self._tick()

    def _stop_timer(self):
        self.running = False
        if self._tick_job is not None:
            self.root.after_cancel(self._tick_job)
            self._tick_job = None
        self._update_display()

    def _tick(self):
        if not self.running:
            return
        if self.remaining > 0:
            self.remaining -= 1
            self._draw_ring()
            self._tick_job = self.root.after(1000, self._tick)
        else:
            self._session_complete()

    def _session_complete(self):
        self.running = False
        was_focus = (self.mode == "focus")
        if was_focus:
            self.completed_sessions += 1

        self.root.bell()

        if was_focus:
            if self.completed_sessions % SESSIONS_BEFORE_LONG_BREAK == 0:
                next_mode = "long_break"
            else:
                next_mode = "short_break"
        else:
            next_mode = "focus"

        self._switch_mode(next_mode)

    def _reset(self):
        self._stop_timer()
        self.remaining = self.total_seconds
        self._update_display()

    def _skip(self):
        self._session_complete()


def main():
    root = tk.Tk()
    try:
        root.iconbitmap(default="")
    except Exception:
        pass
    app = PomodoroApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()