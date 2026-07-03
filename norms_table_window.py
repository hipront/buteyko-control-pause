import tkinter as tk

from cp_norms import NORMS, classify
from history_store import best_ever, load_history
from widgets import apply_icon, position_near

BG = "#f5f6f8"
FG = "#1c1d22"
MUTED_FG = "#8a8b93"
HIGHLIGHT_BG = "#dce8f5"


def open_norms_table_window(parent_win):
    if getattr(parent_win, "norms_window", None) is not None and parent_win.norms_window.winfo_exists():
        parent_win.norms_window.lift()
        return

    win = tk.Toplevel(parent_win)
    win.title("Таблица нормативов КП (Бутейко)")
    win.configure(bg=BG)
    win.resizable(False, False)
    position_near(win, parent_win, width=440, height=340)
    apply_icon(win)
    parent_win.norms_window = win

    tk.Label(
        win, text="Нормативы контрольной паузы", font=("Segoe UI", 12, "bold"), bg=BG, fg=FG
    ).pack(pady=(18, 4), padx=20, anchor="w")

    record = best_ever(load_history())
    record_category = classify(record["seconds"])[0] if record else None

    for low, high, label, color in NORMS:
        is_record_row = label == record_category
        row_bg = HIGHLIGHT_BG if is_record_row else BG
        weight = "bold" if is_record_row else "normal"

        row = tk.Frame(win, bg=row_bg)
        row.pack(fill="x", padx=20, pady=3)

        range_text = f"{low:g}+ сек" if high == float("inf") else f"{low:g}–{high:g} сек"
        tk.Label(
            row, text=range_text, font=("Segoe UI", 10), width=12,
            bg=row_bg, fg=color, anchor="w"
        ).pack(side="left")
        tk.Label(
            row, text=label, font=("Segoe UI", 10, weight), bg=row_bg, fg=FG, anchor="w"
        ).pack(side="left")

        if is_record_row:
            tk.Label(
                row, text=f"← ваш рекорд ({record['seconds']} сек)",
                font=("Segoe UI", 9, "italic"), bg=row_bg, fg=MUTED_FG
            ).pack(side="right")

    if record is None:
        tk.Label(
            win, text="Сделайте хотя бы один замер, чтобы увидеть свой результат в таблице.",
            font=("Segoe UI", 9), bg=BG, fg=MUTED_FG, wraplength=340, justify="left"
        ).pack(padx=20, pady=(12, 0), anchor="w")
