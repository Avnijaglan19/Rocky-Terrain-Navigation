"""
Function to generate random maps for comparison
"""
import numpy as np
import random
from src.grid_types import CellType, HAZARD_DAMAGE, STARTING_HEALTH

def generate_grid(rows, cols):
    O, X, R, C, S, G = (
        CellType.OPEN,
        CellType.CACTUS,
        CellType.SPIKY_ROCK,
        CellType.CLIFF,
        CellType.START,
        CellType.CITY,
    )
    no_ex = (O, X, R, C, S, G) #full list (no exclusions)
    no_start = (O, X, R, C, G) #excludes start
    no_goal = (O, X, R, C, S) #excludes goal
    no_sorg = (O, X, R, C) #excludes start and goal 

    start_used = False
    goal_used = False
    output_grid = np.empty(rows, cols)

    for i in rows:
        for j in cols:
            if start_used == True: #start has been used
                if goal_used == True: #goal has been used
                    candidate = random.choice(no_sorg)
                else:
                    candidate = random.choice(no_start)
            elif goal_used == True: #shouldn't have to recheck if start was used
                candidate = random.choice(no_goal)
            else:
                candidate = random.choice(no_ex)
            if candidate == S: #update if start was used
                start_used = True
            if candidate == G: #update if goal was used
                goal_used = True
            output_grid[i][j] = candidate

    return output_grid