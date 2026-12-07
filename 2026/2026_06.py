#!python3
'''AoC 2026 Day 06'''
from grid import Grid, step

#############
CONFIG = {
    'year'          :   '2026',
    'day'           :   '06',
    'url'           :   'https://adventofcode.com/2026/day/06',
    'name'          :   "Day 06: Obscured Airfield - puzzle-fill the numbers",
    'difficulty'    :   'D2',
    'learned'       :   'sometimes tedious works',
    't_used'        :   '60',
    'result_p1'     :   1555,
    'result_p2'     :   '30,50',
}
#############
TESTS = [
 {
        'name'  : 'test-1',
        'input' : '''7-8
6-9,8
1-4,6
5-7,6,2
9-2,4
3-1
8-3
''',
        'p1' : 6,
        'testattr': [7, (11,20), (10,22), (12,20)],
        'p2' : '12,22',
},
]
#################

# Part one: fill in the puzzle grid with the given connections

# Part two: find the correct orientation anchored by ligths 1,2,3 by doing flips, rotations, and translations
# Where is the '2026' target located, if the lights 1, 2, and 3 are at the given coordinates?
Target = [2026, (47, 30), (29, 59), (56, 35)]


# Read all connections into a dictionary mapping each tile to the set of tiles it is connected to
# Any given connection als connects backwards
def parse_connections(aoc_input):
    connections = {}
    for line in aoc_input.splitlines():
        number, connected = line.split('-')
        number = int(number)
        if number not in connections:
            connections[number] = set()
        connected = {int(x) for x in connected.split(',')}
        connections[number].update(connected)
        for c in connected:
            # Add the reverse connection as well
            if c not in connections:
                connections[c] = set()
            connections[c].add(number)
    return connections


# Find the next rim tile that is not the last tile and has at most 3 connections from the current tile
def next_rim(connections, tile, last_tile):
    for t in connections[tile]:
        if t == last_tile: continue
        if len(connections[t]) > 3: continue
        return t, tile
    return None


# Walk the rim: starting from a corner and fill in the rim tiles in clockwise order
# Walk the inners surface finding the tile that connects to the already placed neighbors
def fill_grid(connections):

    #corners = {n for n, c in connections.items() if len(c) == 2}
    #rims    = {n for n, c in connections.items() if len(c) == 3}
    inner_tiles   = {n for n, c in connections.items() if len(c) == 4}

    # Determine the side length of the grid based on the number of connections, we assume a square grid
    side = int(len(connections) ** 0.5)
    g = Grid(side, side, 'x')

    # Find a random corner to start the rim walk (a piece with only two connections) and set the top left position
    tile = next(t for t, n in connections.items() if len(n) == 2)
    last_tile = None
    pos = (0, 0)
    g.set(pos, tile)

    # Walk around the rim in clockwise order starting from the top-left corner. Switch direction when a corner is reached
    for dir in [ 'E', 'S', 'W', 'N']:
        while True:
            pos = step(pos, dir)
            tile, last_tile = next_rim(connections, tile, last_tile)
            g.set(pos, tile)
            if len(connections[tile]) == 2:
                break

    # Walk the inner surface, looking for the tile that connects to the left and top neighbors 
    # (it's the one of the two they have in common which is not already placed)
    for y in range(1, g.dim_y-1):
        for x in range(1, g.dim_x-1):
            t1, t2 = list(connections[g.get((x-1, y))].intersection(connections[g.get((x, y-1))]))
            tile = t1 if t1 in inner_tiles else t2
            g.set((x, y), tile)
            inner_tiles.remove(tile)

    #print(g.val_to_string(5))
    return g


# Check if the target lights are at the expected positions relative to each other.
# Return the translation offset if they are.
def check_target_position(g, target):

    # Find translation offset of light 1
    isat_1 = g.find_one(1)
    x_offset = target[1][0] - isat_1[0]
    y_offset = target[1][1] - isat_1[1]
    
    # Check if the other lights are at the expected positions given the translation offset of light 1
    isat_2 = g.find_one(2)
    if isat_2[0] + x_offset != target[2][0] or isat_2[1] + y_offset != target[2][1]:
        return False

    isat_3 = g.find_one(3)
    if isat_3[0] + x_offset != target[3][0] or isat_3[1] + y_offset != target[3][1]:
        return False

    return (x_offset, y_offset)


