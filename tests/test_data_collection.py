from pathlib import Path
import time
import matplotlib
matplotlib.use("Agg")  # Headless backend: saves PNGs without blocking popup windows
import matplotlib.pyplot as plt
import pytest
from src.randomizer import generate_grid
from src.search.dijkstra import dijkstra_search
from src.search.astar import astar_search
from src.storage import connect, save_grid, save_run
from src.visualize import plot_comparison


def test_data_collection(num_trials: int = 10):
    conn = connect()
    output_dir = Path("results")
    output_dir.mkdir(exist_ok=True)

    for i in range(num_trials):
        test_grid = generate_grid(30, 30, seed=i)
        d_path, d_metrics = dijkstra_search(test_grid)
        a_path, a_metrics = astar_search(test_grid)

        assert len(d_path) > 0
        assert d_metrics["algorithm"] == "dijkstra"
        assert d_metrics["health"] > 0

        assert len(a_path) > 0
        assert a_metrics["algorithm"] == "astar"
        assert a_metrics["health"] > 0

        grid_id = save_grid(conn, f"random_30x30_seed_{i}", test_grid)
        save_run(conn, grid_id, d_path, d_metrics)
        save_run(conn, grid_id, a_path, a_metrics)

        # Save side-by-side map graphic to results/ without blocking pytest
        fig = plot_comparison(test_grid, {"Dijkstra": d_path, "A*": a_path})
        fig.savefig(output_dir / f"trial_{i:02d}.png", dpi=150, bbox_inches="tight")
        plt.close(fig)

    conn.close()

def test_runtime():
    test_grid = generate_grid(100, 100, seed=42)

    d_start = time.perf_counter()
    d_path, d_metrics = dijkstra_search(test_grid)
    d_end = time.perf_counter()
    assert len(d_path) > 0

    a_start = time.perf_counter()
    a_path, a_metrics = astar_search(test_grid)
    a_end = time.perf_counter()
    assert len(a_path) > 0

    print("\n--- 100x100 Runtime Benchmark ---")
    print(f"Elapsed time for Dijkstra: {d_end - d_start:.4f} seconds (nodes explored: {d_metrics['nodes_explored']})")
    print(f"Elapsed time for A*:       {a_end - a_start:.4f} seconds (nodes explored: {a_metrics['nodes_explored']})")