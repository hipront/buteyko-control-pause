import tkinter as tk
from pathlib import Path
from tkinter import messagebox, ttk

from chart_view import ChartView
from cp_norms import classify
from diary_dialogs import open_comment_dialog, open_custom_range_dialog
from history_store import (
    PERIODS,
    best_ever,
    delete_entries,
    filter_by_period,
    filter_by_range,
    load_history,
    trend,
    update_comment,
)
from info_window import open_diary_info_window
from norms_table_window import open_norms_table_window
from widgets import apply_icon, position_near, resource_path

BG = "#f5f6f8"
FG = "#1c1d22"
MUTED_FG = "#8a8b93"
DANGER = "#e5484d"

TEST_MODE = Path(resource_path("TESTMODE")).exists()

CUSTOM_LABEL = "Свой период…"

SORT_KEYS = {
    "date": lambda e: (e["date"], e["time"]),
    "time": lambda e: (e["date"], e["time"]),
    "seconds": lambda e: e["seconds"],
    "comment": lambda e: e.get("comment", "").lower(),
}


def open_diary_window(app):
    if app.diary_window is not None and app.diary_window.winfo_exists():
        app.diary_window.lift()
        return

    win = tk.Toplevel(app)
    win.title("Дневник замеров")
    win.configure(bg=BG)
    position_near(win, app, width=560, height=700)
    win.minsize(560, 700)
    apply_icon(win)
    app.diary_window = win
    win.info_window = None
    win.norms_window = None

    sort_state = {"column": None, "reverse": False}
    filter_state = {"mode": "preset", "period": "30 дней", "start": None, "end": None}

    top_bar = tk.Frame(win, bg=BG)
    top_bar.pack(fill="x", padx=15, pady=(15, 5))

    tk.Label(top_bar, text="Период:", font=("Segoe UI", 10), bg=BG, fg=FG).pack(side="left")

    period_var = tk.StringVar(value="30 дней")
    period_menu = ttk.Combobox(
        top_bar, textvariable=period_var, values=list(PERIODS.keys()) + [CUSTOM_LABEL],
        state="readonly", width=14
    )
    period_menu.pack(side="left", padx=8)

    tk.Button(
        top_bar, text="ℹ", font=("Segoe UI", 9), width=3,
        bg="#ffffff", fg=FG, relief="flat",
        command=lambda: open_diary_info_window(win)
    ).pack(side="left")

    delete_btn = tk.Button(
        top_bar, text="Удалить выбранное", font=("Segoe UI", 9),
        bg=DANGER, fg="white", relief="flat", command=lambda: do_delete()
    )
    delete_btn.pack(side="right")

    tk.Button(
        top_bar, text="📊 Таблица Бутейко", font=("Segoe UI", 9),
        bg="#ffffff", fg=FG, relief="flat",
        command=lambda: open_norms_table_window(win)
    ).pack(side="right", padx=(0, 8))

    if TEST_MODE:
        from test_tools import open_add_test_entry_dialog
        test_bar = tk.Frame(win, bg="#fff8e1")
        test_bar.pack(fill="x", padx=15, pady=(0, 5))
        tk.Button(
            test_bar, text="🧪 Добавить тестовую запись", font=("Segoe UI", 9),
            bg="#fff8e1", fg=FG, relief="flat",
            command=lambda: open_add_test_entry_dialog(win, refresh)
        ).pack(side="left")

    table_frame = tk.Frame(win, bg=BG)
    table_frame.pack(fill="x", padx=15, pady=5)

    columns = ("date", "time", "seconds", "comment")
    tree = ttk.Treeview(table_frame, columns=columns, show="headings", selectmode="extended", height=10)
    tree.heading("date", text="Дата", command=lambda: sort_by("date"))
    tree.heading("time", text="Время", command=lambda: sort_by("time"))
    tree.heading("seconds", text="КП, сек", command=lambda: sort_by("seconds"))
    tree.heading("comment", text="Комментарий", command=lambda: sort_by("comment"))
    tree.column("date", width=100, anchor="center")
    tree.column("time", width=70, anchor="center")
    tree.column("seconds", width=80, anchor="center")
    tree.column("comment", width=200, anchor="w")

    table_scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=tree.yview)
    tree.configure(yscrollcommand=table_scrollbar.set)
    tree.pack(side="left", fill="x", expand=True)
    table_scrollbar.pack(side="right", fill="y")

    tk.Label(
        win, text="Дважды кликните по строке, чтобы добавить или изменить комментарий",
        font=("Segoe UI", 8), bg=BG, fg=MUTED_FG
    ).pack(padx=15, anchor="w")

    stats_label = tk.Label(win, text="", font=("Segoe UI", 9), bg=BG, fg=MUTED_FG)
    stats_label.pack(pady=(4, 0))

    category_label = tk.Label(win, text="", font=("Segoe UI", 9, "bold"), bg=BG)
    category_label.pack(pady=(0, 0))

    best_label = tk.Label(win, text="", font=("Segoe UI", 9), bg=BG, fg=FG)
    best_label.pack(pady=(2, 8))

    chart_bar = tk.Frame(win, bg=BG)
    chart_bar.pack(fill="x", padx=15)
    tk.Label(chart_bar, text="График:", font=("Segoe UI", 9), bg=BG, fg=MUTED_FG).pack(side="left")

    SCALE_LABELS = {"По дням": "day", "По неделям": "week", "По месяцам": "month"}
    scale_var = tk.StringVar(value="По дням")
    scale_menu = ttk.Combobox(
        chart_bar, textvariable=scale_var, values=list(SCALE_LABELS.keys()),
        state="readonly", width=11
    )
    scale_menu.pack(side="left", padx=8)

    chart_frame = tk.Frame(win, bg=BG)
    chart_frame.pack(fill="both", expand=True, padx=15, pady=(5, 15))
    chart = ChartView(chart_frame)
    chart.widget.pack(fill="both", expand=True)

    def sort_by(column):
        if sort_state["column"] == column:
            sort_state["reverse"] = not sort_state["reverse"]
        else:
            sort_state["column"] = column
            sort_state["reverse"] = False
        refresh()

    def period_history_of(full_history):
        if filter_state["mode"] == "custom":
            return filter_by_range(full_history, filter_state["start"], filter_state["end"])
        return filter_by_period(full_history, filter_state["period"])

    def on_period_selected(_event=None):
        if period_var.get() == CUSTOM_LABEL:
            open_custom_range_dialog(win, on_range_applied, on_range_cancelled)
        else:
            filter_state["mode"] = "preset"
            filter_state["period"] = period_var.get()
            refresh()

    def on_range_applied(start, end):
        filter_state["mode"] = "custom"
        filter_state["start"] = start.isoformat()
        filter_state["end"] = end.isoformat()
        period_var.set(f"{start.strftime('%d.%m.%y')}–{end.strftime('%d.%m.%y')}")
        refresh()

    def on_range_cancelled():
        if filter_state["mode"] != "custom":
            period_var.set(filter_state["period"])

    def refresh(*_):
        full_history = load_history()
        history = period_history_of(full_history)

        if sort_state["column"]:
            history = sorted(
                history, key=SORT_KEYS[sort_state["column"]], reverse=sort_state["reverse"]
            )
        else:
            history = list(reversed(history))

        tree.delete(*tree.get_children())
        for entry in history:
            tree.insert(
                "", "end", iid=entry["id"],
                values=(entry["date"], entry["time"], entry["seconds"], entry.get("comment", ""))
            )

        period_history = period_history_of(full_history)
        _update_stats(full_history, period_history)
        chart.update(period_history, scale=SCALE_LABELS[scale_var.get()])

    def _update_stats(full_history, period_history):
        if period_history:
            avg = sum(e["seconds"] for e in period_history) / len(period_history)
            trend_text = ""
            if filter_state["mode"] == "preset":
                trend_diff = trend(full_history, filter_state["period"])
                if trend_diff is not None:
                    if trend_diff > 0.5:
                        trend_text = f"  ↑ +{trend_diff:.1f} сек к прошлому периоду"
                    elif trend_diff < -0.5:
                        trend_text = f"  ↓ {trend_diff:.1f} сек к прошлому периоду"
                    else:
                        trend_text = "  → стабильно"
            stats_label.config(
                text=f"Среднее за период: {avg:.1f} сек ({len(period_history)} замеров){trend_text}"
            )
            label, color = classify(avg)
            category_label.config(text=f"Категория по Бутейко (среднее за период): {label}", fg=color)
        else:
            stats_label.config(text="Нет замеров за выбранный период")
            category_label.config(text="")

        record = best_ever(full_history)
        if record:
            record_label, record_color = classify(record["seconds"])
            best_label.config(
                text=(
                    f"🏆 Лучший результат за всё время: {record['seconds']} сек "
                    f"({record['date']}) — {record_label}"
                ),
                fg=record_color
            )
        else:
            best_label.config(text="")

    def do_delete():
        selected = tree.selection()
        if not selected:
            messagebox.showinfo("Дневник замеров", "Сначала выберите строки для удаления.")
            return

        all_visible = set(tree.get_children())
        if set(selected) == all_visible and len(selected) > 1:
            message = (
                f"Вы удаляете ВСЕ {len(selected)} замер(ов) за выбранный период.\n\n"
                "Это действие нельзя отменить. Продолжить?"
            )
        elif len(selected) > 1:
            message = f"Удалить {len(selected)} замер(ов)?\n\nЭто действие нельзя отменить."
        else:
            message = "Удалить этот замер?"

        if not messagebox.askyesno("Дневник замеров", message, icon="warning"):
            return
        delete_entries(set(selected))
        refresh()

    def do_edit_comment(_event):
        selected = tree.selection()
        if not selected:
            return
        entry_id = selected[0]
        current = tree.set(entry_id, "comment")

        def on_save(new_text):
            update_comment(entry_id, new_text)
            refresh()

        open_comment_dialog(win, current, on_save)

    tree.bind("<Double-1>", do_edit_comment)
    period_menu.bind("<<ComboboxSelected>>", on_period_selected)
    scale_menu.bind("<<ComboboxSelected>>", refresh)
    refresh()

    # lets the main window push a live update into this diary while it's open,
    # e.g. right after a new measurement is saved.
    app.diary_refresh = refresh

    def on_close():
        app.diary_refresh = None
        win.destroy()

    win.protocol("WM_DELETE_WINDOW", on_close)
