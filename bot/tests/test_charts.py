from decimal import Decimal

from bot.services.charts import render_expenses_donut

PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"


def test_render_expenses_donut_returns_valid_png():
    items = [
        {"category_name": "Продукты", "total": "12500.00"},
        {"category_name": "Кафе", "total": "4300.50"},
        {"category_name": "Транспорт", "total": "2100.00"},
    ]
    png_bytes = render_expenses_donut(
        items=items,
        total=Decimal("18900.50"),
        title="Расходы за 30 дн.",
    )
    assert isinstance(png_bytes, bytes)
    assert png_bytes.startswith(PNG_SIGNATURE)
    assert len(png_bytes) > 1000


def test_render_expenses_donut_groups_more_than_7_categories():
    items = [
        {"category_name": f"Категория {i}", "total": str(1000 * i)}
        for i in range(1, 11)
    ]
    png_bytes = render_expenses_donut(
        items=items,
        total="55000.00",
        title="Много категорий",
    )
    assert png_bytes.startswith(PNG_SIGNATURE)
