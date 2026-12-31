import io
from decimal import Decimal
from typing import Any

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

# Палитра в стиле iOS / Apple Dark (сочные, но мягкие акценты)
PALETTE = [
    "#0A84FF",  # iOS Blue (основной акцент)
    "#30D158",  # iOS Green (успех / доходы)
    "#FF9F0A",  # iOS Orange
    "#BF5AF2",  # iOS Purple
    "#FF375F",  # iOS Pink/Red
    "#64D2FF",  # Cyan
    "#FFD60A",  # Yellow
    "#8E8E93",  # Neutral Gray (для «Прочее»)
]


def _fmt_rub(value: str | Decimal | float | int) -> str:
    amount = Decimal(str(value))
    if amount == amount.to_integral_value():
        formatted = f"{int(amount):,}".replace(",", " ")
    else:
        formatted = f"{amount:,.2f}".replace(",", " ")
    return f"{formatted} ₽"


def render_expenses_donut(
    items: list[dict[str, Any]],
    total: str | Decimal,
    title: str,
) -> bytes:
    bg_color = "#121215"  # Глубокий тёмный фон карточки
    fg_color = "#F5F5F7"  # Основной белый текст
    muted_color = "#8E8E93"  # Вторичный серый текст

    plt.rcParams["font.sans-serif"] = ["DejaVu Sans", "Arial", "sans-serif"]

    fig = plt.figure(figsize=(8.2, 4.4), dpi=200)
    fig.patch.set_facecolor(bg_color)

    # Левая часть — пончик, правая — кастомная легенда
    ax_chart = fig.add_axes([0.03, 0.08, 0.44, 0.76])
    ax_legend = fig.add_axes([0.50, 0.08, 0.47, 0.76])

    ax_chart.set_facecolor(bg_color)
    ax_legend.set_facecolor(bg_color)
    ax_legend.axis("off")

    # Сортируем и сворачиваем хвост после топ-6 в «Прочее»
    sorted_items = sorted(items, key=lambda x: Decimal(str(x["total"])), reverse=True)
    if len(sorted_items) > 7:
        top = sorted_items[:6]
        rest_sum = sum(Decimal(str(x["total"])) for x in sorted_items[6:])
        top.append({"category_name": "Прочее", "total": str(rest_sum)})
        sorted_items = top

    values = [float(Decimal(str(x["total"]))) for x in sorted_items]
    raw_totals = [Decimal(str(x["total"])) for x in sorted_items]
    labels = [x["category_name"] for x in sorted_items]
    colors = [
        "#636366" if lbl == "Прочее" else PALETTE[i % (len(PALETTE) - 1)]
        for i, lbl in enumerate(labels)
    ]

    ax_chart.pie(
        values,
        colors=colors,
        startangle=90,
        counterclock=False,
        wedgeprops={
            "width": 0.34,
            "edgecolor": bg_color,
            "linewidth": 3,
        },
    )
    ax_chart.set_aspect("equal")

    # Текст в центре кольца
    ax_chart.text(
        0,
        0.11,
        "Всего расходов",
        ha="center",
        va="center",
        fontsize=9.5,
        color=muted_color,
    )
    total_str = _fmt_rub(total)
    center_fontsize = 15 if len(total_str) <= 10 else 12.5
    ax_chart.text(
        0,
        -0.10,
        total_str,
        ha="center",
        va="center",
        fontsize=center_fontsize,
        fontweight="bold",
        color=fg_color,
    )

    # Заголовок сверху слева
    fig.text(
        0.05,
        0.90,
        title,
        ha="left",
        va="center",
        fontsize=14,
        fontweight="bold",
        color=fg_color,
    )

    # Аккуратная табличная легенда справа (точка + название + сумма ₽ + %)
    total_float = sum(values) or 1.0
    n = len(labels)
    step = min(0.135, 0.88 / max(n, 1))
    start_y = 0.5 + ((n - 1) * step) / 2

    for i, (lbl, val, raw_val, color) in enumerate(
        zip(labels, values, raw_totals, colors)
    ):
        y = start_y - i * step
        pct = val / total_float * 100
        short_lbl = lbl if len(lbl) <= 18 else f"{lbl[:17]}…"

        # Цветной маркер-точка
        ax_legend.scatter(
            [0.03],
            [y],
            s=75,
            color=color,
            transform=ax_legend.transAxes,
            zorder=3,
        )
        # Название категории
        ax_legend.text(
            0.09,
            y,
            short_lbl,
            transform=ax_legend.transAxes,
            ha="left",
            va="center",
            fontsize=10.5,
            fontweight="medium",
            color=fg_color,
        )
        # Сумма в рублях и доля справа
        pct_str = "<1%" if 0 < pct < 1 else f"{pct:.0f}%"
        ax_legend.text(
            0.98,
            y,
            f"{_fmt_rub(raw_val)}  ({pct_str})",
            transform=ax_legend.transAxes,
            ha="right",
            va="center",
            fontsize=10,
            color=muted_color,
        )

    buf = io.BytesIO()
    plt.savefig(buf, format="png", facecolor=bg_color, pad_inches=0.1)
    plt.close(fig)
    buf.seek(0)
    return buf.read()
