"""Turn a Building into a scaled floor plan image."""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # draw to a file, no window needed

import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.patches import Rectangle

# Room names and labels are Korean. Use the Korean fonts this computer has (macOS, Windows,
# then fonts often installed on Linux). Only installed ones are listed, so Matplotlib
# doesn't log a "font not found" line for every character.
_KOREAN_FONTS = ["Apple SD Gothic Neo", "Malgun Gothic", "NanumGothic", "Noto Sans CJK KR"]
_installed = {font.name for font in font_manager.fontManager.ttflist}
plt.rcParams["font.family"] = [f for f in _KOREAN_FONTS if f in _installed] + ["DejaVu Sans"]

from .models import Layout
from .units import format_area, format_mm


def _dimension(ax, start, end, text, rotation=0):
    ax.annotate("", xy=end, xytext=start, arrowprops={"arrowstyle": "<->"})
    middle = ((start[0] + end[0]) / 2, (start[1] + end[1]) / 2)
    ax.text(*middle, text, ha="center", va="center", rotation=rotation,
            backgroundcolor="white")


def draw_plan(layout: Layout, output: str | Path) -> None:
    building = layout.building
    fig, ax = plt.subplots(figsize=(10, 8))

    for room in layout.rooms:
        ax.add_patch(Rectangle((room.x, room.y), room.width, room.depth,
                               fill=False, linewidth=1.5))
        label = f"{room.name}\n{format_area(room.area_mm2)}"
        ax.text(room.x + room.width / 2, room.y + room.depth / 2, label,
                ha="center", va="center")

    # Outer wall, drawn thicker than room walls
    ax.add_patch(Rectangle((0, 0), building.width, building.depth,
                           fill=False, linewidth=4))

    gap = max(building.width, building.depth) * 0.06
    _dimension(ax, (0, -gap), (building.width, -gap), format_mm(building.width))
    _dimension(ax, (-gap, 0), (-gap, building.depth), format_mm(building.depth), 90)

    ax.set_xlim(-gap * 2, building.width + gap)
    ax.set_ylim(-gap * 2, building.depth + gap)
    ax.set_aspect("equal")
    ax.axis("off")
    fig.savefig(output, dpi=150, bbox_inches="tight")
    plt.close(fig)
