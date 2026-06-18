"""
Image generator for: While Everyone Chased the SpaceX IPO, the Value Funds Quietly Dumped Google
Dark Bloomberg-terminal aesthetic. Data from value-complex run, Avantis AVUV + AVLV, as-of 2026-06-12.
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
BLUE = "#58a6ff"
WHITE = "#ffffff"
GREY = "#8b949e"
TEXT = "#c9d1d9"
MONO = "monospace"


def _frame(ax):
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")
    for y in (0.25, 0.5, 0.75):
        ax.axhline(y=y, color=WHITE, alpha=0.02, linestyle="--")
    for x in (0.25, 0.5, 0.75):
        ax.axvline(x=x, color=WHITE, alpha=0.02, linestyle="--")


def hero_banner():
    fig, ax = plt.subplots(figsize=(12, 6.3), facecolor=BG)
    ax.set_facecolor(BG)
    _frame(ax)

    ax.text(0.5, 0.88, "THE VALUE COMPLEX vs THE ROCKET", fontsize=30, color=WHITE,
            ha="center", fontweight="bold", fontfamily=MONO)
    ax.text(0.5, 0.79, "AVANTIS AVUV + AVLV  ·  PER-FUND HOLDINGS  ·  AS-OF 2026-06-12",
            fontsize=12.5, color=GOLD, ha="center", fontweight="bold", fontfamily=MONO)

    # Left: what they sold
    sell = patches.Rectangle((0.06, 0.20), 0.40, 0.46, linewidth=2,
                             edgecolor=RED, facecolor=PANEL, alpha=0.95)
    ax.add_patch(sell)
    ax.text(0.26, 0.59, "SOLD", fontsize=22, color=RED, ha="center",
            fontweight="bold", fontfamily=MONO)
    ax.text(0.26, 0.50, "GOOG", fontsize=34, color=WHITE, ha="center",
            fontweight="bold", fontfamily=MONO)
    ax.text(0.26, 0.41, "fully exited by AVLV", fontsize=12, color=TEXT,
            ha="center", fontfamily=MONO, style="italic")
    ax.text(0.26, 0.31, "mega-cap growth, gone", fontsize=11.5, color=GREY,
            ha="center", fontfamily=MONO)
    ax.text(0.26, 0.255, "the week SpaceX IPO'd", fontsize=11.5, color=GREY,
            ha="center", fontfamily=MONO)

    # Right: what they bought
    buy = patches.Rectangle((0.54, 0.20), 0.40, 0.46, linewidth=2,
                            edgecolor=GREEN, facecolor=PANEL, alpha=0.95)
    ax.add_patch(buy)
    ax.text(0.74, 0.59, "LEANING IN", fontsize=22, color=GREEN, ha="center",
            fontweight="bold", fontfamily=MONO)
    ax.text(0.74, 0.50, "FINANCIALS", fontsize=24, color=WHITE, ha="center",
            fontweight="bold", fontfamily=MONO)
    ax.text(0.74, 0.42, "+  CONSUMER CYCLICALS", fontsize=14, color=WHITE,
            ha="center", fontweight="bold", fontfamily=MONO)
    ax.text(0.74, 0.31, "small AND large value agree", fontsize=11.5, color=GREY,
            ha="center", fontfamily=MONO)
    ax.text(0.74, 0.255, "SNEX streaking in both books", fontsize=11.5, color=GREY,
            ha="center", fontfamily=MONO)

    ax.text(0.5, 0.09, "THE LEAST EMOTIONAL MONEY IN THE MARKET, DOING THE UNEMOTIONAL THING",
            fontsize=12, color=GREEN, ha="center", fontweight="bold", fontfamily=MONO)
    ax.text(0.5, 0.035, "NOT FINANCIAL ADVICE  ·  MOMENTUM PHINANCE", fontsize=10,
            color=GREY, ha="center", fontfamily=MONO)

    fig.subplots_adjust(left=0, right=1, top=1, bottom=0)
    fig.savefig(OUT / "hero_banner.png", dpi=200, facecolor=BG, bbox_inches="tight")
    plt.close(fig)


def infographic_1():
    """The Tell: exits + the 444/63 repositioning."""
    fig, ax = plt.subplots(figsize=(12, 6.6), facecolor=BG)
    ax.set_facecolor(BG)
    _frame(ax)

    ax.text(0.5, 0.93, "THE EXIT LIST", fontsize=27, color=WHITE, ha="center",
            fontweight="bold", fontfamily=MONO)
    ax.text(0.5, 0.865, "WHAT THE VALUE FUNDS KICKED OUT THE DOOR  ·  AS-OF 2026-06-12",
            fontsize=11.5, color=GOLD, ha="center", fontweight="bold", fontfamily=MONO)

    # AVLV exit box
    ax.add_patch(patches.Rectangle((0.06, 0.50), 0.40, 0.29, linewidth=2,
                 edgecolor=RED, facecolor=PANEL, alpha=0.95))
    ax.text(0.26, 0.745, "AVLV  ·  LARGE-CAP VALUE", fontsize=12.5, color=BLUE,
            ha="center", fontweight="bold", fontfamily=MONO)
    ax.text(0.26, 0.66, "EXITED  GOOG", fontsize=24, color=WHITE, ha="center",
            fontweight="bold", fontfamily=MONO)
    ax.text(0.26, 0.585, "Alphabet Class C, fully sold", fontsize=11, color=TEXT,
            ha="center", fontfamily=MONO, style="italic")
    ax.text(0.26, 0.535, "mega-cap growth no longer screens as value", fontsize=9.5,
            color=GREY, ha="center", fontfamily=MONO)

    # AVUV exit box
    ax.add_patch(patches.Rectangle((0.54, 0.50), 0.40, 0.29, linewidth=2,
                 edgecolor=RED, facecolor=PANEL, alpha=0.95))
    ax.text(0.74, 0.745, "AVUV  ·  SMALL-CAP VALUE", fontsize=12.5, color=GOLD,
            ha="center", fontweight="bold", fontfamily=MONO)
    fins = "FINANCIALS:  ZION · UMBF · WSBC"
    inds = "INDUSTRIALS:  PRIM · MLI · HRI"
    ax.text(0.74, 0.665, fins, fontsize=12, color=WHITE, ha="center",
            fontweight="bold", fontfamily=MONO)
    ax.text(0.74, 0.605, inds, fontsize=12, color=WHITE, ha="center",
            fontweight="bold", fontfamily=MONO)
    ax.text(0.74, 0.535, "rotating WITHIN sectors, not abandoning them", fontsize=9.5,
            color=GREY, ha="center", fontfamily=MONO)

    # The repositioning bar
    ax.text(0.5, 0.41, "SMALL-CAP VALUE IS REPOSITIONING HARD", fontsize=14,
            color=WHITE, ha="center", fontweight="bold", fontfamily=MONO)

    # adds bar
    ax.add_patch(patches.Rectangle((0.18, 0.27), 0.64, 0.06, linewidth=0,
                 facecolor=GREEN, alpha=0.9))
    ax.add_patch(patches.Rectangle((0.18, 0.27), 0.64 * (63 / 507), 0.06,
                 linewidth=0, facecolor=RED, alpha=0.95))
    ax.text(0.18, 0.355, "AVUV:  444 ADDS", fontsize=13, color=GREEN, ha="left",
            fontweight="bold", fontfamily=MONO)
    ax.text(0.82, 0.355, "63 TRIMS", fontsize=13, color=RED, ha="right",
            fontweight="bold", fontfamily=MONO)
    ax.text(0.5, 0.21, "A SEVEN-TO-ONE ADD/TRIM RATIO  ·  THE VALUE SCREEN IS GETTING FED",
            fontsize=11.5, color=GOLD, ha="center", fontweight="bold", fontfamily=MONO)

    ax.text(0.5, 0.07, "When the most disciplined money sells the stock everyone loves, that's the signal.",
            fontsize=11, color=GREY, ha="center", fontfamily=MONO, style="italic")

    fig.subplots_adjust(left=0, right=1, top=1, bottom=0)
    fig.savefig(OUT / "infographic_1.png", dpi=200, facecolor=BG, bbox_inches="tight")
    plt.close(fig)


def infographic_2():
    """Conviction tilt: inflow-stripped over-weights, small vs large."""
    fig, ax = plt.subplots(figsize=(12, 6.8), facecolor=BG)
    ax.set_facecolor(BG)
    _frame(ax)

    ax.text(0.5, 0.94, "THE CONVICTION TILT", fontsize=27, color=WHITE, ha="center",
            fontweight="bold", fontfamily=MONO)
    ax.text(0.5, 0.88, "ACTIVE OVER-WEIGHT, INFLOW TIDE STRIPPED OUT  ·  EXCESS SHARE GROWTH",
            fontsize=11, color=GOLD, ha="center", fontweight="bold", fontfamily=MONO)

    # small-cap names (ticker, sector, excess pp)
    small = [
        ("LNC", "Insurance", 8.03),
        ("KFY", "Industrials", 4.11),
        ("INGR", "Staples", 3.95),
        ("LRN", "Cons. Disc.", 2.55),
        ("PENG", "Info Tech", 2.32),
        ("TREX", "Building Prod.", 2.10),
        ("VFC", "Apparel", 1.99),
        ("SEDG", "Solar", 1.67),
    ]
    large = [
        ("QCOM", "Info Tech", 5.47),
        ("CRWV", "Info Tech", 5.07),
        ("SCHW", "Financials", 3.10),
        ("MPC", "Energy", 2.27),
        ("CB", "Financials", 1.53),
        ("DE", "Industrials", 0.87),
    ]

    def col(x0, title, color, rows, maxv):
        ax.text(x0 + 0.20, 0.80, title, fontsize=13.5, color=color, ha="center",
                fontweight="bold", fontfamily=MONO)
        y = 0.73
        bar_x = x0 + 0.13
        bar_w = 0.27
        for tkr, sec, val in rows:
            ax.text(x0 + 0.005, y, tkr, fontsize=12.5, color=WHITE, ha="left",
                    va="center", fontweight="bold", fontfamily=MONO)
            ax.add_patch(patches.Rectangle((bar_x, y - 0.018), bar_w * (val / maxv),
                         0.036, linewidth=0, facecolor=color, alpha=0.88))
            ax.text(bar_x + bar_w * (val / maxv) + 0.008, y,
                    f"+{val:.2f}pp", fontsize=10, color=color, ha="left",
                    va="center", fontweight="bold", fontfamily=MONO)
            ax.text(x0 + 0.005, y - 0.035, sec, fontsize=8, color=GREY, ha="left",
                    va="center", fontfamily=MONO)
            y -= 0.082

    maxv = 8.03
    col(0.04, "AVUV  ·  SMALL  (buying the bruised)", GOLD, small, maxv)
    col(0.55, "AVLV  ·  LARGE  (quality on sale)", BLUE, large, maxv)

    ax.axvline(x=0.5, ymin=0.10, ymax=0.78, color=WHITE, alpha=0.08)
    ax.text(0.5, 0.05, "Excess = name's share growth minus the fund's median (the inflow tide). KLAC artifact excluded.",
            fontsize=9.5, color=GREY, ha="center", fontfamily=MONO, style="italic")

    fig.subplots_adjust(left=0, right=1, top=1, bottom=0)
    fig.savefig(OUT / "infographic_2.png", dpi=200, facecolor=BG, bbox_inches="tight")
    plt.close(fig)


def infographic_3():
    """Cross-tier synthesis: what both funds agree on."""
    fig, ax = plt.subplots(figsize=(12, 6.4), facecolor=BG)
    ax.set_facecolor(BG)
    _frame(ax)

    ax.text(0.5, 0.92, "WHAT SMALL + LARGE VALUE AGREE ON", fontsize=24, color=WHITE,
            ha="center", fontweight="bold", fontfamily=MONO)
    ax.text(0.5, 0.85, "MOMENTUM AND ACTIVE OVER-WEIGHT IN BOTH FUNDS  ·  THE VALUE-WIDE THEME",
            fontsize=11, color=GOLD, ha="center", fontweight="bold", fontfamily=MONO)

    # Two sector convergence boxes
    def sector_box(x0, name, av_streaks, al_streaks, color):
        ax.add_patch(patches.Rectangle((x0, 0.45), 0.40, 0.32, linewidth=2,
                     edgecolor=color, facecolor=PANEL, alpha=0.95))
        ax.text(x0 + 0.20, 0.715, name, fontsize=17, color=color, ha="center",
                fontweight="bold", fontfamily=MONO)
        ax.text(x0 + 0.20, 0.63, f"AVUV streaks: {av_streaks}", fontsize=12,
                color=TEXT, ha="center", fontfamily=MONO)
        ax.text(x0 + 0.20, 0.575, f"AVLV streaks: {al_streaks}", fontsize=12,
                color=TEXT, ha="center", fontfamily=MONO)
        ax.text(x0 + 0.20, 0.50, "over-weight in BOTH", fontsize=11, color=GREEN,
                ha="center", fontweight="bold", fontfamily=MONO)

    sector_box(0.06, "FINANCIALS", 11, 5, GREEN)
    sector_box(0.54, "CONSUMER DISC.", 11, 4, GREEN)

    # The SNEX kicker
    ax.add_patch(patches.Rectangle((0.06, 0.10), 0.88, 0.26, linewidth=2,
                 edgecolor=GOLD, facecolor=PANEL, alpha=0.95))
    ax.text(0.5, 0.31, "THE KICKER:  SNEX  (StoneX, a brokerage)", fontsize=16,
            color=GOLD, ha="center", fontweight="bold", fontfamily=MONO)
    ax.text(0.5, 0.235, "ON A WINNING STREAK IN BOTH BOOKS:   7 DAYS small   ·   9 DAYS large",
            fontsize=13, color=WHITE, ha="center", fontweight="bold", fontfamily=MONO)
    ax.text(0.5, 0.155, "the plumbing of speculation is the one name value agrees on most",
            fontsize=11, color=GREY, ha="center", fontfamily=MONO, style="italic")

    fig.subplots_adjust(left=0, right=1, top=1, bottom=0)
    fig.savefig(OUT / "infographic_3.png", dpi=200, facecolor=BG, bbox_inches="tight")
    plt.close(fig)


if __name__ == "__main__":
    hero_banner()
    infographic_1()
    infographic_2()
    infographic_3()
    print("All images written to", OUT)
