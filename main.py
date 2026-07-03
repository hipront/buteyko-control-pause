import time
import tkinter as tk

from diary_window import open_diary_window
from history_store import add_entry, update_comment
from info_window import open_info_window
from widgets import apply_icon, create_rounded_rect, position_upper

# same light-theme palette as settings_store.THEMES["light"] in the Секундомер project
BG = "#f5f6f8"
FG = "#1c1d22"
MUTED_FG = "#8a8b93"
PANEL_BG = "#ffffff"
ACCENT = "#3366ff"
DANGER = "#e5484d"

TIME_PANEL = {"width": 300, "height": 100, "font": ("Consolas", 36, "bold")}


class ControlPauseApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Контрольная пауза")
        self.configure(bg=BG)
        position_upper(self, 420, 460)
        self.resizable(False, False)
        apply_icon(self)

        self.running = False
        self.start_time = 0.0
        self.diary_window = None
        self.diary_refresh = None
        self.info_window = None
        self.last_entry_id = None

        self._build_ui()

    def _build_ui(self):
        top_bar = tk.Frame(self, bg=BG)
        top_bar.pack(fill="x", padx=12, pady=(12, 0))
        tk.Button(
            top_bar, text="📔 Дневник", font=("Segoe UI", 9),
            bg=PANEL_BG, fg=FG, relief="flat", bd=0, padx=8, pady=4,
            activebackground="#e7e8ec", activeforeground=FG,
            command=lambda: open_diary_window(self)
        ).pack(side="right")
        tk.Button(
            top_bar, text="ℹ Информация", font=("Segoe UI", 9),
            bg=PANEL_BG, fg=FG, relief="flat", bd=0, padx=8, pady=4,
            activebackground="#e7e8ec", activeforeground=FG,
            command=lambda: open_info_window(self)
        ).pack(side="right", padx=(0, 6))

        tk.Label(
            self,
            text="Сделайте обычный выдох и нажмите «Старт».\nОстановите при первом желании вдохнуть.",
            font=("Segoe UI", 10), bg=BG, fg=MUTED_FG, justify="center"
        ).pack(pady=(14, 10))

        self.time_canvas = tk.Canvas(
            self, width=TIME_PANEL["width"], height=TIME_PANEL["height"],
            bg=BG, highlightthickness=0, bd=0
        )
        self.time_canvas.pack(pady=8)
        pad = 4
        create_rounded_rect(
            self.time_canvas, pad, pad, TIME_PANEL["width"] - pad, TIME_PANEL["height"] - pad,
            radius=18, fill=PANEL_BG, outline=""
        )
        self.time_text = self.time_canvas.create_text(
            TIME_PANEL["width"] / 2, TIME_PANEL["height"] / 2,
            text="0.0 сек", font=TIME_PANEL["font"], fill=FG
        )

        self.toggle_btn = tk.Button(
            self, text="Старт", font=("Segoe UI", 12, "bold"), width=14, height=2,
            bg=ACCENT, fg="white", relief="flat", command=self._toggle
        )
        self.toggle_btn.pack(pady=(18, 8))

        self.saved_label = tk.Label(self, text="", font=("Segoe UI", 10), bg=BG, fg="#2e7d32")
        self.saved_label.pack()

        self.comment_frame = tk.Frame(self, bg=BG)
        tk.Label(
            self.comment_frame, text="Оставить комментарий (необязательно):",
            font=("Segoe UI", 9), bg=BG, fg=MUTED_FG
        ).pack(anchor="w")

        comment_row = tk.Frame(self.comment_frame, bg=BG)
        comment_row.pack(pady=(4, 0))
        self.comment_entry = tk.Entry(comment_row, font=("Segoe UI", 10), width=20)
        self.comment_entry.pack(side="left", padx=(0, 6))
        self.comment_entry.bind("<Return>", lambda _e: self._save_comment())
        tk.Button(
            comment_row, text="Сохранить", font=("Segoe UI", 9),
            relief="flat", bg=ACCENT, fg="white", padx=8, command=self._save_comment
        ).pack(side="left", padx=(0, 4))
        tk.Button(
            comment_row, text="Пропустить", font=("Segoe UI", 9),
            relief="flat", bg=PANEL_BG, fg=MUTED_FG, padx=8, command=self._skip_comment
        ).pack(side="left")

    def _toggle(self):
        if self.running:
            elapsed = time.perf_counter() - self.start_time
            self.running = False
            self.toggle_btn.config(text="Старт", bg=ACCENT)
            entry = add_entry(elapsed)
            self._show_saved(entry)
        else:
            self.comment_frame.pack_forget()
            self.saved_label.config(text="")
            self.start_time = time.perf_counter()
            self.running = True
            self.toggle_btn.config(text="Стоп", bg=DANGER)
            self._tick()

    def _tick(self):
        if self.running:
            elapsed = time.perf_counter() - self.start_time
            self.time_canvas.itemconfig(self.time_text, text=f"{elapsed:.1f} сек")
            self.after(100, self._tick)

    def _show_saved(self, entry: dict):
        self.last_entry_id = entry["id"]
        self.saved_label.config(text=f"✓ Сохранено в дневник: {entry['seconds']} сек")

        self.comment_entry.delete(0, tk.END)
        self.comment_frame.pack(pady=(6, 0))

        if self.diary_refresh:
            self.diary_refresh()

    def _save_comment(self):
        if self.last_entry_id is None:
            return
        update_comment(self.last_entry_id, self.comment_entry.get().strip())
        self.comment_frame.pack_forget()
        if self.diary_refresh:
            self.diary_refresh()

    def _skip_comment(self):
        self.comment_frame.pack_forget()


if __name__ == "__main__":
    app = ControlPauseApp()
    app.mainloop()