# Test all rotations and flips of the grid until the correct orientation is found
def rotate_flip_test(g, target):
    for flip in [None, True, False]:
        g_test = g
        if flip is not None:
            g_test = g_test.flip(horizontal=flip)

        g_rotated = g_test
        for rotate in range(4):
            if rotate : 
                g_rotated = g_rotated.rotate(clockwise=True)
            
            if (offset :=check_target_position(g_rotated, target)):
                # Found the correct orientation and offset, return the adjusted position of the target
                pos_target = g_rotated.find_one(target[0])
                return (f"{pos_target[0] + offset[0]},{pos_target[1] + offset[1]}")

    return None


def solve(aoc_input, part1=True, part2=True, attr=None) :
    connections = parse_connections(aoc_input)
    grid = fill_grid(connections)

    p1_result = grid.get((grid.dim_x // 2, grid.dim_y // 2))
    p2_result = rotate_flip_test(grid, Target if attr is None else attr)

    return p1_result, p2_result


#############
if __name__ == '__main__' :
    import sys
    import aoc
    puzzle = sys.modules[__name__]

    aoc.init(puzzle)
    aoc.run_tests(puzzle)
    aoc.run_puzzle(puzzle)



#########

# # Find a tile in the given list that connects to the specified set of tiles
# def find_tile(connections, tile_list, connects_to):
#     for tile in tile_list:
#         if connects_to <= connections[tile]:
#             return tile
#     return None

# VERY cumbersome fill alg: 
# - pull a corner and place it at the top-left
# - fill the top row with rim tiles
# - place the top-right corner
# - fill the right column with rim tiles
# - place the bottom-right corner
# - fill the bottom row with rim tiles
# - place the bottom-left corner
# - fill the left column with rim tiles
# - fill the inner grid with inner tiles
# MUST be beautified...
# def fill_grid(connections):

#     corners = {n for n, c in connections.items() if len(c) == 2}
#     rims    = {n for n, c in connections.items() if len(c) == 3}
#     inner   = {n for n, c in connections.items() if len(c) == 4}


#     # Determine the side length of the grid based on the number of connections, we assume a square grid
#     side = int(len(connections) ** 0.5)
#     g = Grid(side, side, 'x')


#     c1_nr = corners.pop()

#     g.set((0,0), str(c1_nr))
#     # r1_nr = c1[1].pop()
#     # r1 = (r1_nr, tiles[r1_nr])
#     # g.set((1, 0), str(r1_nr))
#     # rims.remove(r1_nr)

#     y = 0 
#     connects_to = c1_nr
#     for x in range(1, side-1):
#         rim_nr = find_tile(connections, rims, set([connects_to]))

#         g.set((x, y), str(rim_nr))
#         rims.remove(rim_nr)
#         connects_to = rim_nr

#     c2_nr = find_tile(connections, corners, set([connects_to]))
#     g.set((side-1, 0), str(c2_nr))
#     corners.remove(c2_nr)
#     connects_to = c2_nr

#     x = side-1
#     for y in range(1, side-1):
#         rim_nr = find_tile(connections, rims, set([connects_to]))
#         g.set((x, y), str(rim_nr))
#         rims.remove(rim_nr)
#         connects_to = rim_nr

#     c3_nr = find_tile(connections, corners, set([connects_to]))
#     g.set((side-1, side-1), str(c3_nr))
#     corners.remove(c3_nr)
#     connects_to = c3_nr

#     y = side-1
#     for x in range(side-2, 0, -1):
#         rim_nr = find_tile(connections, rims, set([connects_to]))
#         g.set((x, y), str(rim_nr))
#         rims.remove(rim_nr)
#         connects_to = rim_nr

#     c4_nr = find_tile(connections, corners, set([connects_to]))
#     g.set((0, side-1), str(c4_nr))
#     corners.remove(c4_nr)
#     connects_to = c4_nr

#     x = 0
#     for y in range(side-2, 0, -1):
#         rim_nr = find_tile(connections, rims, set([connects_to]))
#         g.set((x, y), str(rim_nr))
#         rims.remove(rim_nr)
#         connects_to = rim_nr

#     for y in range(1, side-1):
#         for x in range(1, side-1):
#             inner_nr = find_tile(connections, inner, set(int(g.get(pos)) for pos in [(x-1, y), (x, y-1)]))
#             g.set((x, y), str(inner_nr))
#             inner.remove(inner_nr)
#             #connects_to = inner_nr

#     return g
