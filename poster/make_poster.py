"""Create the 48 x 36 in Background Checkers research poster."""

from pathlib import Path
import textwrap

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch, Rectangle


OUT = Path(__file__).resolve().parent
W, H = 48, 36
NAVY = "#10283F"
INK = "#183347"
MUTED = "#4F6574"
TEAL = "#087F82"
TEAL_LIGHT = "#DDF3F0"
CORAL = "#F07859"
PAPER = "#F4F8F8"
WHITE = "#FFFFFF"
BORDER = "#D6E4E6"
BLUE = "#4979A5"

plt.rcParams.update({"font.family": "DejaVu Sans", "pdf.fonttype": 42})
fig = plt.figure(figsize=(W, H), facecolor=PAPER)
ax = fig.add_axes([0, 0, 1, 1])
ax.set_xlim(0, W)
ax.set_ylim(0, H)
ax.axis("off")


def rect(x, y, w, h, fill=WHITE, edge=None, radius=0.22, lw=1.3):
    patch = FancyBboxPatch(
        (x, y), w, h,
        boxstyle=f"round,pad=0,rounding_size={radius}",
        facecolor=fill,
        edgecolor=edge or fill,
        linewidth=lw,
    )
    ax.add_patch(patch)
    return patch


def txt(x, y, s, size=18, color=INK, weight="normal", ha="left", va="top", **kw):
    return ax.text(x, y, s, fontsize=size, color=color, weight=weight,
                   ha=ha, va=va, **kw)


def wrapped(x, y, s, width, size=18, line=1.24, color=INK, weight="normal"):
    # Width is in characters; deliberate line breaks are preserved.
    lines = []
    for paragraph in s.split("\n"):
        lines.extend(textwrap.wrap(paragraph, width=width, break_long_words=False)
                     if paragraph else [""])
    artist = txt(x, y, "\n".join(lines), size=size, color=color, weight=weight,
                 linespacing=line)
    return artist, len(lines)


def card(x, y, w, h, title, num=None):
    rect(x, y, w, h, WHITE, BORDER)
    ax.add_patch(Rectangle((x, y + h - 0.12), w, 0.12, color=TEAL, linewidth=0))
    txt(x + 0.47, y + h - 0.49, title.upper(), size=22, color=TEAL, weight="bold")
    if num:
        txt(x + w - 0.46, y + h - 0.46, num, size=18, color="#8BA0AA", weight="bold", ha="right")


def bullet(x, y, s, width=48, size=17.5, line=1.21, color=INK):
    ax.add_patch(plt.Circle((x + 0.12, y - 0.15), 0.078, color=CORAL))
    _, n = wrapped(x + 0.42, y, s, width, size=size, line=line, color=color)
    return y - n * size / 72 * line - 0.22


# Header follows the broad title/subtitle treatment of the supplied references.
ax.add_patch(Rectangle((0, 31.25), W, 4.75, color=NAVY, linewidth=0))
ax.add_patch(Rectangle((0, 31.12), W, 0.13, color=CORAL, linewidth=0))
txt(1.35, 35.35, "BACKGROUND CHECKERS", size=61, color=WHITE, weight="bold")
txt(1.40, 34.18, "A lightweight, evidence-grounded fact-checking pipeline",
    size=29, color="#D6EBED")
txt(1.40, 32.82, "Anthony Man  ·  Amari Thomas  ·  Braeden Alonge  ·  Max Schemenauer",
    size=21.5, color=WHITE)
txt(1.40, 32.18, "CSC 5870  |  LLM Post-Training & Retrieval  |  2026",
    size=17.5, color="#BED5DD")

rect(1.32, 28.55, 45.36, 1.85, TEAL_LIGHT, TEAL, radius=0.20, lw=1.4)
txt(2.0, 29.96, "RESEARCH QUESTION", size=16.5, color=TEAL, weight="bold")
wrapped(2.0, 29.52,
        "Can a small, structured model help people inspect factual claims by finding and citing relevant web evidence?",
        109, size=23.5, line=1.08, color=NAVY, weight="bold")

