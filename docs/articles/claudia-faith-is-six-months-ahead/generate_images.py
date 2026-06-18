"""
Image generator for the 'Claudia Faith is six months ahead' article.
Bloomberg-terminal dark theme, monospace, Phinance house style.
"""
import matplotlib.pyplot as plt
import matplotlib.patches as patches
from pathlib import Path

OUT = Path(__file__).parent

BG = "#0d1117"
PANEL = "#161b22"
GREEN = "#00ff41"
GOLD = "#f0b400"
RED = "#e53935"
WHITE = "#ffffff"
DIM = "#8b949e"


def hero_banner():
    fig, ax = plt.subplots(figsize=(14, 7.5), facecolor=BG)
    ax.set_facecolor(BG)
    ax.axis("off")

    # Title
    plt.text(0.5, 0.91, "SHE'S SIX MONTHS AHEAD OF ME.",
             fontsize=30, color=WHITE, ha="center", fontweight="bold",
             fontfamily="monospace")
    plt.text(0.5, 0.83, "MY STACK FACES THE OTHER DIRECTION.",
             fontsize=22, color=GREEN, ha="center", fontweight="bold",
             fontfamily="monospace")

    # Left column: Claudia's 5 stages
    left_x = 0.06
    plt.text(left_x, 0.70, "@CLAUDIAFAITH'S STACK", fontsize=13, color=GOLD,
             fontweight="bold", fontfamily="monospace")
    plt.text(left_x, 0.66, "(closed loop, output-side)", fontsize=10, color=DIM,
             fontfamily="monospace")
    items = [
        "JAN 23 - Notes Scheduler",
        "JAN 28 - Voice-Trained Claude",
        "FEB 04 - Carousel Generator",
        "FEB 12 - Multi-Newsletter Agent",
        "MAY 20 - Conversion Feedback Loop",
    ]
    for i, item in enumerate(items):
        plt.text(left_x, 0.59 - i * 0.06, item, fontsize=12, color=WHITE,
                 fontfamily="monospace")

    # Right column: two open ends
    right_x = 0.52
    plt.text(right_x, 0.70, "THE PHUND'S STACK", fontsize=13, color=GOLD,
             fontweight="bold", fontfamily="monospace")
    plt.text(right_x, 0.66, "(open at both ends)", fontsize=10, color=DIM,
             fontfamily="monospace")

    # End one: intake
    plt.text(right_x, 0.59, "END 1 / INTAKE", fontsize=12, color=GREEN,
             fontweight="bold", fontfamily="monospace")
    plt.text(right_x, 0.54, "47 Substacks tracked", fontsize=11, color=WHITE,
             fontfamily="monospace")
    plt.text(right_x, 0.50, "200 likes/wk via engage.ts", fontsize=11, color=WHITE,
             fontfamily="monospace")
    plt.text(right_x, 0.46, "research/ dossier system", fontsize=11, color=WHITE,
             fontfamily="monospace")

    # End two: P&L
    plt.text(right_x, 0.38, "END 2 / P&L RECEIPTS", fontsize=12, color=GREEN,
             fontweight="bold", fontfamily="monospace")
    plt.text(right_x, 0.33, "DDD:  +$140.93 / 32% / 113d", fontsize=11, color=WHITE,
             fontfamily="monospace")
    plt.text(right_x, 0.29, "BTG:  +$591 open / live", fontsize=11, color=WHITE,
             fontfamily="monospace")
    plt.text(right_x, 0.25, "Tasty: +$62.06 / 11.6% / 9w", fontsize=11, color=WHITE,
             fontfamily="monospace")

    # Footer
    plt.text(0.5, 0.10, "MOMENTUM PHINANCE | THE PHUND",
             fontsize=11, color=DIM, ha="center", fontfamily="monospace")
    plt.text(0.5, 0.05, "2026.05.25",
             fontsize=10, color=DIM, ha="center", fontfamily="monospace")

    plt.savefig(OUT / "hero_banner.png", facecolor=BG, dpi=110, bbox_inches="tight")
    plt.close()


