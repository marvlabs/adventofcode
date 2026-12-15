#!python3
'''AoC 2026 Day 10'''
import heapq

from grid import _DIR4, Grid, step
import cProfile
#############
CONFIG = {
    'year'          :   '2026',
    'day'           :   '10',
    'url'           :   'https://adventofcode.com/2026/day/10',
    'name'          :   "Day 10: Icy Expanse - Parallel Robot Walk",
    'difficulty'    :   'D3',
    'learned'       :   'BFS & A* ... with not easy node management',
    't_used'        :   '180',
    'result_p1'     :   74370816000,
    'result_p2'     :   1357600200,
}
#############
TESTS = [
 {
        'name'  : 'test-1',
        'input' : '''
###################
#@#...#@....#@....#
#.#.#.#.###.#.#####
#...#.#.#.#.#.#...#
#.#####.#.#.#.#.#.#
#....S#...#S#...#S#
###################

#########################
#@..#.#@....#@..#.#@....#
#.###.#.#####.#.#.#####.#
#.....#.#...#.#.#.#.#...#
#####.#.#.###.###.#.#.###
#....S#....S#....S#....S#
#########################

#########################
#@..#...#@....#.#@......#
#.#.#.#.#.#####.#.#.#####
#.#...#.#.#.....#.#.....#
#.#######.#.###.#.#####.#
#...#...#.#...#.#.#...#.#
#.#.#.###.###.#.#.###.#.#
#.#....S#.....#S#...#..S#
#########################
''',
        'p1' : 28*36*48, #48384,
        'p2' : 21*16*34,
},
]
#################
# P1: BFS: Walk all paths step by step until shelter
# P2: Needs A* for multi-robot pathfinding. Use all robo postions as node. Use max robo-to-shelter distance as heuristic for the group
#     Rather slow due to the Grid implementation. Could be much faster using only tuples or even numbers like y*1000+x for positions. (Moves are simple additions, lookups are cheap)
#################
CRYSTAL = '#'
PATH = '.'
ROBOT = '@'
SHELTER = 'S'

# Single robot pathfinding to shelter:
# BFS: Store all possible moves from the current position, check them level by level until shelter is reached
def get_next_possible_positions(lake, pos, path, visited):
    return [ (npos, path+dir) for dir, npos in lake.neighbour90_pos(pos).items() if lake.get(npos) != CRYSTAL and npos not in visited ]

def robo_to_shelter(lake, robot_pos):
    visited = {robot_pos: ''}
    path = ''
    possible_positions = get_next_possible_positions(lake, robot_pos, path, visited)

    while possible_positions:
        next_possible = []
        for pos, path in possible_positions:
            if lake.get(pos) == SHELTER:
                return path
            visited[pos] = path
            next_possible.extend(get_next_possible_positions(lake, pos, path, visited))
        possible_positions = next_possible

    return None


# Walk all robots of a lake region to their shelters, return a dictionary of their paths
def compute_robos(lake):
    region_robots = { pos: '' for pos in lake.all_pos() if lake.get(pos) == ROBOT}
    for robot_pos in region_robots:
        region_robots[robot_pos] = robo_to_shelter(lake, robot_pos)
        #print(f"Robot at {robot_pos} path to shelter: {region_robots[robot_pos]}")
    return region_robots

# def paint_paths(lake, robos):
#     for pos, path in robos.items():
#         for dir in path:
#             next_pos = step(pos, dir)
#             lake.set(next_pos, ' ')
#             pos = next_pos 

###################
# Part 2: All robots walk in parallel.
# Try an A* approach: Store their positions and paths to priority queue for A* search
# - Have all robots' positions as key for the current node
# - (Track the 'known' path for every robot: remove a DIR if it leads into this robots direction, add it (reversed) if it moves away, ignore if it doesn't move the robot)
# - Cost is the max path length to shelter among all robots
# - Node has robots' positions

# Optimization: use a table of all positions an their distance to shelter in the labyrinth, instead of tracking the paths of the robots
# 180s -> 160s
def all_distances_to_shelter(lake):
    shelters = [pos for pos in lake.all_pos() if lake.get(pos) == SHELTER]
    dist = 0
    distances = { pos: dist for pos in shelters }
    next_positions = [ step(pos, dir) for pos in shelters for dir in _DIR4 if lake.get(step(pos, dir)) != CRYSTAL and step(pos, dir) not in distances  ]
    while next_positions:
        dist += 1
        new_next_positions = []
        for pos in next_positions:
            distances[pos] = dist
            new_next_positions.extend( step(pos, dir) for dir in _DIR4 if lake.get(step(pos, dir)) != CRYSTAL and step(pos, dir) not in distances )
        next_positions = new_next_positions
    return distances