X1, X2, X3 = 1.32, 16.98, 32.64
CW = 14.04

# LEFT COLUMN
card(X1, 21.43, CW, 6.57, "Motivation & objective", "01")
wrapped(X1 + 0.50, 26.95,
        "Fluent language-model answers can contain confident but unsupported facts. Checking every statement manually takes time.",
        49, size=20, line=1.26)
txt(X1 + 0.50, 24.43, "OUR GOAL", size=17, color=TEAL, weight="bold")
wrapped(X1 + 0.50, 23.99,
        "Turn a passage into checkable claims, gather web evidence, and return a cited, inspectable assessment for each claim.",
        49, size=19, line=1.25)
txt(X1 + 0.50, 22.05,
    "A preliminary review aid for people—not a truth oracle.",
    size=16.5, color=MUTED, style="italic")

card(X1, 15.55, CW, 5.40, "Training setup", "02")
txt(X1 + 0.51, 19.89, "Qwen3.5-4B + LoRA", size=27, color=NAVY, weight="bold")
wrapped(X1 + 0.51, 19.20,
        "One multitask adapter produces machine-readable JSON for all four pipeline stages.",
        48, size=18.5)
ax.plot([X1 + 0.51, X1 + CW - 0.51], [17.87, 17.87], color=BORDER, lw=1.5)
txt(X1 + 0.52, 17.49, "10,000", size=30, color=TEAL, weight="bold")
txt(X1 + 4.02, 17.34, "pilot training records", size=17.5, color=MUTED)
txt(X1 + 0.52, 16.63, "1,000", size=30, color=TEAL, weight="bold")
txt(X1 + 4.02, 16.48, "pilot held-out records", size=17.5, color=MUTED)

card(X1, 8.25, CW, 6.82, "Data & evaluation", "03")
wrapped(X1 + 0.51, 14.04,
        "Public fact-checking and claim datasets were converted into four task-specific JSONL sets, then sampled evenly for the pilot.",
        49, size=18.5)
rect(X1 + 0.51, 10.84, CW - 1.02, 1.63, TEAL_LIGHT, radius=0.15)
txt(X1 + 0.83, 12.12, "2,075,390", size=34, color=TEAL, weight="bold")
txt(X1 + 5.22, 11.95, "converted task records", size=17.2, color=INK)
txt(X1 + 0.51, 10.35, "FIXED AUTOMATED TEST", size=16.5, color=TEAL, weight="bold")
wrapped(X1 + 0.51, 9.88,
        "96 benchmark-derived examples · 24 per task. Human review is in progress; these scores are preliminary.",
        52, size=17.5, line=1.2)

card(X1, 1.50, CW, 6.27, "Why this matters", "04")
bullet(X1 + 0.49, 6.66,
       "Users see the exact claim, evidence, source links, and an explanation.",
       width=46, size=18)
bullet(X1 + 0.49, 5.43,
       "Insufficient Evidence is an explicit outcome when sources are missing or conflict.",
       width=46, size=18)
bullet(X1 + 0.49, 4.07,
       "The current deliverable is a controlled command-line prototype that writes a JSON audit report.",
       width=46, size=18)
txt(X1 + 0.51, 2.16, "Browser extension: proposed future interface", size=16.5,
    color=MUTED, style="italic")

# MIDDLE COLUMN
card(X2, 14.58, CW, 13.42, "System workflow", "05")
txt(X2 + 0.51, 26.97, "MODEL STAGES", size=16.5, color=TEAL, weight="bold")
steps = [
    ("1", "Claim extraction", "Separate checkable facts from opinions, advice, and filler."),
    ("2", "Search planning", "Write a concise query that preserves names, dates, and quantities."),
    ("3", "Evidence selection", "Choose relevant excerpts; keep source IDs and text faithful."),
    ("4", "Claim evaluation", "Label Supported, Contradicted, or Insufficient Evidence."),
]
step_y = [24.12, 21.28, 18.44, 15.60]
for (number, title, description), y in zip(steps, step_y):
    rect(X2 + 0.51, y, CW - 1.02, 2.34, PAPER, BORDER, radius=0.14)
    rect(X2 + 0.78, y + 0.59, 1.02, 1.02, TEAL, radius=0.16)
    txt(X2 + 1.29, y + 1.34, number, size=24, color=WHITE,
        weight="bold", ha="center", va="center")
    txt(X2 + 2.11, y + 1.87, title, size=21, color=NAVY, weight="bold")
    wrapped(X2 + 2.11, y + 1.29, description, 40, size=16.6, line=1.15)
