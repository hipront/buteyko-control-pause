from collections import defaultdict
from datetime import datetime, timedelta

from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure


def _group_key(date_str: str, scale: str) -> tuple[str, str]:
    """Returns (sort_key, label) for the given date under the requested scale."""
    if scale == "week":
        d = datetime.strptime(date_str, "%Y-%m-%d")
        monday = d - timedelta(days=d.weekday())
        key = monday.strftime("%Y-%m-%d")
        return key, f"нед. {monday.strftime('%d.%m')}"
    if scale == "month":
        key = date_str[:7]
        d = datetime.strptime(key, "%Y-%m")
        return key, d.strftime("%m.%Y")
    return date_str, date_str


class ChartView:
    """Line chart of average control pause, embedded in a Tk parent.

    `scale` groups points by "day" (default), "week" (Monday of the week) or
    "month", averaging all measurements that fall into the same bucket.
    """

    def __init__(self, parent):
        self.figure = Figure(figsize=(5, 2.6), dpi=100)
        self.axes = self.figure.add_subplot(111)
        self.canvas = FigureCanvasTkAgg(self.figure, master=parent)
        self.widget = self.canvas.get_tk_widget()

    def update(self, history: list[dict], scale: str = "day"):
        self.axes.clear()

        if history:
            by_key = defaultdict(list)
            labels = {}
            for entry in history:
                key, label = _group_key(entry["date"], scale)
                by_key[key].append(entry["seconds"])
                labels[key] = label
            keys = sorted(by_key)
            averages = [sum(by_key[key]) / len(by_key[key]) for key in keys]
            x_labels = [labels[key] for key in keys]

            self.axes.plot(x_labels, averages, marker="o", color="#3366ff")
            self.axes.set_ylabel("КП, сек")
            tick_step = max(1, len(x_labels) // 8)
            self.axes.set_xticks(x_labels[::tick_step])
            self.axes.tick_params(axis="x", rotation=45, labelsize=8)
            self.axes.grid(True, color="#d0d0d0", linewidth=0.6)
            self.axes.set_axisbelow(True)
        else:
            self.axes.text(0.5, 0.5, "Пока нет данных", ha="center", va="center")
            self.axes.set_xticks([])
            self.axes.set_yticks([])

        self.figure.tight_layout()
        self.canvas.draw()
