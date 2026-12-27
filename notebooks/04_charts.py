import pandas as pd
import matplotlib.pyplot as plt

trend = pd.read_csv("data/clean/monthly_trend.csv")
trend["month_date"] = pd.to_datetime(trend["month"], format="%Y_%m")

plt.figure(figsize=(12, 6))
plt.plot(trend["month_date"], trend["weighted_td_pct"], marker="o", label="Technical Decline %")
plt.plot(trend["month_date"], trend["weighted_bd_pct"], marker="o", label="Business Decline %")

plt.title("UPI Declines: Technical vs Business (Jan 2024 - Nov 2026)")
plt.xlabel("Month")
plt.ylabel("Weighted decline %")
plt.legend()
plt.grid(True, alpha=0.3)
plt.tight_layout()
plt.savefig("dashboard/td_bd_trend.png", dpi=200)
print("saved dashboard/td_bd_trend.png")
category = pd.read_csv("data/clean/category_summary.csv")
category = category[category["bank_category"] != "Other"]
category = category.sort_values("weighted_td_pct", ascending=True)

plt.figure(figsize=(10, 6))
plt.barh(category["bank_category"], category["weighted_td_pct"])
plt.title("Technical Decline % by Bank Category (Jan 2024 - Nov 2026)")
plt.xlabel("Volume-weighted TD %")
plt.ylabel("Bank category")
plt.grid(True, axis="x", alpha=0.3)
plt.tight_layout()
plt.savefig("dashboard/category_td.png", dpi=200)
print("saved dashboard/category_td.png")
worst = pd.read_csv("data/clean/worst_banks.csv").head(10)
worst = worst.sort_values("weighted_td_pct", ascending=True)

plt.figure(figsize=(10, 6))
plt.barh(worst["bank"], worst["weighted_td_pct"])
plt.title("Worst 10 Banks by Technical Decline % (Jan 2024 - Nov 2026)")
plt.xlabel("Volume-weighted TD %")
plt.ylabel("Bank")
plt.grid(True, axis="x", alpha=0.3)
plt.tight_layout()
plt.savefig("dashboard/worst_banks_td.png", dpi=200)
print("saved dashboard/worst_banks_td.png")