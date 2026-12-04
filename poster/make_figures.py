"""Poster figures for the CSC 5870 48 x 36 in poster (placed in Google Slides).

Numbers come from Documentation/EVALUATION_RESULTS.json (base vs repaired_step200)
and the Eiffel Tower live run recorded in Documentation/PROJECT_PROGRESS.md.
Run: python poster/make_figures.py  ->  poster/figures/*.png at 300 dpi.
"""

from pathlib import Path
import json

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "poster" / "figures"
OUT.mkdir(parents=True, exist_ok=True)

GREEN = "#154734"
GOLD = "#C69214"
GRAY = "#9AA0A6"
TEXT = "#1F2933"
CARD = "#F2F5F3"
WHITE = "#FFFFFF"
DPI = 300

plt.rcParams.update({
    "font.family": "sans-serif",
    "font.sans-serif": ["Arial", "Helvetica", "DejaVu Sans"],
    "text.color": TEXT,
    "axes.labelcolor": TEXT,
    "xtick.color": TEXT,
    "ytick.color": TEXT,
})


def canvas(w, h):
    fig = plt.figure(figsize=(w, h), facecolor=WHITE)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, w)
    ax.set_ylim(0, h)
    ax.axis("off")
    return fig, ax


def box(ax, x, y, w, h, fill=CARD, edge=None, lw=3, r=0.18):
    ax.add_patch(FancyBboxPatch((x, y), w, h,
                                boxstyle=f"round,pad=0,rounding_size={r}",
                                facecolor=fill, edgecolor=edge or fill, linewidth=lw))


def arrow(ax, p0, p1, color=GREEN, lw=5, ls="-"):
    ax.add_patch(FancyArrowPatch(p0, p1, arrowstyle="-|>", mutation_scale=48,
                                 color=color, lw=lw, linestyle=ls,
                                 shrinkA=0, shrinkB=0))


def save(fig, name):
    fig.savefig(OUT / name, dpi=DPI, facecolor=WHITE)
    plt.close(fig)


# ---------------------------------------------------------------- pipeline
def fig_pipeline():
    W, H = 14.5, 9.0
    fig, ax = canvas(W, H)

    # Row 1: input -> 1 -> 2 ; Row 2: 3 -> 4 -> output (snake layout)
    bw, bh = 3.9, 2.05
    xs = [0.45, 5.3, 10.15]
    y1, y2 = 6.1, 1.6
    stages = [
        (xs[0], y1, "Input text", None, WHITE, GREEN),
        (xs[1], y1, "Claim\nextraction", "1", CARD, None),
        (xs[2], y1, "Search\nplanning", "2", CARD, None),
        (xs[2], y2, "Evidence\nselection", "3", CARD, None),
        (xs[1], y2, "Claim\nevaluation", "4", CARD, None),
        (xs[0], y2, "Verdict +\ncited evidence", None, GREEN, None),
    ]
    for x, y, label, num, fill, edge in stages:
        box(ax, x, y, bw, bh, fill=fill, edge=edge, lw=4)
        color = WHITE if fill == GREEN else TEXT
        if num:
            ax.text(x + 0.42, y + bh - 0.38, num, fontsize=30, weight="bold",
                    color=GOLD, ha="center", va="center")
        ax.text(x + bw / 2, y + bh / 2, label, fontsize=34, weight="bold",
                color=color, ha="center", va="center", linespacing=1.1)

    g = 0.08
    arrow(ax, (xs[0] + bw + g, y1 + bh / 2), (xs[1] - g, y1 + bh / 2))
    arrow(ax, (xs[1] + bw + g, y1 + bh / 2), (xs[2] - g, y1 + bh / 2))
    arrow(ax, (xs[1] - g, y2 + bh / 2), (xs[0] + bw + g, y2 + bh / 2))
    arrow(ax, (xs[2] - g, y2 + bh / 2), (xs[1] + bw + g, y2 + bh / 2))
    # 2 -> 3 runs through web search (gold), drawn down the right side
    cx = xs[2] + bw / 2
    arrow(ax, (cx, y1 - g), (cx, y2 + bh + g), color=GOLD, lw=5)
    ax.text(cx - 0.25, (y1 + y2 + bh) / 2, "Web search\n+ page fetch", fontsize=28,
            weight="bold", color=GOLD, ha="right", va="center", linespacing=1.1)

    # Refinement loop 3 -> 2 (pipeline.py: needs_refinement, max_refinements=1)
    ax.add_patch(FancyArrowPatch((xs[2] - g, y2 + bh * 0.72), (xs[2] - g, y1 + bh * 0.22),
                                 connectionstyle="arc3,rad=-0.45", arrowstyle="-|>",
                                 mutation_scale=48, color=GREEN, lw=4.5, linestyle=(0, (4, 2)),
                                 shrinkA=0, shrinkB=0))
    ax.text(8.55, (y1 + y2 + bh) / 2,
            "Not enough evidence?\nWrite a new query\n(up to 1 retry)",
            fontsize=26, color=GREEN, ha="right", va="center", linespacing=1.15)

    # One adapter serves stages 1-4
    ax.text(xs[0] + 0.1, (y1 + y2 + bh) / 2,
            "One LoRA adapter on\nQwen3.5-4B runs 1–4",
            fontsize=28, color=GREEN, weight="bold", ha="left", va="center",
            linespacing=1.15)
    ax.text(W / 2, 0.7, "Search and retrieval are app code, not the model",
            fontsize=26, color=TEXT, ha="center", va="center", style="italic")
    save(fig, "fig_pipeline.png")


