use anyhow::Result;
use csv::WriterBuilder;

use crate::models::ExportRequest;

pub fn generate_csv(data: &ExportRequest) -> Result<Vec<u8>> {
    // UTF-8 BOM для корректного открытия кириллицы в Excel
    let mut buf: Vec<u8> = vec![0xEF, 0xBB, 0xBF];

    {
        let mut wtr = WriterBuilder::new().delimiter(b';').from_writer(&mut buf);

        wtr.write_record(["Дата", "Тип", "Категория", "Описание", "Сумма", "Теги"])?;

        for tx in &data.transactions {
            let kind_label = match tx.kind.as_str() {
                "income" => "Доход",
                "expense" => "Расход",
                other => other,
            };

            let signed_amount = if tx.kind == "expense" {
                -tx.amount.abs()
            } else {
                tx.amount.abs()
            };

            wtr.write_record([
                tx.date.as_str(),
                kind_label,
                tx.category.as_str(),
                tx.description.as_str(),
                &format!("{:.2}", signed_amount),
                &tx.tags.join(", "),
            ])?;
        }

        wtr.flush()?;
    }

    Ok(buf)
}
