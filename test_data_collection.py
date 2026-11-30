"""
data_collection: runs "num_trials" trials of randomized maps for dijkstra and a*
runtime: evaluates runtime for a long
used tutorial from: https://realpython.com/python-timer/
"""

import pytest
from src.randomizer import generate_grid
from src.search.dijkstra import dijkstra_search
from src.search.astar import astar_search
from src.grid_types import CellType
import time

def data_collection(num_trials):
    for i in num_trials:
        test_grid = generate_grid(30, 30) #30 x 30 grid
        d_path, d_metrics = dijkstra_search(test_grid) #Dijkstra
        assert len(d_path) > 0 #assert that a path was returned
        assert d_metrics["algorithm"] == "dijkstra" #assert that the algorithm tag is correct
        assert d_metrics["health"] > 0 #assert that the robot finishes with positive health
        
        a_path, a_metrics = astar_search(test_grid) #A*
        assert len(a_path) > 0 #assert that a path was returned
        assert a_metrics["algorithm"] == "astar" #assert that the algorithm tag is correct
        assert a_metrics["health"] > 0 #assert that the robot finishes with positive health

        #TODO: store results for "valid" maps (discard runs that don't complete)

#optional: different heuristics?

def runtime():
    test_grid = generate_grid(100, 100) #large grid
    d_start = time.perf_counter()
    d_path, d_metrics = dijkstra_search(test_grid)
    d_end = time.perf_counter()
    print(f"Elapsed time for Dijkstra: {d_end - d_start:.4f} seconds")

    a_start = time.perf_counter()
    a_path, a_metrics = astar_search(test_grid) #A*
    a_end = time.perf_counter()

    print(f"Elapsed time for A*: {a_end - a_start:.4f} seconds")