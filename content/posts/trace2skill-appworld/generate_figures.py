"""Regenerate this post's figures: python generate_figures.py.

Requires Matplotlib. Uses the colocated study-record.json; no model calls,
network access, or benchmark datasets. SVG and PNG outputs share one source.
"""

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

ROOT = Path(__file__).resolve().parent
INK = "#243746"
MUTED = "#596773"
GREEN = "#28776a"
RUST = "#b65e3c"
PALE = "#edf5f2"
WARM = "#fbf0e9"
LINE = "#c7d3d7"

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "font.size": 14,
    "text.color": INK,
    "axes.labelcolor": INK,
    "xtick.color": MUTED,
    "ytick.color": INK,
    "svg.fonttype": "none",
    "svg.hashsalt": "trace2skill-appworld",
    "savefig.facecolor": "white",
})


def canvas(height):
    fig, ax = plt.subplots(figsize=(10, height))
    ax.set(xlim=(0, 10), ylim=(0, height))
    ax.axis("off")
    fig.subplots_adjust(left=0.025, right=0.975, bottom=0.035, top=0.97)
    return fig, ax


def box(ax, x, y, width, height, title, detail="", color=PALE):
    ax.add_patch(FancyBboxPatch(
        (x, y), width, height,
        boxstyle="round,pad=0.05,rounding_size=0.09",
        facecolor=color, edgecolor=LINE, linewidth=1,
    ))
    ax.text(x + width / 2, y + height - 0.25, title,
            ha="center", va="top", weight="bold", fontsize=15)
    if detail:
        ax.text(x + width / 2, y + height / 2 - 0.14, detail,
                ha="center", va="center", fontsize=13, linespacing=1.55)


def arrow(ax, start, end, color=MUTED):
    ax.add_patch(FancyArrowPatch(
        start, end, arrowstyle="-|>", mutation_scale=16,
        linewidth=1.5, color=color, shrinkA=4, shrinkB=4,
    ))


def save(fig, name, description):
    svg_path = ROOT / f"{name}.svg"
    fig.savefig(svg_path, metadata={
        "Title": description, "Description": description,
        "Creator": "Chenjie; generated with Matplotlib", "Date": None,
    })
    svg_path.write_text(
        "\n".join(line.rstrip() for line in svg_path.read_text(encoding="utf-8").splitlines()) + "\n",
        encoding="utf-8",
    )
    fig.savefig(ROOT / f"{name}.png", dpi=190)
    plt.close(fig)


def pipeline():
    fig, ax = canvas(7.9)
    ax.text(0.1, 7.65, "Learn locally. Consolidate globally. Evaluate afresh.",
            fontsize=19, weight="bold")
    ax.text(0.1, 7.2, "My AppWorld adaptation of the Trace2Skill idea", color=MUTED)
    box(ax, 1.8, 5.85, 6.4, 0.95, "Initial skill → training executions")
    arrow(ax, (4, 5.85), (2.5, 5.25))
    arrow(ax, (6, 5.85), (7.5, 5.25))
    box(ax, 0.2, 3.75, 4.4, 1.5, "Success analyst",
        "Observed procedures\nlinked to recorded events")
    box(ax, 5.4, 3.75, 4.4, 1.5, "Failure analyst",
        "Original fails; corrected replay passes\nin separate fresh task worlds", WARM)
    arrow(ax, (2.4, 3.75), (3.7, 3.12))
    arrow(ax, (7.6, 3.75), (6.3, 3.12))
    box(ax, 1.5, 2.15, 7, 0.97, "Independent proposals → hierarchical merge")
    arrow(ax, (5, 2.15), (5, 1.6))
    box(ax, 1.0, 0.55, 8, 1.05, "Freeze candidate → run agents on evaluation tasks",
        "Compare task outcomes, regressions, and resource use")
    ax.text(5, 0.08, "A passing source replay does not establish transferable prose.",
            color=RUST, ha="center", fontsize=13, weight="bold")
    save(fig, "trace2skill-pipeline", "My AppWorld Trace2Skill adaptation and its verification boundary")


