"""Interactively compare Dijkstra and A* on rocky terrain."""

import argparse

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.animation import FFMpegWriter, FuncAnimation
from matplotlib.widgets import Button

from src.grid_types import CellType, HAZARD_DAMAGE, STARTING_HEALTH
from src.search.astar import astar_search
from src.search.dijkstra import dijkstra_search
from src.visualize import plot_comparison, plot_grid


FPS = 24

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


def random_terrain():
    """Generate a fresh map with six starting points and six cities."""
    rng = np.random.default_rng()
    terrain = rng.choice(
        [CellType.OPEN, CellType.CACTUS, CellType.SPIKY_ROCK, CellType.CLIFF],
        size=(15, 15),
        p=[0.68, 0.10, 0.10, 0.12],
    )

    sites = rng.choice(terrain.size, size=12, replace=False)
    terrain.flat[sites[:6]] = CellType.START
    terrain.flat[sites[6:]] = CellType.CITY
    return terrain


def hazard_terrain():
    """Build a cliff wall with one cactus square as its only crossing."""
    terrain = np.full((15, 15), CellType.OPEN, dtype=int)
    terrain[:, 7] = CellType.CLIFF
    terrain[7, 7] = CellType.CACTUS
    terrain[7, 3] = CellType.START
    terrain[7, 11] = CellType.CITY
    return terrain


def route_grid(terrain, start, city):
    """Give both search algorithms exactly one start and one city."""
    grid = terrain.copy()
    candidate_sites = (grid == CellType.START) | (grid == CellType.CITY)
    grid[candidate_sites] = CellType.OPEN
    grid[start] = CellType.START
    grid[city] = CellType.CITY
    return grid


