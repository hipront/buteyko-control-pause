import tkinter as tk
from tkinter import messagebox

from tkcalendar import DateEntry

from history_store import add_entry_on_date
from widgets import apply_icon, position_near

BG = "#fff8e1"
FG = "#1c1d22"
ACCENT = "#3366ff"


def open_add_test_entry_dialog(diary_win, on_added):
    dialog = tk.Toplevel(diary_win)
    dialog.title("Добавить тестовую запись")
    dialog.configure(bg=BG)
    apply_icon(dialog)
    position_near(dialog, diary_win, width=320, height=320)
    dialog.resizable(False, False)

    tk.Label(
        dialog, text="🧪 Тестовая запись (не настоящий замер)",
        font=("Segoe UI", 9, "bold"), bg=BG, fg=FG, wraplength=280
    ).pack(pady=(16, 10), padx=20)

    tk.Label(dialog, text="Дата:", font=("Segoe UI", 10), bg=BG, fg=FG).pack(anchor="w", padx=20)
    date_entry = DateEntry(dialog, date_pattern="yyyy-mm-dd", width=14)
    date_entry.pack(padx=20, pady=(2, 10), anchor="w")

    tk.Label(dialog, text="Время (ЧЧ:ММ):", font=("Segoe UI", 10), bg=BG, fg=FG).pack(anchor="w", padx=20)
    time_entry = tk.Entry(dialog, font=("Segoe UI", 10), width=10)
    time_entry.insert(0, "09:00")
    time_entry.pack(padx=20, pady=(2, 10), anchor="w")

    tk.Label(dialog, text="КП, сек:", font=("Segoe UI", 10), bg=BG, fg=FG).pack(anchor="w", padx=20)
    seconds_entry = tk.Entry(dialog, font=("Segoe UI", 10), width=10)
    seconds_entry.pack(padx=20, pady=(2, 10), anchor="w")

    tk.Label(dialog, text="Комментарий:", font=("Segoe UI", 10), bg=BG, fg=FG).pack(anchor="w", padx=20)
    comment_entry = tk.Entry(dialog, font=("Segoe UI", 10), width=28)
    comment_entry.pack(padx=20, pady=(2, 10), anchor="w")

    def save():
        try:
            seconds = float(seconds_entry.get().replace(",", "."))
        except ValueError:
            messagebox.showwarning("Тестовая запись", "КП должно быть числом.", parent=dialog)
            return
        time_str = time_entry.get().strip() or "09:00"
        add_entry_on_date(date_entry.get_date().isoformat(), time_str, seconds, comment_entry.get().strip())
        dialog.destroy()
        on_added()

    tk.Button(
        dialog, text="Добавить", font=("Segoe UI", 9),
        bg=ACCENT, fg="white", relief="flat", padx=10, command=save
    ).pack(pady=10)