def results():
    record = json.loads((ROOT / "study-record.json").read_text(encoding="utf-8"))
    rounds = record["rounds"]
    fig, axes = plt.subplots(2, 1, figsize=(10, 8.3))
    fig.subplots_adjust(left=0.18, right=0.94, top=0.84, bottom=0.11, hspace=1.1)
    fig.suptitle("Uncertain accuracy changes; higher token use", x=0.07,
                 y=0.97, ha="left", fontsize=20, weight="bold")
    fig.text(0.07, 0.91, "100 tasks per arm · one execution per task · repaired runtime", color=MUTED)
    ax = axes[0]
    ax.set_title("A  Paired accuracy difference (refined − initial skill)", loc="left", fontsize=15, pad=22)
    for row, item in zip([1, 0], rounds):
        delta = item["delta_percentage_points"]
        low, high = item["scenario_bootstrap_95_ci_percentage_points"]
        color = GREEN if delta > 0 else RUST
        ax.errorbar(delta, row, xerr=[[delta - low], [high - delta]],
                    fmt="o", color=color, capsize=7, markersize=9, linewidth=2.5)
        ax.text(high + 0.6, row, f"{delta:+.0f} pp", va="center", fontsize=14, color=color, weight="bold")
    ax.axvline(0, color=MUTED, linestyle="--", linewidth=1.2)
    ax.set(xlim=(-10, 13), ylim=(-0.6, 1.6), yticks=[1, 0],
           yticklabels=[r.get("figure_label", r["label"]) for r in rounds], xticks=[-8, -4, 0, 4, 8, 12],
           xlabel="Percentage points · paired scenario-bootstrap 95% intervals")
    ax.spines[["top", "right", "left"]].set_visible(False)
    ax.tick_params(axis="y", length=0, pad=12, labelsize=12)
    ax = axes[1]
    ax.set_title("B  Evaluation tokens (training and refinement excluded)", loc="left", fontsize=15, pad=24)
    for row, item in zip([1, 0], rounds):
        initial = item["initial_metrics"]["total_tokens"] / 1e6
        candidate = item["candidate_metrics"]["total_tokens"] / 1e6
        ax.barh(row + 0.17, initial, height=0.28, color=LINE,
                label="Initial skill" if row == 1 else None)
        ax.barh(row - 0.17, candidate, height=0.28, color=GREEN,
                label="Refined" if row == 1 else None)
        ax.text(initial + 0.6, row + 0.17, f"{initial:.2f}M", va="center", fontsize=13)
        ax.text(candidate + 0.6, row - 0.17,
                f"{candidate:.2f}M  (+{item['evaluation_token_change_percent']:.1f}%)",
                va="center", fontsize=13, color=GREEN)
    ax.set(xlim=(0, 79), ylim=(-0.5, 1.65), yticks=[1, 0],
           yticklabels=[r.get("figure_label", r["label"]) for r in rounds], xticks=[0, 20, 40, 60],
           xlabel="Total input + output tokens (millions)")
    ax.spines[["top", "right", "left"]].set_visible(False)
    ax.tick_params(axis="y", length=0, pad=12, labelsize=12)
    ax.legend(loc="upper left", bbox_to_anchor=(0, 1.15), ncol=2, frameon=False, fontsize=12)
    fig.text(0.07, 0.025, "Intervals exclude repeated-run variability. Source: accompanying study-record.json.",
             color=MUTED, fontsize=12)
    save(fig, "appworld-results", "AppWorld paired accuracy differences and measured evaluation token totals")


def attachment_gap():
    fig, ax = canvas(7.8)
    ax.text(0.1, 7.53, "When a better grade hides a missing file", fontsize=20, weight="bold")
    ax.text(0.1, 7.05, "Request: forward the expense email and add the user's own PDF.", color=MUTED)
    box(ax, 0.2, 2.05, 4.45, 4.35, "Initial execution", color="#f4f6f7")
    box(ax, 5.35, 2.05, 4.45, 4.35, "Refined execution", color=PALE)
    ax.text(2.425, 5.35, "Outgoing email", ha="center", fontsize=15)
    ax.text(7.575, 5.35, "Outgoing email", ha="center", fontsize=15)
    box(ax, 0.63, 4.05, 3.59, 0.85, "Original expense PDF", color="white")
    box(ax, 0.63, 2.95, 3.59, 0.85, "User's additional PDF", color="white")
    box(ax, 5.78, 4.05, 3.59, 0.85, "User's additional PDF", color="white")
    ax.text(7.575, 3.45, "Original PDF: name + ID\nin quoted body text only",
            ha="center", va="center", fontsize=14, color=RUST, linespacing=1.5)
    ax.text(2.425, 2.37, "2 actual attachments", ha="center", weight="bold")
    ax.text(7.575, 2.37, "1 actual attachment", ha="center", weight="bold")
    ax.text(2.425, 1.52, "CHECKER: FAIL", ha="center", color=RUST, weight="bold", fontsize=16)
    ax.text(7.575, 1.52, "CHECKER: PASS", ha="center", color=GREEN, weight="bold", fontsize=16)
    ax.text(2.425, 1.05, "Two new attachment records;\nchecker expected one.",
            ha="center", va="center", color=MUTED, fontsize=13)
    ax.text(7.575, 1.05, "Original file omitted; recipient\naccess not established.",
            ha="center", va="center", color=MUTED, fontsize=13)
    ax.text(5, 0.22, "Observed grade improvement ≠ verified delivery of both documents",
            ha="center", fontsize=14, weight="bold", color=RUST)
    save(fig, "attachment-gap", "Schematic of DeepSeek task 4ac4a8d_2: checker success despite missing original PDF attachment")


if __name__ == "__main__":
    pipeline()
    results()
    attachment_gap()
    print("Generated three figures, each as SVG and PNG.")
