import pandas as pd

df = pd.read_excel("data/raw/upi_remitter_2026_11.xlsx", skiprows=1)
print(df.shape)
print(df.columns.tolist())
print(df.head())
print(df[["UPI Remitter Banks", "Total Volume (In Mn)", "Approved %", "BD %", "TD%"]].head())
print(df.dtypes)
df["td_pct"] = df["TD%"].str.rstrip("%").astype(float)
print(df[["UPI Remitter Banks", "TD%", "td_pct"]].head())
for col, new_col in [("Approved %", "approved_pct"), ("BD %", "bd_pct")]:
    df[new_col] = df[col].str.rstrip("%").astype(float)

print(df[["UPI Remitter Banks", "approved_pct", "bd_pct", "td_pct"]].head())
df["total_check"] = df["approved_pct"] + df["bd_pct"] + df["td_pct"]
print(df["total_check"].describe())
print(df.isna().sum())
worst_td = df.sort_values("td_pct", ascending=False)
print(worst_td[["UPI Remitter Banks", "Total Volume (In Mn)", "td_pct"]].head(10))
df["td_failed_mn"] = df["Total Volume (In Mn)"] * df["td_pct"] / 100
worst_count = df.sort_values("td_failed_mn", ascending=False)
print(worst_count[["UPI Remitter Banks", "Total Volume (In Mn)", "td_pct", "td_failed_mn"]].head(10))