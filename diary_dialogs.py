import tkinter as tk
from tkinter import messagebox

from tkcalendar import DateEntry

from widgets import apply_icon, position_near

BG = "#f5f6f8"
FG = "#1c1d22"
MUTED_FG = "#8a8b93"
ACCENT = "#3366ff"


def open_custom_range_dialog(parent_win, on_apply, on_cancel):
    """on_apply(start_date, end_date) is called with datetime.date objects."""
    dialog = tk.Toplevel(parent_win)
    dialog.title("Свой период")
    dialog.configure(bg=BG)
    apply_icon(dialog)
    position_near(dialog, parent_win, width=300, height=180)
    dialog.resizable(False, False)

    tk.Label(dialog, text="От:", font=("Segoe UI", 10), bg=BG, fg=FG).grid(
        row=0, column=0, padx=(20, 8), pady=(20, 8), sticky="w"
    )
    start_entry = DateEntry(dialog, date_pattern="yyyy-mm-dd", width=12)
    start_entry.grid(row=0, column=1, pady=(20, 8))

    tk.Label(dialog, text="До:", font=("Segoe UI", 10), bg=BG, fg=FG).grid(
        row=1, column=0, padx=(20, 8), pady=8, sticky="w"
    )
    end_entry = DateEntry(dialog, date_pattern="yyyy-mm-dd", width=12)
    end_entry.grid(row=1, column=1, pady=8)

    def apply_range():
        start = start_entry.get_date()
        end = end_entry.get_date()
        if start > end:
            messagebox.showwarning(
                "Свой период", "Дата «От» должна быть раньше даты «До».", parent=dialog
            )
            return
        dialog.destroy()
        on_apply(start, end)

    def cancel():
        dialog.destroy()
        on_cancel()

    tk.Button(
        dialog, text="Применить", font=("Segoe UI", 9),
        bg=ACCENT, fg="white", relief="flat", command=apply_range
    ).grid(row=2, column=0, columnspan=2, pady=16, padx=(20, 0), sticky="w")

    dialog.protocol("WM_DELETE_WINDOW", cancel)


def open_comment_dialog(parent_win, current_text, on_save):
    """on_save(new_text) is called with the trimmed comment text."""
    dialog = tk.Toplevel(parent_win)
    dialog.title("Комментарий к замеру")
    dialog.configure(bg=BG)
    apply_icon(dialog)
    position_near(dialog, parent_win, width=420, height=280)
    dialog.minsize(420, 280)

    tk.Label(
        dialog, text="Комментарий:", font=("Segoe UI", 10), bg=BG, fg=FG
    ).pack(padx=16, pady=(16, 6), anchor="w")

    text_frame = tk.Frame(dialog, bg=BG)
    text_frame.pack(padx=16, fill="both", expand=True)
    text_widget = tk.Text(text_frame, font=("Segoe UI", 10), wrap="word", height=8)
    text_widget.pack(side="left", fill="both", expand=True)
    scrollbar = tk.Scrollbar(text_frame, command=text_widget.yview)
    scrollbar.pack(side="right", fill="y")
    text_widget.configure(yscrollcommand=scrollbar.set)
    text_widget.insert("1.0", current_text)
    text_widget.focus_set()

    def save():
        on_save(text_widget.get("1.0", "end").strip())
        dialog.destroy()

    btn_row = tk.Frame(dialog, bg=BG)
    btn_row.pack(pady=12)
    tk.Button(
        btn_row, text="Сохранить", font=("Segoe UI", 9),
        bg=ACCENT, fg="white", relief="flat", padx=10, command=save
    ).pack(side="left", padx=4)
    tk.Button(
        btn_row, text="Отмена", font=("Segoe UI", 9),
        bg="#ffffff", fg=MUTED_FG, relief="flat", padx=10, command=dialog.destroy
    ).pack(side="left", padx=4)
