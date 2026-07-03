import tkinter as tk

from widgets import apply_icon, position_near

BG = "#f5f6f8"
FG = "#1c1d22"
MUTED_FG = "#8a8b93"

APP_VERSION = "1.0.0"
LICENSE_TEXT = (
    f"Версия {APP_VERSION} — распространяется бесплатно.\n"
    "Перепродажа и коммерческое распространение запрещены.\n\n"
    "© 2026 Developed by @hipront"
)

USAGE_TEXT = (
    "1. Нажмите «Старт» — начнётся отсчёт времени.\n"
    "2. Нажмите «Стоп» в момент первого желания вдохнуть — результат "
    "автоматически сохранится в дневник.\n"
    "3. При желании впишите комментарий (например, «после сна», «после еды») "
    "и нажмите «Сохранить».\n"
    "4. Повторное нажатие «Старт» начинает новый, отдельный замер.\n"
    "5. Кнопка «Дневник» открывает историю всех замеров с графиком и "
    "фильтром по периоду."
)

METHOD_TEXT = (
    "Контрольная пауза (КП) — простой показатель дыхательной системы по "
    "методу Бутейко.\n\n"
    "Как замерять:\n"
    "1. Сядьте, расслабьтесь, дышите спокойно 3–4 минуты.\n"
    "2. Сделайте обычный, не глубокий выдох.\n"
    "3. Зажмите нос пальцами и запустите замер.\n"
    "4. Остановите на первом ощутимом желании вдохнуть — не терпите через силу.\n"
    "5. Сделайте вдох через нос, дыхание должно быстро вернуться к норме.\n\n"
    "КП обычно измеряют утром натощак, в одно и то же время — так результаты "
    "сравнимы день ото дня."
)


def open_info_window(app):
    if app.info_window is not None and app.info_window.winfo_exists():
        app.info_window.lift()
        return

    win = tk.Toplevel(app)
    win.title("Информация")
    win.configure(bg=BG)
    win.resizable(False, False)
    position_near(win, app, width=420, height=620)
    apply_icon(win)
    app.info_window = win

    tk.Label(
        win, text=LICENSE_TEXT, font=("Segoe UI", 8), bg=BG, fg=MUTED_FG, justify="center"
    ).pack(side="bottom", pady=(4, 14))

    tk.Label(
        win, text="Как пользоваться программой", font=("Segoe UI", 12, "bold"), bg=BG, fg=FG
    ).pack(pady=(18, 6), padx=20, anchor="w")
    tk.Label(
        win, text=USAGE_TEXT, font=("Segoe UI", 10), bg=BG, fg=FG,
        justify="left", wraplength=380
    ).pack(padx=20, anchor="w")

    tk.Label(
        win, text="Методика контрольной паузы (Бутейко)", font=("Segoe UI", 12, "bold"), bg=BG, fg=FG
    ).pack(pady=(20, 6), padx=20, anchor="w")
    tk.Label(
        win, text=METHOD_TEXT, font=("Segoe UI", 10), bg=BG, fg=FG,
        justify="left", wraplength=380
    ).pack(padx=20, anchor="w")


DIARY_INFO_TEXT = (
    "Период — фильтр 7 дней / 30 дней / всё время для таблицы и графика.\n"
    "Пункт «Свой период…» открывает выбор точных дат «от» и «до» по календарю.\n\n"
    "Клик по заголовку любого столбца (Дата, Время, КП или Комментарий) — "
    "сортировка таблицы по этому столбцу, клик ещё раз — в обратную сторону.\n\n"
    "Двойной клик по строке — добавить или изменить комментарий к замеру.\n\n"
    "Выделите одну или несколько строк и нажмите «Удалить выбранное», чтобы "
    "убрать лишние замеры. При удалении нескольких записей сразу появится "
    "дополнительное предупреждение — это действие нельзя отменить.\n\n"
    "Категория по Бутейко — показывает, в какой диапазон нормативов попадает "
    "СРЕДНЕЕ значение за выбранный период (см. кнопку «📊 Таблица Бутейко»), "
    "а не последний отдельный замер.\n\n"
    "🏆 рядом со средним — ваш лучший ОТДЕЛЬНЫЙ результат за всё время "
    "(независимо от периода), с его собственной категорией по Бутейко.\n\n"
    "↑ / ↓ рядом со средним — показывает, растёт или снижается КП по "
    "сравнению с таким же по длине предыдущим периодом (недоступно для "
    "«Всё время» и «Свой период…»)."
)


def open_diary_info_window(diary_win):
    if getattr(diary_win, "info_window", None) is not None and diary_win.info_window.winfo_exists():
        diary_win.info_window.lift()
        return

    win = tk.Toplevel(diary_win)
    win.title("Информация о дневнике")
    win.configure(bg=BG)
    win.resizable(False, False)
    apply_icon(win)
    diary_win.info_window = win

    tk.Label(
        win, text="Возможности дневника", font=("Segoe UI", 12, "bold"), bg=BG, fg=FG
    ).pack(pady=(18, 8), padx=20, anchor="w")
    tk.Label(
        win, text=DIARY_INFO_TEXT, font=("Segoe UI", 10), bg=BG, fg=FG,
        justify="left", wraplength=360
    ).pack(padx=20, pady=(0, 20), anchor="w")

    win.update_idletasks()
    position_near(win, diary_win, width=400, height=win.winfo_reqheight())
