# Rocky-Terrain-Navigation

CPSC 481 project — an autonomous rover navigates rocky desert terrain to a city, comparing **Dijkstra's algorithm** and **A\* search** (with an admissible Manhattan distance heuristic) on path cost, remaining health, nodes explored, and runtime. Starting with **100 HP**, the rover must reach the target **City** from **Start** while avoiding impassable **Cliffs** and minimizing damage from traversable hazards (**Cacti** and **Spiky Rocks**, costing **-10 HP** each).

---

## 1. System Requirements

- **Operating System:** Windows 10/11, macOS 12+, or Linux (Ubuntu 20.04+) with desktop GUI support (required for viewing interactive Matplotlib windows)
- **Language / Runtime:** Python **3.10+** (developed and tested on Python 3.12) and `pip`
- **Built-in Standard Library Modules:** `sqlite3`, `heapq`, `collections`, `time`, `pathlib`, `argparse`
- **Third-Party Libraries (`requirements.txt`):**
  - `numpy` — 2D terrain grid array representation and procedural generation
  - `matplotlib` — interactive map editor, real-time animated search visualization, and PNG chart exports
  - `pytest` — automated unit testing and multi-trial runtime benchmarking
- **Optional External Tool:** `ffmpeg` (only required if exporting `.mp4` animations via `python animate_comparison.py --save VIDEO.mp4`)

---

## 2. Project Layout

- `src/grid_types.py` — shared data contract (cell types, hazard damage, grid/path/metrics shapes) that the search, visualization, and storage layers build against.
- `src/mock_data.py` — deterministic hand-built grids used as consistent baselines.
- `src/randomizer.py` — seeded procedural 2D terrain generator with a BFS survivability validator ensuring at least one viable path within the rover's 100 HP limit.
- `src/search/common.py` — shared 4-directional neighbor traversal, cliff collision checks, step/hazard cost logic, and path reconstruction.
- `src/search/dijkstra.py` — Dijkstra's uniform/hazard-cost baseline search implementation (supports optional `on_expand` callback for live animation).
- `src/search/astar.py` — A\* search implementation using an admissible Manhattan distance heuristic (supports optional `on_expand` callback for live animation).
- `src/visualize.py` — Matplotlib rendering of terrain grids and side-by-side path comparison figures.
- `src/storage.py` — SQLite persistence (`data/runs.db`) for terrain grids, paths, and run metrics.
- `tests/` — Pytest unit tests (`test_search.py`, `test_storage.py`) and multi-trial benchmarking (`test_data_collection.py`).
- `animate_comparison.py` — interactive GUI map selector and real-time animated Dijkstra vs. A\* comparison tool (with optional MP4 video export).
- `run_comparison.py` — command-line comparison runner logging baseline results to `data/runs.db` and displaying the static comparison plot.
- `demo.py` — standalone baseline visualization demo script.

---

## 3. Installation & Setup

1. **Extract or clone the repository and open a terminal inside the root folder:**
   ```bash
   cd Rocky-Terrain-Navigation
   ```

2. **Create and activate a Python virtual environment (recommended):**
   - **Windows (PowerShell):**
     ```powershell
     python -m venv venv
     .\venv\Scripts\Activate.ps1
     ```
   - **Windows (Command Prompt):**
     ```cmd
     python -m venv venv
     venv\Scripts\activate.bat
     ```
   - **macOS / Linux:**
     ```bash
     python3 -m venv venv
     source venv/bin/activate
     ```

3. **Install all required dependencies from `requirements.txt`:**
   ```bash
   pip install -r requirements.txt
   ```

---

## 4. Running the Application

No environment variables, external database servers, or login credentials are required; the local SQLite database (`data/runs.db`) is created and populated automatically.

### Primary Commands

- **Animated Comparison (Interactive GUI):**
  ```bash
  python animate_comparison.py
  ```
  *Optional MP4 video export (requires FFmpeg on PATH):*
  ```bash
  python animate_comparison.py --save comparison.mp4
  ```

- **Static Comparison (Baseline Map + SQLite Logging):**
  ```bash
  python run_comparison.py
  ```

### Additional Commands & Benchmarking

- **Full Automated Test & Benchmark Suite (8 Tests + 10x 30×30 Trials + 100×100 Timer):**
  ```bash
  python -m pytest -v -s
  ```

- **Custom-Sized Static Randomized Grid (e.g., 15×15):**
  ```bash
  python -c "import matplotlib.pyplot as plt; from src.randomizer import generate_grid; from src.search.dijkstra import dijkstra_search; from src.search.astar import astar_search; from src.visualize import plot_comparison; g = generate_grid(15, 15); d_p, d_m = dijkstra_search(g); a_p, a_m = astar_search(g); print('Dijkstra:', d_m); print('A*:', a_m); plot_comparison(g, {'Dijkstra': d_p, 'A*': a_p}); plt.show()"
  ```

- **Original Baseline Demo:**
  ```bash
  python demo.py
  ```

---

## 5. Customizing Parameters

## 5. Customizing Parameters