# ----------------------------------------------------------------- results
def fig_results():
    # Rescored on the fixed 96-item suite with the DRAFT human corrections applied
    # (scripts/rescore_corrected.py -> runs/human-review/rescored-96-corrected.json).
    data = json.loads((ROOT / "runs/human-review/rescored-96-corrected.json").read_text())
    base = data["models"]["base"]
    tuned = data["models"]["repaired_step200"]
    D = chr(8224)  # dagger: labels not yet human-checked
    metrics = [  # (label, task, key, n text)
        ("Valid\nJSON", "claim_extraction", "strict_schema_rate", "n=24"),
        ("No-claim\naccuracy" + D, "claim_extraction", "no_claim_accuracy", "n=9"),
        ("Numbers\nin query", "search_planning", "target_number_preservation_rate", "n=24"),
        ("Exact\ncopy", "evidence_selection", "evidence_copy_rate", "n=32/30"),
        ("Evidence\nstance", "evidence_selection", "stance_accuracy", "n=20/30"),
        ("Verdict\naccuracy", "claim_evaluation", "label_accuracy", "n=24"),
        ("Citation\nF1","claim_evaluation", "mean_source_id_f1", "n=24"),
    ]
    W, H = 14.5, 8.5
    fig = plt.figure(figsize=(W, H), facecolor=WHITE)
    ax = fig.add_axes([0.085, 0.285, 0.9, 0.52])
    n = len(metrics)
    width = 0.38
    for i, (label, task, key, _) in enumerate(metrics):
        b, t = base[task][key] * 100, tuned[task][key] * 100
        ax.bar(i - width / 2, b, width, color=GRAY, zorder=2)
        ax.bar(i + width / 2, t, width, color=GREEN, zorder=2)
        ax.text(i - width / 2, b + 2, f"{b:.0f}", ha="center", va="bottom",
                fontsize=27, color=TEXT)
        ax.text(i + width / 2, t + 2, f"{t:.0f}", ha="center", va="bottom",
                fontsize=27, color=GREEN, weight="bold")
    ax.set_xticks(range(n))
    ax.set_xticklabels([f"{m[0]}\n{m[3]}" for m in metrics], fontsize=26, linespacing=1.05)
    ax.set_ylim(0, 100)
    ax.set_yticks([0, 25, 50, 75, 100])
    ax.set_yticklabels(["0%", "25%", "50%", "75%", "100%"], fontsize=26)
    ax.tick_params(axis="x", length=0, pad=12)
    ax.tick_params(axis="y", length=0, pad=8)
    ax.grid(axis="y", color="#E3E7EA", lw=1.5, zorder=0)
    for s in ["top", "right", "left"]:
        ax.spines[s].set_visible(False)
    ax.spines["bottom"].set_color(TEXT)
    ax.spines["bottom"].set_linewidth(2)
    ax.set_xlim(-0.6, n - 0.4)

    # Legend above the plot, note in the bottom-left
    lx, ly = 0.085, 0.935
    fig.patches.append(FancyBboxPatch((lx, ly - 0.022), 0.022, 0.044, transform=fig.transFigure,
                                      boxstyle="square,pad=0", color=GRAY))
    fig.text(lx + 0.03, ly, "Base Qwen3.5-4B", fontsize=30, va="center")
    lx2 = 0.42
    fig.patches.append(FancyBboxPatch((lx2, ly - 0.022), 0.022, 0.044, transform=fig.transFigure,
                                      boxstyle="square,pad=0", color=GREEN))
    fig.text(lx2 + 0.03, ly, "LoRA step 200", fontsize=30, va="center",
             color=GREEN, weight="bold")
    fig.text(0.985, 0.035, "Scored on 96 test items: 73 labels human-checked, " + D + " not yet checked",
             fontsize=26, ha="right", va="bottom", color=TEXT, style="italic")
    fig.savefig(OUT / "fig_results.png", dpi=DPI, facecolor=WHITE)
    plt.close(fig)


