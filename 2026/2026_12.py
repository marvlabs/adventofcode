#!python3
'''AoC 2026 Day 12'''
from grid import _DIR4, Grid, step, reverse_dir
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
WALL = '#'
FLOOR = '.'
RECURSION = 8


###################
# Mundane analysis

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
# Dijkstra for doors on a level



nkey = lambda node : str(node['pos']) + node['dir']
nstr = lambda node : f'{node["pos"]} {node["dir"]} {node["cost"]}'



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

        #print(f"Visiting tile: {tile_pos}, tile name: {tile_name}, from direction: {node['dir']}, cost: {node['cost']}. Tile has valid dirs: {list(level_below[tile_name]['dirs'].keys())}")


        if tile_pos != door_pos and tile_pos in pos_to_door:
            # We came onto a door from dir: Check whether we can exit it
            wanted_dir = tile_dir +  pos_to_door[tile_pos]
            if wanted_dir in level_below[tile_name]['dirs'].keys() :
                exits.add((pos_to_door[tile_pos], node['cost'] + level_below[tile_name]['dirs'][wanted_dir]) )


        for d in [ d for d in level_below[tile_name]['dirs'].keys() if d[0] == tile_dir]:
            #print(f"Tile: {node['pos']} {tile_name}, Direction: {d}")
            next_tile_pos = step(tile_pos, d[1])
            if not maze.valid(next_tile_pos):
                continue
            next_tile_name = maze.get(next_tile_pos)
            if not reverse_dir(d[1]) in level_below[next_tile_name]['doors']:
                continue
            next_node = { 'pos' : next_tile_pos, 'dir' : reverse_dir(d[1]), 'cost' : node['cost'] + level_below[tile_name]['dirs'][d] + 1 }
            unvisited.append(next_node)

    return exits


# Analyze a room: run bfs for each door to find all reachable exits and their cost
def analyze_undeployed_room(rooms, room_name, level):
    #print(f"Analyzing undeployed room {room_name} at level {level}")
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

    rooms_at_level = []

    rooms = {}
    input_chunks = aoc_input.split('\n\n\n')
    for chunks in input_chunks:
        room_parts = chunks.split('\n\n')
        room_name = room_parts[0].split('"')[1]
        rooms[room_name] = {
            'template': room_parts[1],
            'template_grid': Grid.from_string(room_parts[1]),
            'map': room_parts[2],
            'map_grid': Grid.from_string(room_parts[2]),
        }



    for room_name, room in rooms.items():
        #print(f"Analyzing room {room_name}")
        if True:
            #print(f" Analyzing room mundane {room_name}")
            r = room['map_grid']
            #print(room['map_grid'])
            result_mundane = analyze_deployed_mundane_room(room['map_grid'])
            tile = {}
            tile['dirs'] = { dir: cost for dir, cost in result_mundane }
            tile['doors'] = set( [ con[0] for con, _ in result_mundane ] )
            #print(tile)
            rooms[room_name][0] = tile

        if False:
            print(f" Analyzing deployed rec-1 room {room_name}")
            r = deploy_room(rooms, room_name)
            result_rec1 = analyze_deployed_mundane_room(r)
            tile = {}
            tile['dirs'] = { dir: cost for dir, cost in result_rec1 }
            tile['doors'] = set( [ con[0] for con, _ in result_rec1 ] )
            #print(exits_rec1, result_rec1)
            rooms[room_name]['1-TEST'] = tile
            #print(r)
            print(f" room {room_name} : {room}")

    for level in range (1, RECURSION+1):
        for room_name, room in rooms.items():
            result = analyze_undeployed_room(rooms, room_name, level)
            #print(f" Room {room_name} at level {level} analysis result: {result}")
            tile = {}
            tile['dirs'] = { dir: cost for dir, cost in result}
            tile['doors'] = set( [ con[0] for con, _ in result ] )
            rooms[room_name][level] = tile


    result = analyze_undeployed_room(rooms, 'T', 9)
    #print(f" Room T at level 9 analysis result: {result}")
    p1_result = result[0][1]

    return p1_result, p2_result


#############
if __name__ == '__main__' :
    import sys
    import aoc
    puzzle = sys.modules[__name__]

    aoc.init(puzzle)
    aoc.run_tests(puzzle)
    aoc.run_puzzle(puzzle)