### Interactive Map Controls (`python animate_comparison.py`)

1. Left-click any **blue square** (`Start`) to set the rover's starting cell.
2. Left-click any **gold square** (`City`) to set the destination and launch the animated Dijkstra vs. A\* comparison window.
3. Use the four bottom buttons on the map selector window:
   - **`New Map`:** Generates a fresh randomized $15 \times 15$ grid with 6 candidate starts and 6 candidate cities.
   - **`Try Hazard Scenario`:** Loads a cliff-wall puzzle map with a single Cactus crossing (`-10 HP`), forcing both algorithms to take hazard damage to reach the city.
   - **`Block a Cell`:** Toggles obstacle-placement mode; click any open or hazardous square on an active route to convert it into an impassable **Cliff** and automatically re-run both searches.
   - **`Undo Block`:** Reverts the most recently blocked cell back to its original terrain and re-runs both searches.
4. Click **`Replay`** (top-right of the animation window) to restart the node-expansion and rover-movement animation from frame 0.

### Script & Benchmark Parameters

- **Grid size (`rows, cols`):** Change `(15, 15)` in `generate_grid(15, 15)` to any dimensions (e.g., `generate_grid(25, 25)` or `generate_grid(50, 50)`).
- **Random vs. repeatable maps (`seed`):** Omit `seed` (`seed=None`) for a new map every run, or pass a fixed integer seed (e.g., `generate_grid(15, 15, seed=7)`) to reproduce a specific layout.
- **Obstacle & hazard density (`hazard_prob`, `cliff_prob`):** Adjust terrain difficulty via:
  ```python
  generate_grid(20, 20, hazard_prob=0.35, cliff_prob=0.15)
  ```
- **Benchmark trial count (`num_trials`):** Edit `def test_data_collection(num_trials: int = 10):` in `tests/test_data_collection.py` to any integer (e.g., `25` or `50`) to log additional trials into `data/runs.db` and export more PNG snapshots to `results/`.

---

## 6. Understanding the Output & Graphics

## 6. Understanding the Output & Graphics

### Terminal Metrics Output

Each algorithm outputs a dictionary containing:
- `algorithm`: Identifier (`'dijkstra'` or `'astar'`)
- `cost`: Total path cost combining step movement and hazard penalties
- `health`: Remaining rover health out of `100` HP (`-10` HP per Cactus or Spiky Rock entered)
- `nodes_explored`: Total grid cells expanded during search (demonstrating A\*'s heuristic pruning efficiency)
- `time_seconds`: Wall-clock execution time

### Visualization Legend & Animation Markers

The comparison figure displays **Dijkstra** on the left and **A\*** on the right over the same terrain grid:
- **Tan (`Open`):** Safe, traversable desert ground (standard step cost, `0` damage)
- **Green (`Cactus`):** Traversable hazard (`-10` HP damage)
- **Gray (`Spiky Rock`):** Traversable hazard (`-10` HP damage)
- **Black (`Cliff`):** Impassable obstacle (never traversed)
- **Blue (`Start`):** Rover starting cell
- **Gold (`City`):** Target destination cell
- **Purple Dots (Animated mode):** Grid cells expanded by the search frontier in real time
- **Red Line & Dots:** The computed optimal path trajectory from Start to City
- **Gold Circle (Animated mode):** The rover traversing the final route while updating live HP and path cost in the subplot title
- **Bottom-Right Coordinate Readout (`(x, y)`):** Displays the exact grid coordinates beneath your mouse cursor in real time

### Standard Matplotlib Toolbar Buttons (Bottom-Left)

- **Home (`Reset original view`):** Restores the figure zoom and pan position back to its initial default framing.
- **Left Arrow (`Back to previous view`):** Undoes the most recent zoom or pan action.
- **Right Arrow (`Forward to next view`):** Re-applies a zoom or pan action after clicking Back.
- **Four-Way Arrows (`Pan / Zoom`):** Left-click + drag to pan across the map; right-click + drag to zoom in/out continuously (hold `x` or `y` to lock movement to a single axis, or `Ctrl` to preserve aspect ratio).
- **Magnifying Glass (`Zoom to rectangle`):** Click and drag a bounding box over any section of the grid to zoom directly into that region (hold `x` or `y` to constrain zooming to one axis).
- **Sliders (`Configure subplots`):** Opens the **Subplot configuration tool** window with sliders for `left`, `bottom`, `right`, `top`, `wspace`, and `hspace` margins (plus a **Reset** button) to adjust spacing between the two maps.
- **Floppy Disk (`Save the figure`):** Opens a file dialog to export the current visualization as a high-resolution image (`PNG`, `PDF`, `SVG`, etc.).

---

## 7. Credentials or Test Accounts

Not applicable. This application runs locally with no login credentials or external API keys.

## 8. Status

Complete. Both Dijkstra's algorithm and A* search are implemented, visualized with both interactive animated comparisons (animate_comparison.py) and static multi-trial benchmarks (run_comparison.py, tests/), persisted in SQLite (data/runs.db), and verified with an 8/8 pytest suite.