#!python3
'''AoC 2026 Day 12'''
from grid import Grid, step, reverse_dir
#############
CONFIG = {
    'year'          :   '2026',
    'day'           :   '12',
    'url'           :   'https://adventofcode.com/2026/day/12',
    'name'          :   "Day 12: Unfathomable Workshop - TRULY large labyrinth",
    'difficulty'    :   'D3',
    'learned'       :   'Dijkstra strange constraints and stranger thinking',
    't_used'        :   '300',
    'result_p1'     :   877580941424508,
    'result_p2'     :   0,
}
#############
TESTS = [
 {
        'name'  : 'rooms-5',
        'input' : '''Room "T":

92tt9
2929t
TTt2T
ttt29
99t9t

##.##
##..#
..#..
#...#
##.##


Room "t":

t9tt9
9t2tt
t9t9t
tt22t
9tt29

##.##
##..#
..#..
#..##
##.##


Room "9":

92229
ttt9t
t2ttt
t9t29
9tt9t

##.##
###.#
..#..
#.###
##.##


Room "2":

92299
222t2
222t2
9t222
29229

##.##
#..##
..#..
##..#
##.##
''',
        'p1' : 19472200,
        'p2' : 0,
},
]
#################
# One of the coolest puzzles yet! Solving a maze with 3.5b side lenght, consisting of recursively expanded rooms, yeah.
# Starting with analyzing the lowest level rooms and 'solving' them with normal BFS to get all possible traversals from all doors,
# then 'test' deploying the next higher level, we find that:
# - doors with possible traversals are always at the middle of each side, now named 'W', 'N', 'S', 'E'
# - rooms 'stick' to their traffic shaping patterns.
# -> we can build up from the lowest level, creating meta-room rules out of the analyzed traversal data of the sub-rooms
#
# Implementation:
#
# Each named room holds input map and template and generated Grid representations.
# Analyzed data for every room on each level will contain:
# - doors: available entries {'E', 'W', 'N', 'S'}
# - dirs:  workable traversal directions with associated costs, i.e. {'WE': 1232, 'EW': 1232}, out of all possible combinations ('WE', 'EW', 'WN', 'NW', 'WS', 'SW', 'EN', 'NE', 'ES', 'SE', 'NS', 'SN')
# The rooms shape the traffic flow within the labyrinth, determining which paths are viable and how traversal costs accumulate.
# Some are 'blockers' like '9' in the test input: no path leads through them.
# Some only allow traversal between specific pairs of doors. If entering from West, you can only exit South, and if entering Nord, you can only exit East like room 't'.
# When exploding rooms one level, they seem to keep these properties. Of course the cost for the transversal goes up, as all sub-rooms accumulate.
#
# This could be used to optimized path finding a bit, but I opted for the general approach:
# - BFS Analyze the lowest exploded map for each room type, creating the base layer data for each room (possible traversals and associated cost)
# - Go up an iterations and analyze all rooms which now consist of 'tiles' of lower-level rooms:
#   -> Run a Dijkstra path finding from every door to find all reachable exits and their cost by
#      - entering the meta room at every door (half way on each side)
#      - Dijkstra-walk the grid with the constraint that we only can exit a tile in certain directions
#      - making sure that the next possible node is passable from where we come
#      - keeping track of the accumulated cost for priorization
#   This gives us the possible traversals of all level-1 rooms.
# - Repeat: go up to level 8. We than have level 8 tiles with traversals and cost.
# - Finally: Run level 9 for room 'T' and return the traversal result WE.
#   (Running one search from W to E would be enough, but the analysis is already there...) 
#################
WALL = '#'
FLOOR = '.'
RECURSION = 8

###################
# Mundane analysis (evey step counts as one)

# Walk a mundane deployed room from a door to find all reachable exits and their cost
def bfs_mundane_from_door(room, door_pos, pos_to_door):
    seen = set()
    exits = set()
    to_check = [door_pos]
    step_count = 0
    while to_check:
        check_next = []
        for current in to_check:
            if current in seen:
                continue
            seen.add(current)
            if current in pos_to_door and current != door_pos:
                exits.add((pos_to_door[current], step_count))
            for next_pos in room.neighbour90_pos(current).values():
                if next_pos in seen or room.get(next_pos) != FLOOR:
                    continue
                check_next.append(next_pos)
        step_count += 1
        to_check = check_next
    
    return exits

