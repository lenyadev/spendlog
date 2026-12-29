import io
from decimal import Decimal
from typing import Any

import matplotlib

matplotlib.use("Agg")  # обязательный headless-бэкенд для Docker без GUI
import matplotlib.pyplot as plt

PALETTE = [
    "#38bdf8",
    "#818cf8",
    "#f472b6",
    "#fb923c",
    "#34d399",
    "#facc15",
    "#a78bfa",
    "#f87171",
]


def render_expenses_donut(
    items: list[dict[str, Any]],
    total: str | Decimal,
    title: str,
) -> bytes:
    fig, ax = plt.subplots(figsize=(7.5, 4.5), dpi=160)
    bg_color = "#18181b"
    fg_color = "#f4f4f5"
    fig.patch.set_facecolor(bg_color)
    ax.set_facecolor(bg_color)

    # Топ-7 категорий, остальное сворачиваем в «Прочее»
    sorted_items = sorted(items, key=lambda x: Decimal(str(x["total"])), reverse=True)
    if len(sorted_items) > 7:
        top = sorted_items[:7]
        rest_sum = sum(Decimal(str(x["total"])) for x in sorted_items[7:])
        top.append({"category_name": "Прочее", "total": str(rest_sum)})
        sorted_items = top

    values = [float(Decimal(str(x["total"]))) for x in sorted_items]
    labels = [x["category_name"] for x in sorted_items]
    colors = [PALETTE[i % len(PALETTE)] for i in range(len(values))]

    wedges, _ = ax.pie(
        values,
        colors=colors,
        startangle=90,
        counterclock=False,
        wedgeprops={"width": 0.38, "edgecolor": bg_color, "linewidth": 2},
    )

    # Итоговая сумма в центре пончика
    ax.text(
        0,
        0.06,
        "Всего",
        ha="center",
        va="center",
        fontsize=10,
        color="#a1a1aa",
    )
    ax.text(
        0,
        -0.12,
        f"{total}",
        ha="center",
        va="center",
        fontsize=14,
        fontweight="bold",
        color=fg_color,
    )

    total_float = sum(values) or 1.0
    legend_labels = [
        f"{lbl} — {val:,.0f} ({val / total_float * 100:.0f}%)"
        for lbl, val in zip(labels, values)
    ]
    legend = ax.legend(
        wedges,
        legend_labels,
        loc="center left",
        bbox_to_anchor=(0.95, 0.5),
        frameon=False,
        fontsize=9.5,
    )
    for text in legend.get_texts():
        text.set_color(fg_color)

    ax.set_title(title, color=fg_color, fontsize=13, fontweight="bold", pad=12)

    buf = io.BytesIO()
    plt.savefig(buf, format="png", bbox_inches="tight", facecolor=bg_color)
    plt.close(fig)
    buf.seek(0)
    return buf.read()
