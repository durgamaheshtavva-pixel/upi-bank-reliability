import sqlite3
import pandas as pd

# Load clean data
df = pd.read_csv("data/clean/upi_remitter_clean.csv", parse_dates=["month_date"])

# Create SQLite database and table
conn = sqlite3.connect("data/clean/upi.db")
df.to_sql("remitter_monthly", conn, if_exists="replace", index=False)

# Basic check
result = pd.read_sql("""
    SELECT
        COUNT(*) AS rows_count,
        COUNT(DISTINCT month) AS months,
        COUNT(DISTINCT bank) AS banks
    FROM remitter_monthly
""", conn)
print(result)

# Monthly trend
monthly_trend = pd.read_sql("""
    SELECT
        month,
        ROUND(SUM(volume_mn), 1) AS total_volume_mn,
        ROUND(SUM(volume_mn * td_pct) / SUM(volume_mn), 3) AS weighted_td_pct,
        ROUND(SUM(volume_mn * bd_pct) / SUM(volume_mn), 2) AS weighted_bd_pct,
        ROUND(SUM(volume_mn * td_pct / 100), 2) AS td_failed_mn
    FROM remitter_monthly
    GROUP BY month
    ORDER BY month
""", conn)
print(monthly_trend.to_string())

# Worst banks by technical decline rate
worst_banks = pd.read_sql("""
    SELECT
        bank,
        COUNT(*) AS months_present,
        ROUND(SUM(volume_mn), 1) AS total_volume_mn,
        ROUND(SUM(volume_mn * td_pct) / SUM(volume_mn), 3) AS weighted_td_pct,
        ROUND(SUM(volume_mn * bd_pct) / SUM(volume_mn), 2) AS weighted_bd_pct,
        ROUND(SUM(volume_mn * td_pct / 100), 2) AS td_failed_mn
    FROM remitter_monthly
    GROUP BY bank
    HAVING COUNT(*) >= 24
    ORDER BY weighted_td_pct DESC
    LIMIT 15
""", conn)
print(worst_banks.to_string())

# Best banks by technical decline rate
best_banks = pd.read_sql("""
    SELECT
        bank,
        COUNT(*) AS months_present,
        ROUND(SUM(volume_mn), 1) AS total_volume_mn,
        ROUND(SUM(volume_mn * td_pct) / SUM(volume_mn), 3) AS weighted_td_pct,
        ROUND(SUM(volume_mn * bd_pct) / SUM(volume_mn), 2) AS weighted_bd_pct,
        ROUND(SUM(volume_mn * td_pct / 100), 2) AS td_failed_mn
    FROM remitter_monthly
    GROUP BY bank
    HAVING COUNT(*) >= 24
    ORDER BY weighted_td_pct ASC
    LIMIT 15
""", conn)
print(best_banks.to_string())

# Banks with most technical failures in absolute numbers
most_failures = pd.read_sql("""
    SELECT
        bank,
        COUNT(*) AS months_present,
        ROUND(SUM(volume_mn), 1) AS total_volume_mn,
        ROUND(SUM(volume_mn * td_pct) / SUM(volume_mn), 3) AS weighted_td_pct,
        ROUND(SUM(volume_mn * td_pct / 100), 2) AS td_failed_mn
    FROM remitter_monthly
    GROUP BY bank
    ORDER BY td_failed_mn DESC
    LIMIT 15
""", conn)
print(most_failures.to_string())

# Worst single bank-month spikes
spikes = pd.read_sql("""
    SELECT
        month,
        bank,
        ROUND(volume_mn, 1) AS volume_mn,
        td_pct,
        bd_pct,
        ROUND(volume_mn * td_pct / 100, 2) AS td_failed_mn
    FROM remitter_monthly
    WHERE volume_mn >= 50
    ORDER BY td_pct DESC
    LIMIT 20
""", conn)
print(spikes.to_string())

# All banks list
all_banks = pd.read_sql("""
    SELECT bank, COUNT(*) AS months_present
    FROM remitter_monthly
    GROUP BY bank
    ORDER BY bank
""", conn)
print(all_banks.to_string())