def lineage():
    fig, ax = plt.subplots(figsize=(14, 8), facecolor=BG)
    ax.set_facecolor(BG)
    ax.axis("off")

    plt.text(0.5, 0.94, "THE @CLAUDIAFAITH LINEAGE",
             fontsize=26, color=WHITE, ha="center", fontweight="bold",
             fontfamily="monospace")
    plt.text(0.5, 0.88, "FIVE POSTS. FOUR MONTHS. ALL PUBLIC.",
             fontsize=13, color=GREEN, ha="center", fontweight="bold",
             fontfamily="monospace")

    stages = [
        ("JAN 23", "Notes Scheduler",       "168", "Chrome extension. Free.\nReplaced $30/mo tools."),
        ("JAN 28", "Voice-Trained Claude",  " 78", "One CLAUDE.md, one command.\n8 deliverables per topic."),
        ("FEB 04", "Carousel Generator",    "102", "Claude Code + Gemini Imagen.\nFull script published."),
        ("FEB 12", "Multi-Newsletter Agent", "133", "Three pubs, one folder.\n'I accidentally built an agent.'"),
        ("MAY 20", "Conversion Feedback",   " 32", "Puppeteer scrapes dashboard.\nNotes weighted by sub conversion."),
    ]

    y_start = 0.78
    row_h = 0.13
    for i, (date, title, hearts, body) in enumerate(stages):
        y = y_start - i * row_h
        # Date column
        plt.text(0.06, y, date, fontsize=14, color=GOLD,
                 fontweight="bold", fontfamily="monospace")
        # Title column
        plt.text(0.22, y, title, fontsize=15, color=WHITE,
                 fontweight="bold", fontfamily="monospace")
        # Hearts
        plt.text(0.58, y, f"{hearts.strip()}h", fontsize=14, color=GREEN,
                 fontweight="bold", fontfamily="monospace")
        # Body
        for j, line in enumerate(body.split("\n")):
            plt.text(0.68, y - j * 0.025, line, fontsize=10,
                     color=DIM, fontfamily="monospace")

    # Footer arrow
    plt.text(0.5, 0.06, "FIVE STAGES, ZERO PAYWALLS (UNTIL FEB 19)",
             fontsize=11, color=DIM, ha="center", fontfamily="monospace")

    plt.savefig(OUT / "infographic_lineage.png", facecolor=BG, dpi=110, bbox_inches="tight")
    plt.close()


def downstream():
    fig, ax = plt.subplots(figsize=(14, 7), facecolor=BG)
    ax.set_facecolor(BG)
    ax.axis("off")

    plt.text(0.5, 0.92, "DOWNSTREAM OF WHAT",
             fontsize=26, color=WHITE, ha="center", fontweight="bold",
             fontfamily="monospace")
    plt.text(0.5, 0.86, "TWO LOOPS. BOTH VALID. DIFFERENT BACKBONES.",
             fontsize=12, color=DIM, ha="center", fontfamily="monospace")

    def stack(x, title, title_color, items, item_color):
        plt.text(x, 0.74, title, fontsize=16, color=title_color,
                 fontweight="bold", ha="center", fontfamily="monospace")
        for i, item in enumerate(items):
            y = 0.62 - i * 0.10
            rect = patches.Rectangle((x - 0.18, y - 0.035), 0.36, 0.07,
                                     linewidth=2, edgecolor=item_color,
                                     facecolor=PANEL, alpha=0.95)
            ax.add_patch(rect)
            plt.text(x, y, item, fontsize=13, color=item_color,
                     fontweight="bold", ha="center", va="center",
                     fontfamily="monospace")
            if i < len(items) - 1:
                plt.text(x, y - 0.07, "v", fontsize=16, color=DIM,
                         ha="center", fontfamily="monospace")

    stack(0.28, "@CLAUDIAFAITH", GOLD,
          ["Notes & Articles", "Engagement", "Subscribers", "Paid Conversions"],
          GREEN)

    stack(0.72, "THE PHUND", GOLD,
          ["Read 47 Substacks (intake)", "Trade & log P&L (Tradier)", "Ghost Blog & Notes", "Subscribers"],
          GREEN)

    plt.text(0.5, 0.10, "HER LOOP CLOSES ON ENGAGEMENT. MINE FORKS INTO READING AND TRADING.",
             fontsize=12, color=WHITE, ha="center",
             fontweight="bold", fontfamily="monospace")
    plt.text(0.5, 0.05, "PICK THE SHAPE THAT MATCHES THE INPUTS YOU ALREADY HAVE.",
             fontsize=11, color=DIM, ha="center", fontfamily="monospace")

    plt.savefig(OUT / "infographic_downstream.png", facecolor=BG, dpi=110, bbox_inches="tight")
    plt.close()


if __name__ == "__main__":
    hero_banner()
    lineage()
    downstream()
    print(f"Wrote 3 images to {OUT}/")
