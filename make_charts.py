import os
import pandas as pd
import matplotlib.pyplot as plt
from generate_data import build_dataset

# 1. Load dataset and merge dark store names
data = build_dataset()
orders = pd.DataFrame(data["orders"])
stores = pd.DataFrame(data["dark_stores"])
df = orders.merge(stores, on="store_id", how="left")

# Auto-detect SLA breach column
breach_col = next((c for c in df.columns if any(k in c.lower() for k in ("late", "sla", "breach"))), None)
df["sla_breach"] = df[breach_col] if breach_col else (df["delivery_minutes"] > 15)

os.makedirs("charts", exist_ok=True)
plt.style.use("seaborn-v0_8-whitegrid")

# --- CHART 1: Pick vs. Ride Time Breakdown by Dark Store (Top 10 Slowest) ---
store_perf = (
    df.groupby("store_name")[["pick_minutes", "ride_minutes", "delivery_minutes"]]
    .mean()
    .sort_values("delivery_minutes", ascending=True)
    .tail(10)
)

fig, ax = plt.subplots(figsize=(10, 5.5))
ax.barh(store_perf.index, store_perf["pick_minutes"], color="#F8CB46", label="Pick Time (Store)")
ax.barh(store_perf.index, store_perf["ride_minutes"], left=store_perf["pick_minutes"], color="#0C831F", label="Ride Time (Rider)")
ax.axvline(15, color="#D93025", linestyle="--", linewidth=1.5, label="15-Min SLA Target")
ax.set_title("Top 10 Dark Stores: Pick vs. Ride Bottleneck Breakdown", fontsize=13, fontweight="bold")
ax.set_xlabel("Average Minutes")
ax.legend(loc="lower right")
plt.tight_layout()
plt.savefig("charts/1_store_bottleneck_breakdown.png", dpi=300)
plt.close()

# --- CHART 2: Hourly Order Volume vs. SLA Breach Rate (%) ---
hourly = df.groupby("order_hour").agg(
    order_count=("order_id", "count"),
    breach_rate=("sla_breach", lambda x: x.mean() * 100),
)

fig, ax1 = plt.subplots(figsize=(10, 5))
ax1.bar(hourly.index, hourly["order_count"], color="#0C831F", alpha=0.65, label="Order Volume")
ax1.set_xlabel("Hour of Day (24-Hour Clock)")
ax1.set_ylabel("Total Orders", color="#0C831F", fontweight="bold")
ax1.set_xticks(range(0, 24))

ax2 = ax1.twinx()
ax2.plot(hourly.index, hourly["breach_rate"], color="#D93025", marker="o", linewidth=2.5, label="SLA Breach %")
ax2.set_ylabel("SLA Breach Rate (%)", color="#D93025", fontweight="bold")

plt.title("Hourly Demand Surge vs. SLA Breach Rate (%)", fontsize=13, fontweight="bold")
plt.tight_layout()
plt.savefig("charts/2_hourly_sla_breach_trend.png", dpi=300)
plt.close()

# --- CHART 3: Day-Part SLA Breach Rate (%) ---
day_order = ["Morning", "Afternoon", "Evening", "Late night"]
dp = df.groupby("day_part").agg(
    breach_pct=("sla_breach", lambda x: x.mean() * 100),
).reindex(day_order)

fig, ax = plt.subplots(figsize=(8, 4.8))
bars = ax.bar(dp.index, dp["breach_pct"], color=["#4CAF50", "#8BC34A", "#F8CB46", "#D93025"], edgecolor="#222")
ax.set_title("SLA Breach Rate (%) by Day Part", fontsize=13, fontweight="bold")
ax.set_ylabel("SLA Breach Rate (%)")
for bar in bars:
    h = bar.get_height()
    ax.text(bar.get_x() + bar.get_width() / 2, h + 0.5, f"{h:.1f}%", ha="center", fontweight="bold")

plt.tight_layout()
plt.savefig("charts/3_daypart_sla_breaches.png", dpi=300)
plt.close()

print("SUCCESS! Generated 3 charts inside the 'charts' folder:")
print(os.listdir("charts"))