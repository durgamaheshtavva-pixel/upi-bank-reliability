import pandas as pd
import glob
import os

files = sorted(glob.glob("data/raw/upi_remitter_*.xlsx"))
print(len(files))
print(files[:3])
all_months = []

for file in files:
    temp = pd.read_excel(file, skiprows=1)
    filename = os.path.basename(file)
    year_month = filename.replace("upi_remitter_", "").replace(".xlsx", "")
    temp["month"] = year_month
    all_months.append(temp)

df = pd.concat(all_months, ignore_index=True)
print(df.shape)
print(df["month"].nunique())
print(df.columns.tolist())
print(df.isna().sum())
df["bank"] = df["UPI Remitter Banks"].fillna(df["upi_remitter_banks"]).fillna(df["UPI Remitter Members"])
print(df["bank"].isna().sum())
print(df["bank"].nunique())
print(df["bank"].value_counts().head(20))
print(df["bank"].value_counts().tail(20))
df["bank_clean"] = df["bank"].astype(str).str.strip().str.replace(r"\s+", " ", regex=True).str.lower()
print(df["bank_clean"].nunique())
names = df["bank_clean"].value_counts().sort_index()
names.to_csv("data/clean/bank_names_check.csv")
print(names)
df["bank_key"] = (
    df["bank_clean"]
    .str.replace(r"^(the)\s+", "", regex=True)
    .str.replace("&", "and", regex=False)
    .str.replace(r"\s+(limited|ltd\.?)$", "", regex=True)
    .str.strip()
)

rename_map = {
    "baroda u.p. bank": "uttar pradesh gramin bank",
    "baroda u.p. bank (erstwhile baroda uttar pradesh gramin bank)": "uttar pradesh gramin bank",
    "baroda up gramin bank": "uttar pradesh gramin bank",
    "baroda uttar pradesh gramin bank": "uttar pradesh gramin bank",
    "karnataka gramin bank (erstwhile pragathi krishna gramin bank)": "karnataka gramin bank",
    "pragathi krishna gramin bank": "karnataka gramin bank",
    "rajasthan marudhara gramin bank": "rajasthan gramin bank",
    "slice small finance bank(north east small finance bank)": "slice small finance bank",
    "north east small finance bank": "slice small finance bank",
    "idfc bank": "idfc first bank",
    "equitas bank": "equitas small finance bank",
    "saraswat bank": "saraswat co-operative bank",
    "south indian bank": "south indian bank",
    "citi bank": "citibank",
    "standard chartered": "standard chartered bank",
    "india post payment bank": "india post payments bank",
    "andhra pradesh grameena vikas bank - imps": "andhra pradesh grameena vikas bank",
    "fino payments bank fip": "fino payments bank",
}
df["bank_key"] = df["bank_key"].replace(rename_map)
print(df["bank_key"].nunique())
print(df["bank_key"].value_counts().head(10))
for col, new_col in [("Approved %", "approved_pct"), ("BD %", "bd_pct"), ("TD%", "td_pct")]:
    df[new_col] = df[col].astype(str).str.rstrip("%").astype(float)

df["total_check"] = df["approved_pct"] + df["bd_pct"] + df["td_pct"]
print(df["total_check"].describe())
print(df[["approved_pct", "bd_pct", "td_pct"]].isna().sum())
fraction_rows = df[df["approved_pct"] < 2]
print(len(fraction_rows))
print(fraction_rows["month"].value_counts())
fraction_rows = df[df["approved_pct"] < 2]
print(len(fraction_rows))
print(fraction_rows["month"].value_counts())
mask = df["approved_pct"] < 2
df.loc[mask, ["approved_pct", "bd_pct", "td_pct"]] *= 100

df["total_check"] = df["approved_pct"] + df["bd_pct"] + df["td_pct"]
print(df["total_check"].describe())
dup = df[df.duplicated(subset=["bank_key", "month"], keep=False)]
print(dup[["month", "bank", "bank_key", "Total Volume (In Mn)", "td_pct"]])
print(dup[["month", "bank", "bank_key", "Total Volume (In Mn)", "td_pct"]].to_string())
print(df["bank_key"].value_counts().head(3))
clean_df = df[[
    "month",
    "bank_key",
    "Total Volume (In Mn)",
    "approved_pct",
    "bd_pct",
    "td_pct"
]].copy()

clean_df = clean_df.rename(columns={
    "bank_key": "bank",
    "Total Volume (In Mn)": "volume_mn"
})
clean_df["volume_mn"] = clean_df["volume_mn"].astype(str).str.replace(",", "", regex=False).astype(float)


clean_df["month_date"] = pd.to_datetime(clean_df["month"], format="%Y_%m")
clean_df = clean_df.sort_values(["month_date", "bank"])

clean_df.to_csv("data/clean/upi_remitter_clean.csv", index=False)

print(clean_df.shape)
print(clean_df.head())