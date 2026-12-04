"""Animate the two searches on the fixed 15×15 presentation map."""

import argparse

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.animation import FFMpegWriter, FuncAnimation

from src.grid_types import CellType
from src.search.astar import astar_search
from src.search.dijkstra import dijkstra_search
from src.visualize import plot_comparison


DEMO_TERRAIN = (
    ".GR..C..CC..R.#",
    ".......C..CR.C.",
    ".........C...R.",
    ".#R..#....#..##",
    "#......C..##RRC",
    ".R.#...RC......",
    "..###CS.......#",
    "...R...........",
    "..R.....#...C#.",
    ".......C....#..",
    "#.....#..RR..C.",
    ".#...##..RC.#.#",
    "RR...C.........",
    ".#.......#..#..",
    "CRC......#C....",
)
TERRAIN_TYPES = {
    ".": CellType.OPEN,
    "C": CellType.CACTUS,
    "R": CellType.SPIKY_ROCK,
    "#": CellType.CLIFF,
    "S": CellType.START,
    "G": CellType.CITY,
}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--save", metavar="VIDEO.mp4", help="Export with FFmpeg")
    args = parser.parse_args()

    grid = np.array([[TERRAIN_TYPES[cell] for cell in row] for row in DEMO_TERRAIN])
    algorithms = {"Dijkstra": dijkstra_search, "A*": astar_search}
    figure = plot_comparison(grid, {name: [] for name in algorithms})
    figure.suptitle("Rocky Terrain Navigation", fontsize=19, fontweight="bold")
    figure.subplots_adjust(top=0.87, bottom=0.17)
    figure.text(
        0.5, 0.04,
        "Purple dots show explored cells   •   Red line shows the final route",
        ha="center", fontsize=12,
    )

    panels = []
    for axis, (name, search) in zip(figure.axes, algorithms.items()):
        explored = []
        path, metrics = search(grid, on_expand=explored.append)
        print(f"{name}: {metrics}")
        points = axis.scatter([], [], s=32, color="#633ab3", alpha=0.8, zorder=3)
        route, = axis.plot([], [], color="red", linewidth=2.5, marker="o", zorder=4)
        panels.append((axis, name, np.array(explored), path, metrics, points, route))

    fps = 24
    final_step = max(len(panel[2]) for panel in panels)
    search_frames = 5 * fps
    steps = np.linspace(0, final_step, search_frames + 1, dtype=int)

    def draw(frame):
        step = steps[min(frame, search_frames)]
        for axis, name, explored, path, metrics, points, route in panels:
            count = min(step, len(explored))
            points.set_offsets(explored[:count, ::-1])
            title = f"{name}  |  {count} nodes explored"
            if count == len(explored) and path:
                rows, cols = zip(*path)
                route.set_data(cols, rows)
                title += f"\nPath cost {metrics['cost']:g}  •  Health {metrics['health']}"
            else:
                route.set_data([], [])
                title += "\nSearching…"
            axis.set_title(title)

    animation = FuncAnimation(
        figure, draw, frames=search_frames + 3 * fps, interval=1000 / fps, repeat=False,
    )
    if args.save:
        animation.save(args.save, writer=FFMpegWriter(fps=fps, codec="h264"), dpi=100)
    else:
        plt.show()


if __name__ == "__main__":
    main()
