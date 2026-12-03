"""
Function to generate random maps for comparison
"""
import random
import numpy as np
from src.grid_types import CellType, HAZARD_DAMAGE, STARTING_HEALTH
from src.search.common import get_neighbors


def _is_survivable(grid: np.ndarray, start: tuple[int, int], goal: tuple[int, int]) -> bool:
    """BFS check verifying a path exists from start to city without depleting STARTING_HEALTH."""
    visited = {start: STARTING_HEALTH}
    queue = [(start, STARTING_HEALTH)]

    while queue:
        (r, c), health = queue.pop(0)
        if (r, c) == goal:
            return True

        for nr, nc in get_neighbors(grid, r, c):
            cell = CellType(grid[nr, nc])
            next_health = health - HAZARD_DAMAGE.get(cell, 0)
            if next_health > 0 and next_health > visited.get((nr, nc), 0):
                visited[(nr, nc)] = next_health
                queue.append(((nr, nc), next_health))

    return False


def generate_grid(
    rows: int,
    cols: int,
    hazard_prob: float = 0.20,
    cliff_prob: float = 0.15,
    seed: int | None = None,
) -> np.ndarray:
    """Generate a guaranteed-solvable and survivable random desert terrain grid."""
    if rows < 2 or cols < 2:
        raise ValueError("Grid dimensions must be at least 2x2.")

    rng = random.Random(seed)
    open_prob = max(0.0, 1.0 - hazard_prob - cliff_prob)
    weights = [
        open_prob,           # OPEN
        hazard_prob / 2.0,   # CACTUS
        hazard_prob / 2.0,   # SPIKY_ROCK
        cliff_prob,          # CLIFF
    ]
    terrain_choices = [
        CellType.OPEN,
        CellType.CACTUS,
        CellType.SPIKY_ROCK,
        CellType.CLIFF,
    ]

    for _ in range(100):
        flat_cells = rng.choices(terrain_choices, weights=weights, k=rows * cols)
        grid = np.array(flat_cells, dtype=int).reshape((rows, cols))

        all_coords = [(r, c) for r in range(rows) for c in range(cols)]
        start, goal = rng.sample(all_coords, 2)

        grid[start] = CellType.START
        grid[goal] = CellType.CITY

        if _is_survivable(grid, start, goal):
            return grid

    raise RuntimeError("Failed to generate a survivable grid after 100 attempts.")