def animate_route(grid, *, export=False):
    algorithms = {"Dijkstra": dijkstra_search, "A*": astar_search}
    figure = plot_comparison(grid, {name: [] for name in algorithms})
    figure.suptitle("Rocky Terrain Navigation", fontsize=19, fontweight="bold")
    figure.subplots_adjust(top=0.87, bottom=0.21)

    figure.text(
        0.5,
        0.04,
        "Purple dots: explored cells   •   Red line: route   •   Gold dot: robot",
        ha="center",
        fontsize=11,
    )
    summary = figure.text(
        0.5, 0.083, "", ha="center", fontsize=13,
        fontweight="bold", color="#402219",
    )

    panels = []
    for axis, (name, search) in zip(figure.axes, algorithms.items()):
        explored = []
        path, metrics = search(grid, on_expand=explored.append)
        print(f"{name}: {metrics}")

        points = axis.scatter([], [], s=32, color="#633ab3", alpha=0.8, zorder=3)
        route, = axis.plot([], [], color="red", linewidth=2.5, marker="o", zorder=4)
        robot = axis.scatter(
            [], [], s=80, color="#ffcf43", edgecolors="#402219", zorder=5
        )

        health = STARTING_HEALTH
        health_by_move = [health]
        for cell in path[1:]:
            damage = HAZARD_DAMAGE.get(CellType(grid[cell]), 0)
            health = max(0, health - damage)
            health_by_move.append(health)

        panels.append(
            (axis, name, np.array(explored), path, metrics,
             points, route, robot, health_by_move)
        )

    dijkstra_count, astar_count = (len(panel[2]) for panel in panels)
    last_step = max(dijkstra_count, astar_count)

    if dijkstra_count == astar_count:
        comparison_text = f"Both explored {dijkstra_count} cells"
    else:
        winner = "A*" if astar_count < dijkstra_count else "Dijkstra"
        fewer = 100 * (1 - min(dijkstra_count, astar_count) / last_step)
        comparison_text = f"{winner} explored {fewer:.1f}% fewer cells"

    search_frames = 5 * FPS
    steps = np.linspace(0, last_step, search_frames + 1, dtype=int)
    longest_route = max(0, max(len(panel[3]) for panel in panels) - 1)
    frames_per_move = max(1, (3 * FPS) // max(1, longest_route))
    frame_count = search_frames + longest_route * frames_per_move + 2 * FPS

    def draw(frame):
        step = steps[min(frame, search_frames)]
        moves = max(0, frame - search_frames) // frames_per_move
        finished = step == last_step and moves >= longest_route
        summary.set_text(comparison_text if finished else "")

        for panel in panels:
            axis, name, explored, path, metrics, points, route, robot, health_by_move = panel
            count = min(step, len(explored))
            points.set_offsets(explored[:count, ::-1])
            title = f"{name}  |  {count} nodes explored"

            if count < len(explored):
                route.set_data([], [])
                robot.set_offsets(np.empty((0, 2)))
                title += "\nSearching..."
            elif path:
                rows, cols = zip(*path)
                route.set_data(cols, rows)

                move = min(moves, len(path) - 1)
                row, col = path[move]
                robot.set_offsets([[col, row]])

                health = health_by_move[move]
                title += f"\nPath cost {metrics['cost']:g}  •  Health {health}"
                if health < STARTING_HEALTH:
                    title += f" (−{STARTING_HEALTH - health})"
            else:
                title += "\nNo route found"

            axis.set_title(title)

    if export:
        animation = FuncAnimation(
            figure,
            draw,
            frames=frame_count,
            interval=1000 / FPS,
            repeat=False,
        )
        return figure, animation

    frame = 0
    timer = figure.canvas.new_timer(interval=round(1000 / FPS))

    def advance():
        nonlocal frame
        frame += 1
        if frame >= frame_count:
            timer.stop()
            return
        draw(frame)
        figure.canvas.draw_idle()

    def replay(_event=None):
        nonlocal frame
        timer.stop()
        frame = 0
        draw(frame)
        figure.canvas.draw_idle()
        timer.start()

    replay_button = Button(
        figure.add_axes([0.87, 0.925, 0.105, 0.055]),
        "Replay",
        color="#f3d17a",
        hovercolor="#fbe5ae",
    )
    replay_button.on_clicked(replay)
    figure.replay_button = replay_button

    timer.add_callback(advance)
    figure.canvas.mpl_connect("close_event", lambda _event: timer.stop())
    replay()
    return figure, timer


def select_route(terrain):
    figure, axis = plt.subplots(figsize=(8, 8))
    plot_grid(terrain, ax=axis)
    figure.subplots_adjust(top=0.88, bottom=0.22)

    start_prompt = "Click a blue square to choose your start"
    status = axis.set_title(start_prompt, pad=15)

    start_marker = axis.scatter(
        [], [], s=210, facecolors="none", edgecolors="#222222",
        linewidths=2, zorder=4,
    )
    city_marker = axis.scatter(
        [], [], s=210, facecolors="none", edgecolors="#222222",
        linewidths=2, zorder=4,
    )

    labels = ("New Map", "Try Hazard Scenario", "Block a Cell", "Undo Block")
    buttons = tuple(
        Button(
            figure.add_axes([0.04 + index * 0.235, 0.035, 0.215, 0.055]),
            label,
            color="#f3d17a",
            hovercolor="#fbe5ae",
        )
        for index, label in enumerate(labels)
    )
    figure.map_buttons = buttons

    start = None
    city = None
    comparison = None
    playback = None
    blocking = False
    blocked_cells = []

    def close_comparison():
        nonlocal comparison, playback
        if comparison is not None:
            playback.stop()
            plt.close(comparison)
        comparison = None
        playback = None

    def search_again():
        nonlocal comparison, playback
        close_comparison()
        grid = route_grid(terrain, start, city)
        comparison, playback = animate_route(grid)
        comparison.show()

    def set_status(message):
        status.set_text(message)
        figure.canvas.draw_idle()

    def choose(event):
        nonlocal start, city, blocking

        if event.inaxes is not axis or event.button != 1:
            return

        row = int(np.floor(event.ydata + 0.5))
        col = int(np.floor(event.xdata + 0.5))
        if not (0 <= row < terrain.shape[0] and 0 <= col < terrain.shape[1]):
            return

        cell = terrain[row, col]

        if blocking and city is not None:
            if cell in (CellType.START, CellType.CITY, CellType.CLIFF):
                set_status("Choose an open or hazardous square to block")
                return

            blocked_cells.append(((row, col), cell))
            terrain[row, col] = CellType.CLIFF
            axis.images[0].set_data(terrain)
            blocking = False
            search_again()
            set_status("Cell blocked. Both searches ran again.")

        elif cell == CellType.START:
            close_comparison()
            start = (row, col)
            city = None
            start_marker.set_offsets([[col, row]])
            city_marker.set_offsets(np.empty((0, 2)))

            if blocking:
                set_status("Step 2 of 3: click a yellow city")
            else:
                set_status("Now click a yellow city")

        elif cell == CellType.CITY and start is not None:
            city = (row, col)
            city_marker.set_offsets([[col, row]])

            if blocking:
                set_status("Step 3 of 3: click a square to turn it into a cliff")
            else:
                search_again()
                set_status("Choose another endpoint or click Block a Cell")

        elif blocking:
            if start is None:
                set_status("Step 1 of 3: click a blue start")
            else:
                set_status("Step 2 of 3: click a yellow city")

        else:
            set_status(start_prompt if start is None else "Click a yellow city")

    def reset_map(new_terrain, prompt):
        nonlocal terrain, start, city, blocking
        close_comparison()
        terrain = new_terrain
        start = None
        city = None
        blocking = False
        blocked_cells.clear()

        axis.images[0].set_data(terrain)
        start_marker.set_offsets(np.empty((0, 2)))
        city_marker.set_offsets(np.empty((0, 2)))
        set_status(prompt)

    def begin_block(_event):
        nonlocal blocking
        blocking = not blocking

        if not blocking:
            set_status("Block canceled")
        elif start is None:
            set_status("Step 1 of 3: click a blue start")
        elif city is None:
            set_status("Step 2 of 3: click a yellow city")
        else:
            set_status("Click a square to turn it into a cliff")

    def undo_block(_event):
        nonlocal blocking
        if not blocked_cells:
            set_status("There are no blocks to undo")
            return

        blocking = False
        cell, previous_type = blocked_cells.pop()
        terrain[cell] = previous_type
        axis.images[0].set_data(terrain)

        if city is not None:
            search_again()
        set_status("Last block removed")

    buttons[0].on_clicked(
        lambda _event: reset_map(random_terrain(), start_prompt)
    )
    buttons[1].on_clicked(
        lambda _event: reset_map(
            hazard_terrain(),
            "Hazard scenario: click the blue start, then the yellow city",
        )
    )
    buttons[2].on_clicked(begin_block)
    buttons[3].on_clicked(undo_block)
    figure.canvas.mpl_connect("button_press_event", choose)
    return figure


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--save",
        metavar="VIDEO.mp4",
        help="Export the original fixed presentation map with FFmpeg",
    )
    args = parser.parse_args()

    if args.save:
        grid = np.array([[TERRAIN_TYPES[cell] for cell in row] for row in DEMO_TERRAIN])
        _, animation = animate_route(grid, export=True)
        animation.save(args.save, writer=FFMpegWriter(fps=FPS, codec="h264"), dpi=100)
    else:
        select_route(random_terrain())
        plt.show()


if __name__ == "__main__":
    main()