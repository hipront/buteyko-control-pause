# Reference ranges for the Buteyko control pause, as commonly published by
# Buteyko clinics. Boundaries are inclusive on the lower end.
NORMS = [
    (0, 10, "Очень плохо", "#b0645f"),
    (10, 20, "Ниже нормы", "#bd8a5f"),
    (20, 40, "Удовлетворительно", "#af9c5f"),
    (40, 60, "Хорошо", "#6f9c74"),
    (60, float("inf"), "Отлично", "#6088a8"),
]


def classify(seconds: float) -> tuple[str, str]:
    """Returns (label, color) for the range the given CP value falls into."""
    for low, high, label, color in NORMS:
        if low <= seconds < high:
            return label, color
    return NORMS[-1][2], NORMS[-1][3]


def norms_table_text() -> str:
    lines = []
    for low, high, label, _color in NORMS:
        range_text = f"{low:g}+ сек" if high == float("inf") else f"{low:g}–{high:g} сек"
        lines.append(f"{range_text} — {label}")
    return "\n".join(lines)