# Analyze a room: run bfs for each door to find all reachable exits and their cost
def analyze_deployed_mundane_room(room):
    half = room.dim_x // 2
    full = room.dim_x - 1
    #doors = [ pos for pos, char in room.all_items() if char == FLOOR and (pos[0] == 0 or pos[1] == 0 or pos[0] == full or pos[1] == full)]
    # Optimized: found working doors only at the middle of each wall
    doors = {'W': (0, half), 'N': (half, 0), 'S': (half, full), 'E': (full, half),}
    pos_to_door = {p: d for d, p in doors.items()}

    result = []

    for door_name, door_pos in doors.items():
        exits = bfs_mundane_from_door(room, door_pos, pos_to_door)
        # if found:
        #     print(f"   From door {door_name} found exits: {found}")
        for e in exits:
            #if ((e[0]+door_name,e[1])) not in result:
                result.append((door_name+e[0], e[1]))
            #assert door[0] in [0, full] or door[1] in [0, full] # Only halfway entries found while checking
    return result


# Test deploy rooms on lowest level to counter check the generic case
def deploy_room(rooms, room_name):
    template = rooms[room_name]['template']
    template_lines = template.split('\n')
    room_size = len(template_lines)

    deployed = Grid(room_size*room_size, room_size*room_size)

    for room_y, line in enumerate(template_lines):
        for room_x, room_name in enumerate(line):
            room = Grid.from_string(rooms[room_name]['map'])
            for y in range(room.dim_y):
                for x in range(room.dim_x):
                    deployed.set((room_x*room_size + x,room_y*room_size + y), room.get((x, y)))

    return deployed
###################

###################
# Dijkstra for doors on a level: each step has specific cost
# Return a set of reachable exits and their cost from the given door and direction like {('E', 894), ('S', 820), ('N', 840)}
nkey = lambda node : str(node['pos']) + node['dir']
def dijkstra_door_for_level(rooms, maze, door_pos, initial_dir, pos_to_door, level_below):
    start_node = { 'pos' : door_pos, 'dir' : initial_dir , 'cost' : 0 }
    visited = {}
    unvisited = [start_node]

    exits = set()
    
    while len(unvisited) :
        # Find the node with the lowest cost: An updatable priority queue would be nice here
        node = None
        for n in unvisited : 
            node = n if not node or n['cost'] < node['cost'] else node
        unvisited.remove(node)
        node_key = nkey(node)

        if node_key in visited : # We've already visited this node. This path cannot be cheaper. It could be the same cost -> We don't care in this case
            continue

        visited[node_key] = node
        tile_name = maze.get(node['pos'])
        tile_pos = node['pos']
        tile_dir = node['dir']

        # Exit check:
        if tile_pos != door_pos and tile_pos in pos_to_door:
            # We came onto a door from dir: Check whether we can exit it
            wanted_dir = tile_dir +  pos_to_door[tile_pos]
            if wanted_dir in level_below[tile_name]['dirs'].keys() :
                exits.add((pos_to_door[tile_pos], node['cost'] + level_below[tile_name]['dirs'][wanted_dir]) )

        # What are possible moves from this tile given the incoming direction
        for d in [ d for d in level_below[tile_name]['dirs'].keys() if d[0] == tile_dir]:
            next_tile_pos = step(tile_pos, d[1])
            if not maze.valid(next_tile_pos):
                # out of bounds
                continue
            next_tile_name = maze.get(next_tile_pos)
            if not reverse_dir(d[1]) in level_below[next_tile_name]['doors']:
                # tile won't allow traversal from this direction
                continue

            # Valid move: keep track of the accumulated cost (current + plus this tile for the used traversal + the step to the next tile)
            next_node = { 'pos' : next_tile_pos, 'dir' : reverse_dir(d[1]), 'cost' : node['cost'] + level_below[tile_name]['dirs'][d] + 1 }
            unvisited.append(next_node)

    return exits


