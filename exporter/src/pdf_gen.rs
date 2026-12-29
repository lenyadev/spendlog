use anyhow::{Context, Result};
use genpdf::elements::{Break, Paragraph, StyledElement, TableLayout};
use genpdf::fonts::{FontData, FontFamily};
use genpdf::style::{Color, Style};
use genpdf::{Alignment, Document, Margins, SimplePageDecorator};

use crate::models::ExportRequest;

const FONT_REGULAR: &[u8] = include_bytes!("../assets/fonts/Inter-Regular.ttf");
const FONT_BOLD: &[u8] = include_bytes!("../assets/fonts/Inter-Bold.ttf");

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
    render_transactions(&mut doc, data);

    let mut buf = Vec::new();
    doc.render(&mut buf)
        .context("Ошибка рендеринга PDF-документа")?;
    Ok(buf)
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

    let kpis = [
        ("Доходы", format!("+{:.2}", data.summary.total_income)),
        ("Расходы", format!("-{:.2}", data.summary.total_expense)),
        ("Баланс", format!("{:.2}", data.summary.balance)),
    ];

    let mut row = table.row();
    for (label, value) in kpis {
        let mut cell = genpdf::elements::LinearLayout::vertical();
        cell.push(StyledElement::new(Paragraph::new(label), label_style));
        cell.push(StyledElement::new(Paragraph::new(value), val_style));
        row.push_element(cell);
    }
    let _ = row.push();

    doc.push(table);
    doc.push(Break::new(1.2));
}

fn render_transactions(doc: &mut Document, data: &ExportRequest) {
    doc.push(StyledElement::new(
        Paragraph::new("Операции"),
        Style::new().bold().with_font_size(12),
    ));
    doc.push(Break::new(0.4));

    // Пропорции колонок: Дата (2), Категория (3), Описание (5), Сумма (2)
    let mut table = TableLayout::new(vec![2, 3, 5, 2]);
    table.set_cell_decorator(genpdf::elements::FrameCellDecorator::new(
        false, true, false,
    ));

    let head_style = Style::new().bold().with_font_size(9);
    let mut header = table.row();
    for (title, align) in [
        ("Дата", Alignment::Left),
        ("Категория", Alignment::Left),
        ("Описание", Alignment::Left),
        ("Сумма", Alignment::Right),
    ] {
        let mut p = Paragraph::new(title);
        p.set_alignment(align);
        header.push_element(StyledElement::new(p, head_style));
    }
    let _ = header.push();

    let row_style = Style::new().with_font_size(9);
    for tx in &data.transactions {
        let signed = if tx.kind == "expense" {
            format!("-{:.2}", tx.amount.abs())
        } else {
            format!("+{:.2}", tx.amount.abs())
        };

        let mut amount_p = Paragraph::new(signed);
        amount_p.set_alignment(Alignment::Right);

        let mut row = table.row();
        row.push_element(StyledElement::new(Paragraph::new(&tx.date), row_style));
        row.push_element(StyledElement::new(Paragraph::new(&tx.category), row_style));
        row.push_element(StyledElement::new(
            Paragraph::new(&tx.description),
            row_style,
        ));
        row.push_element(StyledElement::new(amount_p, row_style));
        let _ = row.push();
    }

    doc.push(table);
}
