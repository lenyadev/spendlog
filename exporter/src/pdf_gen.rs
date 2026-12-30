use anyhow::{Context, Result};
use genpdf::elements::{
    Break, CellDecorator, LinearLayout, PaddedElement, Paragraph, StyledElement, TableLayout,
};
use genpdf::fonts::{FontData, FontFamily};
use genpdf::render::Area;
use genpdf::style::{Color, Style};
use genpdf::{Alignment, Document, Element, Margins, Position, SimplePageDecorator};

use crate::models::ExportRequest;

const FONT_REGULAR: &[u8] = include_bytes!("../assets/fonts/Inter-Regular.ttf");
const FONT_BOLD: &[u8] = include_bytes!("../assets/fonts/Inter-Bold.ttf");

#[derive(Clone, Default)]
struct ThinRowBorder;

impl CellDecorator for ThinRowBorder {
    fn decorate_cell(
        &mut self,
        _column: usize,
        _row: usize,
        _has_more: bool,
        area: Area<'_>,
        _style: Style,
    ) {
        let style = Style::new().with_color(Color::Rgb(220, 224, 230));
        let size = area.size();
        area.draw_line(
            vec![
                Position::new(0, size.height),
                Position::new(size.width, size.height),
            ],
            style,
        );
    }
}

pub fn generate_pdf(data: &ExportRequest) -> Result<Vec<u8>> {
    let regular = FontData::new(FONT_REGULAR.to_vec(), None)
        .context("Не удалось загрузить Inter-Regular.ttf")?;
    let bold =
        FontData::new(FONT_BOLD.to_vec(), None).context("Не удалось загрузить Inter-Bold.ttf")?;

    let font_family = FontFamily {
        regular: regular.clone(),
        bold: bold.clone(),
        italic: regular,
        bold_italic: bold,
    };

    let mut doc = Document::new(font_family);
    doc.set_title(&data.title);
    doc.set_minimal_conformance();
    doc.set_font_size(10);

    let mut decorator = SimplePageDecorator::new();
    decorator.set_margins(Margins::trbl(15, 15, 15, 15));
    doc.set_page_decorator(decorator);

    render_header(&mut doc, data);
    render_summary(&mut doc, data);
    render_categories(&mut doc, data);
    render_transactions(&mut doc, data);

    let mut buf = Vec::new();
    doc.render(&mut buf)
        .context("Ошибка рендеринга PDF-документа")?;
    Ok(buf)
}

fn format_money(val: f64, sign: &str) -> String {
    let raw = format!("{:.2}", val.abs());
    let (int_part, frac_part) = raw.split_once('.').unwrap_or((&raw, "00"));
    let grouped: String = int_part
        .chars()
        .rev()
        .enumerate()
        .flat_map(|(i, c)| (i > 0 && i % 3 == 0).then_some(' ').into_iter().chain([c]))
        .collect::<Vec<_>>()
        .into_iter()
        .rev()
        .collect();
    format!("{sign}{grouped}.{frac_part} ₽")
}

fn clean_table(weights: Vec<usize>) -> TableLayout {
    let mut table = TableLayout::new(weights);
    table.set_cell_decorator(ThinRowBorder);
    table
}

fn cell(text: &str, style: Style, align: Alignment) -> impl Element + 'static {
    let mut p = Paragraph::new(text);
    p.set_alignment(align);
    PaddedElement::new(
        StyledElement::new(p, style),
        Margins::trbl(2.8, 2.0, 2.8, 2.0),
    )
}

fn render_header(doc: &mut Document, data: &ExportRequest) {
    let title_style = Style::new().bold().with_font_size(18);
    let muted_style = Style::new()
        .with_font_size(9)
        .with_color(Color::Rgb(110, 110, 115));

    doc.push(StyledElement::new(Paragraph::new(&data.title), title_style));
    doc.push(Break::new(0.2));
    doc.push(StyledElement::new(
        Paragraph::new(format!(
            "Период: {}  •  Сформировано: {}",
            data.period, data.generated_at
        )),
        muted_style,
    ));
    doc.push(Break::new(1.0));
}

fn render_summary(doc: &mut Document, data: &ExportRequest) {
    let mut table = TableLayout::new(vec![1, 1, 1]);
    let label_style = Style::new()
        .with_font_size(9)
        .with_color(Color::Rgb(110, 110, 115));
    let val_style = Style::new().bold().with_font_size(12);
    let bal_sign = if data.summary.balance < 0.0 { "-" } else { "" };

    let kpis = [
        ("Доходы", format_money(data.summary.total_income, "+")),
        ("Расходы", format_money(data.summary.total_expense, "-")),
        ("Баланс", format_money(data.summary.balance, bal_sign)),
    ];

    let mut row = table.row();
    for (label, value) in kpis {
        let mut box_col = LinearLayout::vertical();
        box_col.push(StyledElement::new(Paragraph::new(label), label_style));
        box_col.push(StyledElement::new(Paragraph::new(value), val_style));
        row.push_element(box_col);
    }
    let _ = row.push();

    doc.push(table);
    doc.push(Break::new(1.1));
}

fn render_categories(doc: &mut Document, data: &ExportRequest) {
    if data.summary.by_category.is_empty() {
        return;
    }

    doc.push(StyledElement::new(
        Paragraph::new("Расходы по категориям"),
        Style::new().bold().with_font_size(12),
    ));
    doc.push(Break::new(0.3));

    let mut table = clean_table(vec![6, 3, 2]);
    let row_style = Style::new().with_font_size(9);
    let muted = Style::new()
        .with_font_size(9)
        .with_color(Color::Rgb(110, 110, 115));

    for cat in &data.summary.by_category {
        let mut row = table.row();
        row.push_element(cell(&cat.category, row_style, Alignment::Left));
        row.push_element(cell(
            &format_money(cat.amount, ""),
            row_style,
            Alignment::Right,
        ));
        row.push_element(cell(
            &format!("{:.1}%", cat.share_percent),
            muted,
            Alignment::Right,
        ));
        let _ = row.push();
    }

    doc.push(table);
    doc.push(Break::new(1.1));
}

fn render_transactions(doc: &mut Document, data: &ExportRequest) {
    doc.push(StyledElement::new(
        Paragraph::new("Операции"),
        Style::new().bold().with_font_size(12),
    ));
    doc.push(Break::new(0.3));

    let mut table = clean_table(vec![2, 3, 5, 2]);
    let head_style = Style::new()
        .bold()
        .with_font_size(9)
        .with_color(Color::Rgb(110, 110, 115));

    let mut header = table.row();
    header.push_element(cell("Дата", head_style, Alignment::Left));
    header.push_element(cell("Категория", head_style, Alignment::Left));
    header.push_element(cell("Описание", head_style, Alignment::Left));
    header.push_element(cell("Сумма", head_style, Alignment::Right));
    let _ = header.push();

    let row_style = Style::new().with_font_size(9);
    let income_style = Style::new()
        .bold()
        .with_font_size(9)
        .with_color(Color::Rgb(22, 163, 74));

    for tx in &data.transactions {
        let is_expense = tx.kind == "expense";
        let signed = format_money(tx.amount, if is_expense { "-" } else { "+" });
        let amount_style = if is_expense { row_style } else { income_style };

        let mut row = table.row();
        row.push_element(cell(&tx.date, row_style, Alignment::Left));
        row.push_element(cell(&tx.category, row_style, Alignment::Left));
        row.push_element(cell(&tx.description, row_style, Alignment::Left));
        row.push_element(cell(&signed, amount_style, Alignment::Right));
        let _ = row.push();
    }

    doc.push(table);
}