for upper, lower in zip(step_y[:-1], step_y[1:]):
    ax.add_patch(FancyArrowPatch((X2 + CW / 2, upper - 0.12),
                                 (X2 + CW / 2, lower + 2.46),
                                 arrowstyle="-|>", mutation_scale=21,
                                 color=TEAL, lw=2.0))

card(X2, 7.45, CW, 6.65, "Retrieval & guardrails", "06")
bullet(X2 + 0.49, 13.02,
       "The application runs web search, fetches pages, and provides normalized results to the model.",
       width=45, size=17.4)
bullet(X2 + 0.49, 11.64,
       "Selected titles, URLs, and excerpts are restored from retrieved records rather than trusted from generated text.",
       width=45, size=17.4)
bullet(X2 + 0.49, 10.05,
       "URL deduplication, a three-source cap, bounded query refinement, and claim-level error handling limit failures.",
       width=45, size=17.4)
wrapped(X2 + 0.51, 8.43,
        "Output: claim-level labels, explanations, citations, search history, and errors in a JSON audit report.",
        51, size=16.5, color=MUTED)

card(X2, 1.50, CW, 5.46, "Example of the user-facing logic", "07")
rect(X2 + 0.51, 4.80, CW - 1.02, 1.31, PAPER, radius=0.14)
txt(X2 + 0.77, 5.81, 'CLAIM  “The Eiffel Tower is 500 metres tall.”',
    size=17.2, color=NAVY, weight="bold")
txt(X2 + 0.53, 4.29, "SEARCH  →  RETRIEVE  →  COMPARE", size=18.2,
    color=TEAL, weight="bold")
rect(X2 + 0.51, 2.38, CW - 1.02, 1.44, "#FCEDE8", radius=0.14)
txt(X2 + 0.77, 3.54, "CONTRADICTED", size=21, color="#B24E35", weight="bold")
wrapped(X2 + 4.23, 3.50,
        "Retrieved pages reported approximately 324–330 m; the audit report keeps citations.",
        34, size=16.0, line=1.15)
txt(X2 + 0.52, 1.99, "Observed in a local smoke test; not a general accuracy claim.",
    size=15.1, color=MUTED, style="italic")

# RIGHT COLUMN
card(X3, 13.94, CW, 14.06, "Measured results", "08")
txt(X3 + 0.52, 26.90, "SELECTED STEP-200 CHECKPOINT", size=17, color=NAVY, weight="bold")
txt(X3 + 0.52, 26.29, "Qwen3.5-4B · 96-example automated suite", size=16.5, color=MUTED)

metrics = [
    ("No-claim accuracy", 0.3333, 0.8889, "8 / 9 negative cases"),
    ("Exact evidence copy", 0.5938, 1.0, "selected source fields"),
    ("Verdict accuracy", 0.7917, 0.7917, "19 / 24 verdict cases"),
]
bar_y = [24.63, 21.98, 19.33]
for (label, base, tuned, detail), y in zip(metrics, bar_y):
    txt(X3 + 0.52, y + 0.85, label, size=18.1, color=NAVY, weight="bold")
    txt(X3 + CW - 0.52, y + 0.82, detail, size=14.5, color=MUTED, ha="right")
    bx = X3 + 0.52
    bw = 8.88
    rect(bx, y + 0.32, bw, 0.23, "#E2ECEE", radius=0.05)
    rect(bx, y - 0.11, bw, 0.23, "#E2ECEE", radius=0.05)
    rect(bx, y + 0.32, bw * base, 0.23, BLUE, radius=0.05)
    rect(bx, y - 0.11, bw * tuned, 0.23, TEAL, radius=0.05)
    txt(X3 + 9.65, y + 0.55, f"Base {base:.1%}", size=14.3, color=BLUE)
    txt(X3 + 9.65, y + 0.12, f"Tuned {tuned:.1%}", size=14.3, color=TEAL)

