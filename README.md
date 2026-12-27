# Why UPI Payments Fail — Bank Reliability Scorecard

Analysis of monthly bank-wise UPI remitter performance data published by NPCI,
covering Jan 2024 to Nov 2026 (34 months, Sep 2026 unavailable from NPCI download).

## Business Questions
1. Which banks fail UPI payments most for technical reasons?
2. Which banks have high business declines (wrong PIN, limits)?
3. Are failures improving or worsening over time?
4. How many transactions actually failed, not just percentages?
5. Which bank categories are most reliable?

## Data
- Source: NPCI Ecosystem Statistics — Top 50 Member Performance (Remitter)
- 34 monthly Excel files combined into 1,700 bank-month rows
- Clean dataset: `data/clean/upi_remitter_clean.csv`

## Tools
Python (Pandas, Matplotlib), SQL (SQLite), Power BI

## Key Findings
- Volume-weighted technical decline fell from 0.754% (Jan 2024) to 0.270% (Nov 2026),
  while business decline rose from 4.89% to 11.13%. Bank systems improved;
  user/business declines rose faster.
- Gramin / Regional Rural Banks were least reliable: 2.508% weighted TD,
  vs Private banks at 0.171%.
- Most reliable bank (24+ months present): Axis Bank, 0.030% weighted TD.
- Least reliable: Uttar Pradesh Gramin Bank, 4.735% weighted TD.
- Largest absolute impact: State Bank of India, an estimated 814.77 million
  technical-decline failures over the period, driven by scale.
- Payments Banks had the highest business decline rate: 16.05% weighted BD.

## Charts