# Analyze a room: run Dijkstra for each door to find all reachable exits and their cost
def analyze_undeployed_room(rooms, room_name, level):
    room = rooms[room_name]
    half = room['template_grid'].dim_x // 2
    full = room['template_grid'].dim_x - 1

    level_below = {}
    # This is the info of the rooms on level below, used to find the way through the maze
    for r_name, r in rooms.items():
        level_below[r_name] = r[level-1]

    #doors = [ pos for pos, char in room.all_items() if char == FLOOR and (pos[0] == 0 or pos[1] == 0 or pos[0] == full or pos[1] == full)]
    # Optimized: found working doors only at the middle of each wall
    doors = {'W': (0, half), 'N': (half, 0), 'S': (half, full), 'E': (full, half),}
    pos_to_door = {p: d for d, p in doors.items()}

    result = []
    for door_name, door_pos in doors.items():
        exits = dijkstra_door_for_level(rooms, room['template_grid'], door_pos, door_name, pos_to_door, level_below)
        for e in exits:
            result.append((door_name+e[0], e[1]))
    return result

###################

def solve(aoc_input, part1=True, part2=True, attr=None) :
    p1_result = 0
    p2_result = 0

    # Parse input into rooms structure. This will be amended with analyzed room data later
    rooms = {}
    input_chunks = aoc_input.split('\n\n\n')
    for chunks in input_chunks:
        room_parts = chunks.split('\n\n')
        room_name = room_parts[0].split('"')[1]
        rooms[room_name] = {
            'template'      : room_parts[1],
            'template_grid' : Grid.from_string(room_parts[1]),
            'map'           : room_parts[2],
            'map_grid'      : Grid.from_string(room_parts[2]),
        }

    # Analyze lowest 'mundane' level (level 0) for each room
    for room_name, room in rooms.items():
        r = room['map_grid']
        result_mundane = analyze_deployed_mundane_room(room['map_grid'])
        tile = {
            'dirs': { dir: cost for dir, cost in result_mundane },
            'doors': set( [ con[0] for con, _ in result_mundane ] )
        }
        rooms[room_name][0] = tile

    # Build up all level information until L8
    for level in range (1, RECURSION+1):
        for room_name, room in rooms.items():
            result = analyze_undeployed_room(rooms, room_name, level)
            tile = {
                'dirs': { dir: cost for dir, cost in result },
                'doors': set( [ con[0] for con, _ in result ] )
            }
            rooms[room_name][level] = tile

    ###########
    # VERIFICATION for our level-1 room analysis: Do we get the same result when actually deploying the rooms for one level up?
    # This is feasible for level-1 rooms, sidelength < 100, BFS manageable. Not needed in normal run
    # if __name__ == '__main__':
    #     print(f"VERIFICATION: Deploy level-1 rooms and check against computed analysis")
    #     for room_name, room in rooms.items():
    #         r = deploy_room(rooms, room_name)
    #         result_rec1 = analyze_deployed_mundane_room(r)
    #         tile = {
    #             'dirs': { dir: cost for dir, cost in result_rec1 },
    #             'doors': set( [ con[0] for con, _ in result_rec1 ] )
    #         }
    #         rooms[room_name]['1-TEST'] = tile
    #         if rooms[room_name]['1-TEST'] != rooms[room_name][1]:
    #             print(f"  Mismatch in room {room_name} at level 1: computed {rooms[room_name][1]}, deployed {rooms[room_name]['1-TEST']}")
    #         else:
    #             print(f"  Match in room {room_name} at level 1: OK")
    ###########

    result_T9 = analyze_undeployed_room(rooms, 'T', 9)
    p1_result = result_T9[0][1]

    return p1_result, p2_result

#############
if __name__ == '__main__' :
    import sys
    import aoc
    puzzle = sys.modules[__name__]

    aoc.init(puzzle)
    aoc.run_tests(puzzle)
    aoc.run_puzzle(puzzle)