# Bank category comparison
category_summary = pd.read_sql("""
    SELECT
        CASE
            WHEN bank IN ('bank of baroda','bank of india','bank of maharashtra','canara bank','central bank of india','indian bank','indian overseas bank','punjab and sind bank','punjab national bank','state bank of india','uco bank','union bank of india') THEN 'PSU'
            WHEN bank IN ('axis bank','bandhan bank','city union bank','federal bank','hdfc bank','icici bank','idbi bank','idfc first bank','indusind bank','jammu and kashmir bank','karnataka bank','karur vysya bank','kotak mahindra bank','rbl bank','south indian bank','tamilnad mercantile bank','yes bank') THEN 'Private'
            WHEN bank IN ('airtel payments bank','fino payments bank','fino payments bank limited fip','india post payments bank','jio payments bank','nsdl payments bank','paytm payments bank') THEN 'Payments Bank'
            WHEN bank IN ('au small finance bank','au small finance bank (erstwhile fincare)','equitas small finance bank','esaf small finance bank','fincare small finance bank','slice small finance bank','slice small finance bank limited(north east small finance bank limited)','ujjivan small finance bank') THEN 'Small Finance Bank'
            WHEN bank IN ('andhra pradesh grameena bank','andhra pradesh grameena vikas bank','andhra pragathi grameena bank','chaitanya godavari grameena bank','karnataka gramin bank','kerala gramin bank','maharashtra gramin bank','rajasthan gramin bank','sarva haryana gramin bank','telangana grameena bank','uttar pradesh gramin bank') THEN 'Gramin / RRB'
            WHEN bank IN ('citibank','dbs bank india','standard chartered bank','saraswat co-operative bank') THEN 'Foreign / Co-operative'
            ELSE 'Other'
        END AS bank_category,
        COUNT(DISTINCT bank) AS banks,
        ROUND(SUM(volume_mn), 1) AS total_volume_mn,
        ROUND(SUM(volume_mn * td_pct) / SUM(volume_mn), 3) AS weighted_td_pct,
        ROUND(SUM(volume_mn * bd_pct) / SUM(volume_mn), 2) AS weighted_bd_pct,
        ROUND(SUM(volume_mn * td_pct / 100), 2) AS td_failed_mn
    FROM remitter_monthly
    GROUP BY bank_category
    ORDER BY weighted_td_pct DESC
""", conn)
print(category_summary.to_string())

# Year-on-year trend using self-join
yoy_trend = pd.read_sql("""
    WITH monthly AS (
        SELECT
            month,
            month_date,
            SUM(volume_mn) AS total_volume_mn,
            SUM(volume_mn * td_pct) / SUM(volume_mn) AS weighted_td_pct,
            SUM(volume_mn * bd_pct) / SUM(volume_mn) AS weighted_bd_pct
        FROM remitter_monthly
        GROUP BY month, month_date
    )
    SELECT
        cur.month,
        ROUND(cur.total_volume_mn, 1) AS volume_mn,
        ROUND(cur.weighted_td_pct, 3) AS td_pct,
        ROUND(prev.weighted_td_pct, 3) AS td_pct_last_year,
        ROUND(cur.weighted_td_pct - prev.weighted_td_pct, 3) AS td_change_pp,
        ROUND(cur.weighted_bd_pct, 2) AS bd_pct,
        ROUND(prev.weighted_bd_pct, 2) AS bd_pct_last_year,
        ROUND(cur.weighted_bd_pct - prev.weighted_bd_pct, 2) AS bd_change_pp
    FROM monthly cur
    JOIN monthly prev
        ON date(prev.month_date) = date(cur.month_date, '-12 months')
    ORDER BY cur.month
""", conn)
print(yoy_trend.to_string())

# Save all results
monthly_trend.to_csv("data/clean/monthly_trend.csv", index=False)
worst_banks.to_csv("data/clean/worst_banks.csv", index=False)
best_banks.to_csv("data/clean/best_banks.csv", index=False)
most_failures.to_csv("data/clean/most_failures.csv", index=False)
spikes.to_csv("data/clean/spikes.csv", index=False)
category_summary.to_csv("data/clean/category_summary.csv", index=False)
yoy_trend.to_csv("data/clean/yoy_trend.csv", index=False)

print("saved 7 result files")
scorecard = pd.read_sql("""
    SELECT
        RANK() OVER (ORDER BY SUM(volume_mn * td_pct) / SUM(volume_mn) ASC) AS reliability_rank,
        bank,
        COUNT(*) AS months_present,
        ROUND(SUM(volume_mn), 1) AS total_volume_mn,
        ROUND(SUM(volume_mn * td_pct) / SUM(volume_mn), 3) AS weighted_td_pct,
        ROUND(SUM(volume_mn * bd_pct) / SUM(volume_mn), 2) AS weighted_bd_pct,
        ROUND(SUM(volume_mn * td_pct / 100), 2) AS td_failed_mn
     FROM remitter_monthly
WHERE bank NOT IN ('tri o tech solutions private', 'one mobikwik systems', 'hdfc bank credit card hcb')
GROUP BY bank
HAVING COUNT(*) >= 24
ORDER BY reliability_rank
""", conn)

print(scorecard.to_string())
scorecard.to_csv("data/clean/bank_scorecard.csv", index=False)
conn.close()