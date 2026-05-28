import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import os

# ── Load CSV files ──────────────────────────────────────────────────────────
BASE_DIR = r"D:\Monash University\2026 - Semester 1\Cloud computing and security\wildfire-detection-backend-cloud-app\Results"

files = {
    "1 Pod":   os.path.join(BASE_DIR, "results_1pod_stats.csv"),
    "2 Pods":  os.path.join(BASE_DIR, "results_2pod_stats.csv"),
    "4 Pods":  os.path.join(BASE_DIR, "results_4pod_stats.csv"),
    "8 Pods*": os.path.join(BASE_DIR, "results_internal_8pod_stats.csv"),
}

users = {"1 Pod": 10, "2 Pods": 20, "4 Pods": 40, "8 Pods*": 80}

# ── Extract aggregated row from each CSV ────────────────────────────────────
records = []
for label, filepath in files.items():
    df = pd.read_csv(filepath)
    agg = df[df["Name"] == "Aggregated"].iloc[0]
    records.append({
        "Pod Config":      label,
        "Users":           users[label],
        "RPS":             round(agg["Requests/s"], 2),
        "Avg Latency":     round(agg["Average Response Time"]),
        "95th Percentile": round(agg["95%"]),
        "99th Percentile": round(agg["99%"]),
        "Failure Rate":    round(agg["Failures/s"], 4),
        "Min Latency":     round(agg["Min Response Time"]),
        "Max Latency":     round(agg["Max Response Time"]),
    })

summary = pd.DataFrame(records)
print("\n── Summary Table ──────────────────────────────────────────")
print(summary.to_string(index=False))

# ── Style ────────────────────────────────────────────────────────────────────
plt.rcParams.update({
    "figure.facecolor":  "white",
    "axes.facecolor":    "#f8fafc",
    "axes.grid":         True,
    "grid.alpha":        0.35,
    "grid.linestyle":    "--",
    "font.family":       "sans-serif",
    "font.size":         11,
    "axes.spines.top":   False,
    "axes.spines.right": False,
})

pod_labels  = summary["Pod Config"].tolist()
user_counts = summary["Users"].tolist()
rps_vals    = summary["RPS"].tolist()
avg_lat     = summary["Avg Latency"].tolist()
p95_lat     = summary["95th Percentile"].tolist()
p99_lat     = summary["99th Percentile"].tolist()
x           = range(len(pod_labels))

# ── Graph 1: Throughput (RPS) vs Pod Configuration ──────────────────────────
fig1, ax1 = plt.subplots(figsize=(9, 5))

bar_colors = ["#3b82f6", "#6366f1", "#f97316", "#10b981"]
bars = ax1.bar(pod_labels, rps_vals, color=bar_colors,
               edgecolor="white", linewidth=1.2, width=0.5, zorder=3)

for bar, val, u in zip(bars, rps_vals, user_counts):
    ax1.text(bar.get_x() + bar.get_width() / 2,
             bar.get_height() + 0.03,
             f"{val} RPS", ha="center", va="bottom",
             fontsize=10, fontweight="bold")
    ax1.text(bar.get_x() + bar.get_width() / 2,
             bar.get_height() / 2,
             f"({u} users)", ha="center", va="center",
             fontsize=9, color="white", fontweight="bold")

ax1.set_xlabel("Pod Configuration", fontsize=12, fontweight="bold", labelpad=10)
ax1.set_ylabel("Throughput (Requests / Second)", fontsize=12, fontweight="bold")
ax1.set_title(
    "",
    fontsize=13, fontweight="bold", pad=15)
ax1.set_ylim(0, max(rps_vals) * 1.35)
ax1.yaxis.set_major_formatter(mticker.FormatStrFormatter("%.2f"))

note = "* 8 pods configured; 6 active due to worker node CPU reservation"
fig1.text(0.5, -0.02, note, ha="center", fontsize=9,
          color="grey", style="italic")

plt.tight_layout()
out1 = os.path.join(BASE_DIR, "graph1_throughput.png")
plt.savefig(out1, dpi=150, bbox_inches="tight")
print(f"\nGraph 1 saved → {out1}")
plt.show()

# ── Graph 2: Latency vs Concurrent Users (line plot, all percentiles) ────────
fig2, ax2 = plt.subplots(figsize=(9, 5))

ax2.plot(pod_labels, avg_lat, marker="o", linewidth=2.5, markersize=8,
         color="#f97316", label="Average Latency", zorder=3)
ax2.plot(pod_labels, p95_lat, marker="s", linewidth=2.5, markersize=8,
         color="#3b82f6", linestyle="--", label="95th Percentile", zorder=3)
ax2.plot(pod_labels, p99_lat, marker="^", linewidth=2,  markersize=8,
         color="#ef4444", linestyle=":",  label="99th Percentile", zorder=3)

ax2.fill_between(pod_labels, avg_lat, p95_lat, alpha=0.08, color="#3b82f6")

for i, (avg, p95, p99) in enumerate(zip(avg_lat, p95_lat, p99_lat)):
    ax2.annotate(f"{avg:,}", (pod_labels[i], avg),
                 textcoords="offset points", xytext=(0, 10),
                 ha="center", fontsize=8.5, color="#f97316", fontweight="bold")
    ax2.annotate(f"{p95:,}", (pod_labels[i], p95),
                 textcoords="offset points", xytext=(0, 10),
                 ha="center", fontsize=8.5, color="#3b82f6", fontweight="bold")

ax2.set_xlabel("Pod Configuration (Concurrent Users in brackets)",
               fontsize=12, fontweight="bold", labelpad=10)
ax2.set_ylabel("Response Time (ms)", fontsize=12, fontweight="bold")
ax2.set_title(
    "",
    fontsize=13, fontweight="bold", pad=15)

xtick_labels = [f"{p}\n({u} users)" for p, u in zip(pod_labels, user_counts)]
ax2.set_xticks(range(len(pod_labels)))
ax2.set_xticklabels(xtick_labels)

ax2.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"{int(x):,}"))
ax2.legend(fontsize=11, framealpha=0.9, loc="upper left")

fig2.text(0.5, -0.02, note, ha="center", fontsize=9,
          color="grey", style="italic")

plt.tight_layout()
out2 = os.path.join(BASE_DIR, "graph2_latency.png")
plt.savefig(out2, dpi=150, bbox_inches="tight")
print(f"Graph 2 saved → {out2}")
plt.show()

print("\nDone! Insert graph1_throughput.png and graph2_latency.png into your report.")