# # OPTIMIZE: use int based postions with Y rows offset by INT_Y instead of tuples
# INT_Y = 1000
# def pos_to_int(pos): return pos[0] + INT_Y * pos[1]

# def all_distances_to_shelter_int(lake):
#     shelters = [pos for pos in lake.all_pos() if lake.get(pos) == SHELTER]
#     dist = 0
#     distances = { pos: dist for pos in shelters }
#     next_positions = [ step(pos, dir) for pos in shelters for dir in _DIR4 if lake.get(step(pos, dir)) != CRYSTAL and step(pos, dir) not in distances  ]
#     while next_positions:
#         dist += 1
#         new_next_positions = []
#         for pos in next_positions:
#             distances[pos] = dist
#             new_next_positions.extend( step(pos, dir) for dir in _DIR4 if lake.get(step(pos, dir)) != CRYSTAL and step(pos, dir) not in distances )
#         next_positions = new_next_positions
#     return distances


def node_key(positions) : return tuple(sorted(positions))

# A* search:
# OPTIMIZATION: add tie-breaker to prefer nodes with smaller heuristic in case of equal cost+heuristic : 270s -> 180s
# OPTIMIZATION: the list min/key-lambda take a lot of time, as cProfile shows. 
#               Add a heapq to track the smallest node costs with (cost+heuristic, heuristic as tie-braker, node key)
#               -> 90x faster, 2s now.
def parallel_walk(lake, robos):
    # heuristic optimiztion table
    distances = all_distances_to_shelter(lake)

    # Where we'd like to end up: all robots on shelter positions
    target_node = node_key( [pos for pos in lake.all_pos() if lake.get(pos) == SHELTER ] )

    start_node = {
        'positions': [ pos for pos in robos ],
        'path': '',
        'heuristic': max( [distances[pos] for pos in robos]),
        'cost': 0,
        'parent': None
    }

    open_list = { node_key(start_node['positions']): start_node }
    open_heap = []
    heapq.heappush(open_heap, (start_node['cost'] + start_node['heuristic'], start_node['heuristic'], node_key(start_node['positions'])))
    closed_list = {}

    while open_list:
        #current_key = min(open_list, key=lambda k: (open_list[k]['cost'] + open_list[k]['heuristic'])*1000 + open_list[k]['heuristic'] )
        _, _, current_key = heapq.heappop(open_heap)
        if current_key in closed_list: continue # Check necessary as heap-q might contain stale entry because of previously updated nodes which got lower cost
        current_node = open_list.pop(current_key)
        if current_key == target_node:
            return current_node['path']

        closed_list[current_key] = current_node
        cost = current_node['cost'] + 1

        for dir in _DIR4.keys():
            next_positions = [ step(pos, dir) if lake.get(step(pos, dir)) != CRYSTAL else pos for pos in current_node['positions']  ]
            next_key = node_key(next_positions)

            if next_key in closed_list: continue
            if next_key in open_list and open_list[next_key]['cost'] <= cost: continue # already found cheaper way here

            open_list[next_key] = {
                'positions': next_positions,
                'parent': current_node,
                'path': current_node['path'] + dir,
                'cost': cost,
                'heuristic': max( [distances[pos] for pos in next_positions])
            }
            heapq.heappush(open_heap, (open_list[next_key]['cost'] + open_list[next_key]['heuristic'], open_list[next_key]['heuristic'], next_key))

    # If we reach this, no path was found
    return None

###################
def solve(aoc_input, part1=True, part2=True, attr=None):
    regions = aoc_input.split("\n\n")

    p1_result = 1
    p2_result = 1
    for region in regions:
        lake = Grid.from_string(region)
        robos = compute_robos(lake)
        region_result = sum(len(path) for path in robos.values())
        p1_result = p1_result * region_result

        #paint_paths(lake, robos)
        #print(lake)
        parallel_path = parallel_walk(lake, robos)
        p2_result = p2_result * len(parallel_path)

    return p1_result, p2_result



#############
if __name__ == '__main__' :
    import sys
    import aoc
    puzzle = sys.modules[__name__]

    aoc.init(puzzle)
    aoc.run_tests(puzzle)
    #cProfile.run('aoc.run_puzzle(puzzle)')
    aoc.run_puzzle(puzzle)
