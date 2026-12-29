use anyhow::Result;
use rust_xlsxwriter::{Format, FormatAlign, FormatBorder, Workbook, Worksheet};

use crate::models::ExportRequest;

pub fn generate_xlsx(data: &ExportRequest) -> Result<Vec<u8>> {
    let mut workbook = Workbook::new();

    let title_fmt = Format::new().set_bold().set_font_size(14);
    let subtitle_fmt = Format::new().set_font_color("#666666");
    let header_fmt = Format::new()
        .set_bold()
        .set_background_color("#F3F4F6")
        .set_border(FormatBorder::Thin)
        .set_align(FormatAlign::Center);
    let money_fmt = Format::new().set_num_format("#,##0.00");
    let total_fmt = Format::new()
        .set_bold()
        .set_num_format("#,##0.00")
        .set_border_top(FormatBorder::Double);
    let percent_fmt = Format::new().set_num_format("0.0\"%\"");

    write_transactions_sheet(
        workbook.add_worksheet(),
        data,
        &title_fmt,
        &subtitle_fmt,
        &header_fmt,
        &money_fmt,
        &total_fmt,
    )?;

    write_summary_sheet(
        workbook.add_worksheet(),
        data,
        &title_fmt,
        &header_fmt,
        &money_fmt,
        &percent_fmt,
    )?;

    Ok(workbook.save_to_buffer()?)
}

fn write_transactions_sheet(
    sheet: &mut Worksheet,
    data: &ExportRequest,
    title_fmt: &Format,
    subtitle_fmt: &Format,
    header_fmt: &Format,
    money_fmt: &Format,
    total_fmt: &Format,
) -> Result<()> {
    sheet.set_name("Операции")?;
    sheet.write_string_with_format(0, 0, &data.title, title_fmt)?;
    sheet.write_string_with_format(
        1,
        0,
        format!(
            "Период: {} • Сформировано: {}",
            data.period, data.generated_at
        ),
        subtitle_fmt,
    )?;

    let headers = ["Дата", "Тип", "Категория", "Описание", "Сумма", "Теги"];
    for (col, h) in headers.iter().enumerate() {
        sheet.write_string_with_format(3, col as u16, *h, header_fmt)?;
    }

    for (idx, tx) in data.transactions.iter().enumerate() {
        let row = (idx + 4) as u32;
        let (kind_label, signed) = if tx.kind == "expense" {
            ("Расход", -tx.amount.abs())
        } else {
            ("Доход", tx.amount.abs())
        };

        sheet.write_string(row, 0, &tx.date)?;
        sheet.write_string(row, 1, kind_label)?;
        sheet.write_string(row, 2, &tx.category)?;
        sheet.write_string(row, 3, &tx.description)?;
        sheet.write_number_with_format(row, 4, signed, money_fmt)?;
        sheet.write_string(row, 5, tx.tags.join(", "))?;
    }

    let last_tx_row = (data.transactions.len() + 3) as u32;
    let total_row = last_tx_row + 1;
    sheet.write_string_with_format(total_row, 3, "Итого:", &Format::new().set_bold())?;
    if !data.transactions.is_empty() {
        sheet.write_formula_with_format(
            total_row,
            4,
            format!("=SUM(E5:E{})", last_tx_row + 1).as_str(),
            total_fmt,
        )?;
    }

    sheet.autofit();
    Ok(())
}

fn write_summary_sheet(
    sheet: &mut Worksheet,
    data: &ExportRequest,
    title_fmt: &Format,
    header_fmt: &Format,
    money_fmt: &Format,
    percent_fmt: &Format,
) -> Result<()> {
    sheet.set_name("Сводка")?;
    sheet.write_string_with_format(0, 0, "Финансовая сводка", title_fmt)?;

    let kpis = [
        ("Доходы", data.summary.total_income),
        ("Расходы", data.summary.total_expense),
        ("Баланс", data.summary.balance),
    ];
    for (i, (label, val)) in kpis.iter().enumerate() {
        let row = (i + 2) as u32;
        sheet.write_string(row, 0, *label)?;
        sheet.write_number_with_format(row, 1, *val, money_fmt)?;
    }

    sheet.write_string_with_format(6, 0, "Категория", header_fmt)?;
    sheet.write_string_with_format(6, 1, "Сумма", header_fmt)?;
    sheet.write_string_with_format(6, 2, "Доля", header_fmt)?;

    for (idx, cat) in data.summary.by_category.iter().enumerate() {
        let row = (idx + 7) as u32;
        sheet.write_string(row, 0, &cat.category)?;
        sheet.write_number_with_format(row, 1, cat.amount, money_fmt)?;
        sheet.write_number_with_format(row, 2, cat.share_percent, percent_fmt)?;
    }

    sheet.autofit();
    Ok(())
}