ax.plot([X3 + 0.52, X3 + CW - 0.52], [18.54, 18.54], color=BORDER, lw=1.5)
txt(X3 + 0.52, 18.18, "OTHER SELECTED TASK METRICS", size=16.5,
    color=TEAL, weight="bold")
result_rows = [
    ("Claim extraction", "Exact-text micro-F1", "0.416"),
    ("Search planning", "Target query token F1", "0.611"),
    ("Evidence selection", "Stance accuracy", "83.3%"),
    ("Claim evaluation", "Cited source-ID F1", "1.000"),
]
for i, (stage, metric, value) in enumerate(result_rows):
    y = 17.53 - 0.74 * i
    if i % 2 == 0:
        rect(X3 + 0.51, y - 0.48, CW - 1.02, 0.69, PAPER, radius=0.08)
    txt(X3 + 0.72, y + 0.05, stage, size=15.2, color=INK)
    txt(X3 + 5.23, y + 0.05, metric, size=15.2, color=MUTED)
    txt(X3 + CW - 0.73, y + 0.05, value, size=16.5,
        color=TEAL, weight="bold", ha="right")
wrapped(X3 + 0.53, 14.85,
        "One case changes a per-task rate by 4.17 percentage points; the suite is too small for broad reliability claims.",
        56, size=14.8, line=1.12, color=MUTED)

card(X3, 8.18, CW, 5.28, "Interpretation", "09")
bullet(X3 + 0.49, 12.35,
       "The tuned model learned structured outputs and copied selected evidence exactly on this suite.",
       width=45, size=17.4)
bullet(X3 + 0.49, 10.89,
       "Claim boundaries remain difficult; exact-text F1 is strict and may penalize equivalent wording.",
       width=45, size=17.4)
bullet(X3 + 0.49, 9.43,
       "Verdict accuracy matched the base model and was below the first pilot checkpoint.",
       width=45, size=17.4)

card(X3, 1.50, CW, 6.20, "Limitations & next steps", "10")
bullet(X3 + 0.49, 6.61,
       "Benchmark evidence is cleaner than live web pages; source independence is approximate.",
       width=45, size=17.2)
bullet(X3 + 0.49, 5.24,
       "Complete human review and freeze a project-specific evaluation set.",
       width=45, size=17.2)
bullet(X3 + 0.49, 4.01,
       "Focus data repair on claim boundaries, query relevance, and verdict confusion.",
       width=45, size=17.2)
wrapped(X3 + 0.52, 2.72,
        "Sources: project proposal; DATA_BUILD.txt; EVALUATION_RESULTS.json; MODEL_CAPABILITIES.md; PROJECT_PROGRESS.md.",
        57, size=13.8, line=1.12, color=MUTED)

txt(1.35, 0.72,
    "BACKGROUND CHECKERS  ·  CSC 5870  ·  Results recorded 9 Nov 2026  ·  Poster prepared from the project repository",
    size=14.7, color=MUTED)
txt(46.65, 0.72, "48 × 36 in", size=14.7, color=MUTED, ha="right")

OUT.mkdir(parents=True, exist_ok=True)
fig.savefig(OUT / "background_checkers_research_poster.pdf", format="pdf",
            facecolor=PAPER, bbox_inches=None, pad_inches=0)
fig.savefig(OUT / "background_checkers_research_poster_preview.png", format="png",
            dpi=72, facecolor=PAPER, bbox_inches=None, pad_inches=0)
plt.close(fig)