# ----------------------------------------------------------------- example
def fig_example():
    W, H = 14.5, 9.0
    fig, ax = canvas(W, H)
    # Row 1: Input -> Claim -> Search ; Row 2: Evidence -> Verdict
    # Run facts: PROJECT_PROGRESS.md (live run 2026-11-10). Evidence quote: the
    # English Wikipedia "Eiffel Tower" article, checked 2026-12-03.
    cards_top = [
        (0.45, "INPUT", "3 statements on\nthe Eiffel Tower,\nsplit into 4 claims"),
        (5.3, "CLAIM", "“The Eiffel Tower\nis 500 metres tall.”"),
        (10.15, "SEARCH", "1 web search,\nno retry needed"),
    ]
    cw, ch, y1 = 3.9, 2.9, 5.6
    for x, tag, body in cards_top:
        box(ax, x, y1, cw, ch)
        ax.text(x + 0.35, y1 + ch - 0.4, tag, fontsize=27, weight="bold",
                color=GOLD, va="center")
        ax.text(x + 0.35, y1 + ch - 0.85, body, fontsize=30, color=TEXT,
                va="top", linespacing=1.2)
    g = 0.08
    for x0, x1 in [(0.45 + cw, 5.3), (5.3 + cw, 10.15)]:
        arrow(ax, (x0 + g, y1 + ch / 2), (x1 - g, y1 + ch / 2))

    y2, ch2 = 0.5, 3.1
    ex, ew = 0.45, 6.9
    box(ax, ex, y2, ew, ch2)
    ax.text(ex + 0.35, y2 + ch2 - 0.4, "EVIDENCE · Wikipedia", fontsize=27,
            weight="bold", color=GOLD, va="center")
    ax.text(ex + 0.35, y2 + ch2 - 0.85,
            "“The tower is 330 metres\n(1,083 ft) tall”",
            fontsize=30, color=TEXT, va="top", linespacing=1.2)
    box(ax, ex + 0.35, y2 + 0.3, 3.95, 0.62, fill=WHITE, edge=GOLD, lw=3, r=0.1)
    ax.text(ex + 0.35 + 3.95 / 2, y2 + 0.61, "contradicts the claim", fontsize=26,
            color=TEXT, weight="bold", ha="center", va="center")

    vx, vw = 8.3, 5.75
    box(ax, vx, y2, vw, ch2, fill=GREEN)
    ax.text(vx + 0.35, y2 + ch2 - 0.4, "VERDICT", fontsize=27, weight="bold",
            color=GOLD, va="center")
    ax.text(vx + 0.35, y2 + ch2 - 0.85, "Contradicted", fontsize=40,
            weight="bold", color=WHITE, va="top")
    ax.text(vx + 0.35, y2 + 0.35, "Sources say about\n330 m, not 500 m", fontsize=28,
            color=WHITE, va="bottom", linespacing=1.15)

    # Search (top right) down-left to Evidence, Evidence -> Verdict
    arrow(ax, (12.1, y1 - g), (ex + ew - 0.8, y2 + ch2 + g))
    arrow(ax, (ex + ew + g, y2 + ch2 / 2), (vx - g, y2 + ch2 / 2))
    save(fig, "fig_example.png")


if __name__ == "__main__":
    fig_pipeline()
    fig_results()
    fig_example()
    for p in sorted(OUT.glob("*.png")):
        from PIL import Image
        print(p.name, Image.open(p).size)
