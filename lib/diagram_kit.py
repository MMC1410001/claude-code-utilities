"""Box-and-arrow diagrams with matplotlib, for layouts Graphviz can't express.

    import sys; sys.path.insert(0, "~/claude_utilities/lib")
    from diagram_kit import canvas, box, arrow, title, save

    fig, ax = canvas(10, 5)                       # 100 x 50 coordinate space
    title(ax, "Figure 1 — Context")
    box(ax, 5, 20, 20, 12, "Source\\ndetail line", "ext")
    box(ax, 40, 20, 20, 12, "Service\\nbuilt here", "ours")
    arrow(ax, (25.8, 26), (39.2, 26), "data")
    save(fig, "out/fig1.png")                     # small, palette-quantised PNG

Kinds: ext (grey, existing systems), store (green, storage), ours (blue, built in this
project), client (orange, consumers), warn (red, errors), note (white).
Always open the PNG afterwards and check for overlapping or overflowing text.
"""
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch  # noqa: E402
from PIL import Image  # noqa: E402

COLORS = {
    "ext": ("#EEF0F3", "#6B7280"),
    "store": ("#E7F5EC", "#2F855A"),
    "ours": ("#E8F0FE", "#2B5FD9"),
    "client": ("#FFF4E5", "#C05621"),
    "warn": ("#FDECEC", "#C53030"),
    "note": ("#FFFFFF", "#9CA3AF"),
}
INK = "#1F2937"


def canvas(width_in=10, height_in=5.6, dpi=120):
    """Figure whose x axis runs 0-100 and y axis 0-(10 x height_in)."""
    fig, ax = plt.subplots(figsize=(width_in, height_in), dpi=dpi)
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 10 * height_in)
    ax.axis("off")
    return fig, ax


def box(ax, x, y, w, h, text, kind="ours", size=9, bold_first=True, align="center"):
    """Rounded box. With bold_first, the first line is a bold heading at the top."""
    fill, edge = COLORS[kind]
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.4,rounding_size=1.2", fc=fill, ec=edge, lw=1.4))
    lines = text.split("\n")
    tx, ha = (x + w / 2, "center") if align == "center" else (x + 1.2, "left")
    if bold_first:
        ax.text(tx, y + h - 1.6, lines[0], ha=ha, va="top", fontsize=size + 0.5, fontweight="bold", color=INK)
        if len(lines) > 1:
            ax.text(tx, y + h - 4.6, "\n".join(lines[1:]), ha=ha, va="top", fontsize=size - 0.5, color=INK, linespacing=1.35)
    else:
        ax.text(tx, y + h / 2, text, ha=ha, va="center", fontsize=size, color=INK, linespacing=1.35)
    return x, y, w, h


def arrow(ax, start, end, label="", dashed=False, style="-|>", lpos=0.5, loff=(0, 1.2), size=8, color="#4B5563"):
    """Arrow from start to end (x, y). style "<|-|>" for two-way. Leave >= 3 units between boxes."""
    ax.add_patch(FancyArrowPatch(start, end, arrowstyle=style, mutation_scale=13, lw=1.3, color=color,
                                 linestyle=(0, (4, 3)) if dashed else "-", shrinkA=2, shrinkB=2))
    if label:
        mx = start[0] + (end[0] - start[0]) * lpos + loff[0]
        my = start[1] + (end[1] - start[1]) * lpos + loff[1]
        ax.text(mx, my, label, ha="center", va="bottom", fontsize=size, color="#374151", bbox=dict(fc="white", ec="none", pad=0.6))


def title(ax, text):
    ax.text(1, ax.get_ylim()[1] - 1.5, text, fontsize=11.5, fontweight="bold", color=INK, va="top")


def save(fig, path, colors=48):
    """Save as PNG and shrink it with a palette (typically 15-25 KB)."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path, bbox_inches="tight", facecolor="white", pad_inches=0.15)
    plt.close(fig)
    shrink_png(path, colors)
    return path


def shrink_png(path, colors=48):
    path = Path(path)
    Image.open(path).convert("RGB").quantize(colors=colors, method=Image.Quantize.MEDIANCUT).save(path, optimize=True)
    return path.stat().st_size
