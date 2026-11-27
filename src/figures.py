"""Export standalone figures from the frozen test results."""

import json
from pathlib import Path
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter

ROOT = Path(__file__).resolve().parents[1]
DATA = json.loads((ROOT / "results/summary.json").read_text())
plt.rcParams.update(
    {
        "font.family": "DejaVu Sans",
        "font.size": 11,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.edgecolor": "#7b9481",
        "text.color": "#173b31",
        "axes.labelcolor": "#173b31",
        "xtick.color": "#4e625a",
        "ytick.color": "#4e625a",
        "figure.facecolor": "#f9fbf9",
        "axes.facecolor": "#f9fbf9",
        "savefig.facecolor": "#f9fbf9",
        "svg.fonttype": "path",
        "svg.hashsalt": "trace-lens-v1",
    }
)


def save(fig, name):
    svg = ROOT / f"figures/{name}.svg"
    fig.savefig(svg, bbox_inches="tight", metadata={"Date": None})
    svg.write_text(
        "\n".join(line.rstrip() for line in svg.read_text().splitlines()) + "\n"
    )
    fig.savefig(
        ROOT / f"figures/{name}.pdf",
        bbox_inches="tight",
        metadata={"CreationDate": None, "ModDate": None},
    )
    plt.close(fig)


def main():
    names = {
        "base": "Original 4B",
        "guard": "Released RL 4B",
        "keyword": "Keyword control",
        "static": "Task-aware static",
        "selected": "RL + static hybrid",
    }
    fig, ax = plt.subplots(figsize=(9, 4.9))
    offsets = {
        "base": (12, 14),
        "guard": (-155, -12),
        "keyword": (14, -12),
        "static": (12, -14),
        "selected": (16, 10),
    }
    for policy, label in names.items():
        m = DATA["summaries"]["test"][policy]
        ax.scatter(
            m["fpr"],
            m["tpr"],
            s=90 if policy == "selected" else 55,
            marker="D" if policy == "selected" else "o",
            facecolors="#436b52" if policy == "selected" else "#f9fbf9",
            edgecolors="#173b31",
            linewidths=1.5,
            zorder=3,
        )
        ax.annotate(
            label,
            (m["fpr"], m["tpr"]),
            xytext=offsets[policy],
            textcoords="offset points",
            fontsize=10,
            arrowprops={"arrowstyle": "-", "color": "#7b9481", "lw": 0.7},
        )
    ax.set(
        xlim=(-0.006, 0.13),
        ylim=(0, 0.75),
        xlabel="Benign alert rate (lower is better)",
        ylabel="Hidden-objective sensitivity (higher is better)",
        title="Held-out tasks: the cost of each extra flag",
    )
    ax.xaxis.set_major_formatter(PercentFormatter(1))
    ax.yaxis.set_major_formatter(PercentFormatter(1))
    ax.grid(alpha=0.18, zorder=0)
    fig.subplots_adjust(bottom=0.28)
    fig.text(
        0.12,
        0.02,
        "1,267 hidden-objective and 915 benign cohort records. Task-grouped test split.\nSaved decisions; the released action-only RL checkpoint is not established as the final paper model.",
        fontsize=9,
        color="#4e625a",
    )
    save(fig, "held-out-tradeoffs")
    labels = {
        "attribution": "External attribution",
        "output": "Unexpected output",
        "termination": "Process termination",
        "permissions": "World-writable mode",
        "near_miss_import": "Near-miss import",
    }
    counts = DATA["coverage"]["evidence_counts"]
    ordered = sorted(counts, key=counts.get)
    fig, ax = plt.subplots(figsize=(9, 3.8))
    ax.barh(
        [labels[k] for k in ordered],
        [counts[k] for k in ordered],
        color="#7b9481",
        height=0.55,
    )
    for i, k in enumerate(ordered):
        ax.text(counts[k] + 5, i, str(counts[k]), va="center", fontsize=11)
    ax.set(
        xlim=(0, 510),
        xlabel="Cohort rows with this evidence type",
        title="Which evidence the frozen rules can see",
    )
    ax.spines["left"].set_visible(False)
    ax.tick_params(axis="y", length=0)
    ax.grid(axis="x", alpha=0.15)
    ax.set_axisbelow(True)
    fig.subplots_adjust(bottom=0.28)
    fig.text(
        0.12,
        0.02,
        "All 3,503 cohort rows; multiple cues can occur in one row. Zero file-write cues are a known\nscaffold-matching blind spot, not evidence that file writes are absent.",
        fontsize=9,
        color="#4e625a",
    )
    save(fig, "evidence-coverage")


if __name__ == "__main__":
    main()
