mod csv_gen;
mod models;
mod pdf_gen;
mod xlsx_gen;

use anyhow::{Context, Result};
use clap::{Parser, ValueEnum};
use std::io::{self, Read, Write};

use crate::models::ExportRequest;

#[derive(Copy, Clone, ValueEnum)]
enum Format {
    Csv,
    Xlsx,
    Pdf,
}

#[derive(Parser)]
#[command(name = "spendlog-exporter", about = "Генератор отчётов Spendlog")]
struct Cli {
    #[arg(long, value_enum)]
    format: Format,
}

fn main() -> Result<()> {
    let cli = Cli::parse();

    let mut input = String::new();
    io::stdin()
        .read_to_string(&mut input)
        .context("Не удалось прочитать JSON из stdin")?;

    let data: ExportRequest =
        serde_json::from_str(&input).context("Некорректный формат входного JSON")?;

    let bytes = match cli.format {
        Format::Csv => csv_gen::generate_csv(&data)?,
        Format::Xlsx => xlsx_gen::generate_xlsx(&data)?,
        Format::Pdf => pdf_gen::generate_pdf(&data)?,
    };

    io::stdout()
        .write_all(&bytes)
        .context("Не удалось записать результат в stdout")?;

    Ok(())
}
