#!python3
'''AoC 2026 Day 10'''
from os import path

from grid import _DIR4, Grid, reverse_dir, step
#############
CONFIG = {
    'year'          :   '2026',
    'day'           :   '10',
    'url'           :   'https://adventofcode.com/2026/day/10',
    'name'          :   "Day 10: Icy Expanse",
    'difficulty'    :   'D0',
    'learned'       :   'BFS',
    't_used'        :   '40', # p1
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
        'p2' : None# 21*16*32,
},
]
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


# Walk all robots of a lake region to their shelters, return a dictionary of their paths (can be used in p2 :-)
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
# - Track the 'known' path for every robot: remove a DIR if it leads into this robots direction, add it (reversed) if it moves away, ignore if it doesn't move the robot
# - Cost is the max path length among all robots
# - Node has robots' positions and their known paths

def node_key(positions) : return tuple(sorted(positions))

def parallel_walk(lake, robos):

    # Where we'd like to end up: all robots on shelter positions
    target_key = node_key( [pos for pos in lake.all_pos() if lake.get(pos) == SHELTER ] )

    start_node = {
        'positions': [ pos for pos in robos ],
        'dir' : '',
    }
    start_node['paths'] = [ robos[pos] for pos in robos ]
    start_node['heuristic'] = max(len(path) for path in robos.values())
    start_node['cost'] = 0
    start_node['parent'] = None

    open_list = { node_key(start_node['positions']): start_node }
    closed_list = {}

    while open_list:
        cheapest_key = min(open_list, key=lambda k: (open_list[k]['cost'] + open_list[k]['heuristic'])*1000 + open_list[k]['heuristic'] )
        current_node = open_list.pop(cheapest_key)

        key = node_key(current_node['positions'])

        if key == target_key:
            return walk_back(current_node)

        closed_list[key] = current_node
        # if len(closed_list) % 1000 == 0:
        #     print(f"Visisted positions: {len(closed_list)}, open: {len(open_list)}")

        for dir in possible_dir_all_robots(lake, current_node['positions']):
            cost = current_node['cost'] + 1
            positions = []
            paths = []
            for pos, path in zip(current_node['positions'], current_node['paths']):
                if lake.get(step(pos, dir)) != CRYSTAL:
                    positions.append(step(pos, dir))
                    if path and path[0] == dir:
                        paths.append(path[1:])
                    else:
                        paths.append(reverse_dir(dir)+path)
                else:
                    positions.append(pos)
                    paths.append(path)


            next_key = node_key(positions)
            if next_key in closed_list: continue
            if next_key in open_list and open_list[next_key]['cost'] <= cost: continue # already found cheaper way here


            open_list[next_key] = {
                'positions': positions,
                'dir': dir,
                'parent': current_node,
                'cost': cost,
                'paths': paths,
                'heuristic': max(len(path) for path in paths)
            }

    # If we reach here, no path was found
    return None




def possible_dir_all_robots(lake, positions):
    possible_dirs = []
    for dir in _DIR4.keys():
        for pos in positions:
            if lake.get(step(pos, dir)) != CRYSTAL:
                possible_dirs.append(dir)
                break
    return possible_dirs


def walk_back(node):
    path = []
    while node:
        path.append(node['dir'])
        node = node['parent']
    return "".join(path[::-1])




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
        print(lake)
        all_paths = parallel_walk(lake, robos)
        print (f"ALL ROBOTS PATHS: {all_paths}")
        p2_result = p2_result * len(all_paths)



    return p1_result, p2_result



#############
if __name__ == '__main__' :
    import sys
    import aoc
    puzzle = sys.modules[__name__]

    aoc.init(puzzle)
    aoc.run_tests(puzzle)
    aoc.run_puzzle(puzzle)
