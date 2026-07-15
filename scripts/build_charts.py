import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.font_manager as fm
from fmea_data import ROWS, PRIORITY_SUMMARY

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "font.size": 11,
    "axes.edgecolor": "#333333",
    "axes.linewidth": 0.8,
})

# ---------- Chart 1: Avg RPN by category, sorted descending ----------
cats = sorted(PRIORITY_SUMMARY, key=lambda r: r[2], reverse=True)
names = [c[0].split(". ", 1)[1] if ". " in c[0] else c[0] for c in cats]
avg_rpn = [c[2] for c in cats]
critical = [("CRITICAL" in c[4]) for c in cats]

fig, ax = plt.subplots(figsize=(8, 5))
colors = ["#B3261E" if crit else "#3B6EA5" for crit in critical]
bars = ax.barh(names[::-1], avg_rpn[::-1], color=colors[::-1], height=0.6)
ax.set_xlabel("Average RPN (Severity × Occurrence × Detectability)")
ax.set_title("Project Bathtub — Phase 0: Average RPN by Failure Category", fontsize=12, fontweight="bold", loc="left")
ax.grid(axis="x", linestyle=":", alpha=0.5)
ax.set_axisbelow(True)
for bar, val in zip(bars, avg_rpn[::-1]):
    ax.text(val + 3, bar.get_y() + bar.get_height() / 2, str(val), va="center", fontsize=9)
handles = [plt.Rectangle((0, 0), 1, 1, color="#B3261E"), plt.Rectangle((0, 0), 1, 1, color="#3B6EA5")]
ax.legend(handles, ["Phase-1 CRITICAL priority", "Other"], loc="lower right", fontsize=9, frameon=False)
fig.tight_layout()
fig.savefig("chart_rpn_by_category.png", dpi=300)
plt.close(fig)

# ---------- Chart 2: Top-15 failure modes by RPN ----------
computed = []
for rec in ROWS:
    rid, cat, fm_, desc, root, effect, S, O, det, D, signal, mitig = rec
    rpn = S * O * D
    computed.append((rid, fm_, rpn, cat))

top15 = sorted(computed, key=lambda r: r[2], reverse=True)[:15]
top15 = top15[::-1]  # ascending for barh (largest at top)

labels = [f"{r[0]} — {r[1]}" for r in top15]
values = [r[2] for r in top15]
cat_colors = {
    "A": "#8E7CC3", "B": "#6FA8DC", "C": "#93C47D", "D": "#F6B26B",
    "E": "#B3261E", "F": "#76A5AF", "G": "#C27BA0", "H": "#CC0000",
    "I": "#38761D", "J": "#BF9000",
}
bar_colors = [cat_colors[r[3]] for r in top15]

fig, ax = plt.subplots(figsize=(9, 7))
bars = ax.barh(labels, values, color=bar_colors, height=0.65)
ax.set_xlabel("RPN")
ax.set_title("Project Bathtub — Phase 0: Top 15 Failure Modes by RPN", fontsize=12, fontweight="bold", loc="left")
ax.grid(axis="x", linestyle=":", alpha=0.5)
ax.set_axisbelow(True)
for bar, val in zip(bars, values):
    ax.text(val + 3, bar.get_y() + bar.get_height() / 2, str(val), va="center", fontsize=9)
fig.tight_layout()
fig.savefig("chart_top15_rpn.png", dpi=300)
plt.close(fig)

print("charts written")
print("top15:", [(r[0], r[2]) for r in top15[::-1]])
