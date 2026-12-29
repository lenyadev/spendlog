use serde::Deserialize;

#[derive(Debug, Deserialize)]
pub struct ExportRequest {
    pub title: String,
    pub period: String,
    pub generated_at: String,
    pub summary: Summary,
    pub transactions: Vec<TransactionRow>,
}

#[derive(Debug, Deserialize)]
pub struct Summary {
    pub total_income: f64,
    pub total_expense: f64,
    pub balance: f64,
    pub by_category: Vec<CategorySummary>,
}

#[derive(Debug, Deserialize)]
pub struct CategorySummary {
    pub category: String,
    pub amount: f64,
    pub share_percent: f64,
}

#[derive(Debug, Deserialize)]
pub struct TransactionRow {
    pub date: String,
    pub kind: String, // "income" | "expense"
    pub category: String,
    pub description: String,
    pub amount: f64,
    pub tags: Vec<String>,
}
