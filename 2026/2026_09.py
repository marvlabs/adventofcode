#!python3
'''AoC 2026 Day 09'''
from grid import Grid, step, reverse_dir
#############
CONFIG = {
    'year'          :   '2026',
    'day'           :   '09',
    'url'           :   'https://adventofcode.com/2026/day/09',
    'name'          :   "Day 09: Peaceful Parlor - Fix this PCB labyrinth!",
    'difficulty'    :   'D3',
    'learned'       :   'Closed loop detection can be too much',
    't_used'        :   '240',
    'result_p1'     :   7987654246,
    'result_p2'     :   8697144750,
}
#############
TESTS = [
 {
        'name'  : 'tiny',
        'input' : '''
F-7
|#|
L-J
''',
        'p1' : 50104,
        'p2' : 50104,
},
 {
        'name'  : 'mid',
        'input' : '''
...#..
......
F...F.
L..7..
......
...#..
''',
        'p1' : 290521,
        'p2' : 662985,
},
 {
        'name'  : 'large',
        'input' : '''
..........
.|.F..|...
..|....-..
...L.F-..J
L...#...-.
.....-...|
..7#L..|..
|.........
..||..-.-.
..........
''',
        'p1' : 1853455,
        'p2' : 2663193,
},
]
#################
# Oh my, that took some time...
# First part was straight forward. Once the test case passed: voilà the damaged ice cream board popped out in all its glory.
# Then... a lot of optimization, deducing, loop checking, illegal move avoidance and... the test cases passed.
# And the big board... almost :-(
# It looked beautiful, though. But not all damaged tiles were repaired. Why not? 
# Oh, because my loop detection would not create loops out of the remaining tiles. Quiet rightly so.
# So, on to some backtracking. And that surely would have worked. In a week or two running time maybe.
# Back to the drawing board: Turns out that adding an additional constraint for cases where a line can go in
# two directions by checking that it does not end up close to us on the other end and force a loop is enough!
# This reduces the ambiguity enough to iteratively solve all tiles.

TILE_PRINT = {
    '|' : 2,
    '-' : 3,
    'F' : 5,
    '7' : 7,
    'L' : 11,
    'J' : 13,
}
TILE_DIRECTIONS = {
    '|' : set(['N', 'S']),
    '-' : set(['E', 'W']),
    'F' : set(['E', 'S']),
    '7' : set(['S', 'W']),
    'L' : set(['N', 'E']),
    'J' : set(['N', 'W']),
}
TILE_CONNECTS_TO = {
    'E' : set(['-', 'F', 'L']),
    'W' : set(['-', '7', 'J']),
    'N' : set(['|', 'L', 'J']),
    'S' : set(['|', 'F', '7']),
}
TILE_CONNECTS_FROM = {
    'W' : set(['-', 'F', 'L']),
    'E' : set(['-', '7', 'J']),
    'S' : set(['|', 'L', 'J']),
    'N' : set(['|', 'F', '7']),
}

DAMAGED = '.'
OBSTRUCTED = '#'
LABYRINTH_CHARS = {DAMAGED: '·', OBSTRUCTED: 'X', 'F': '┏', '7': '┓', 'L': '┗', 'J': '┛', '|': '┃', '-': '━'}

### Print cost calculation
time_x = 1000
time_y = 1
def print_time(b):
    return sum( [ TILE_PRINT[b.get(pos)] * (1 + (time_x * pos[0]) + (time_y * pos[1])) for pos in b.all_pos() if b.get(pos) in TILE_PRINT ] )
###

# Get the tile which leads to the two specified directions
def get_tile_for(directions):
    for tile, dirs in TILE_DIRECTIONS.items():
        if set(directions) == dirs:
            return tile
    return None


# Find the end of a line helper, to see whether we're about to close a loop
def find_end_of_line(board, origin, dir):
    steps = 1
    pos = origin
    while (pos := step(pos, dir)) != origin:
        steps += 1
        tile = board.get(pos)
        if not tile or tile == OBSTRUCTED or tile == DAMAGED:
            return pos, steps
        dir = next(iter(TILE_DIRECTIONS[tile] ^ {reverse_dir(dir)}), None)
    return pos, steps


# Check whether we can place a tile at pos, given the constraints of the neighbouring tiles, rim etc.
# Part 2: Also check whether placing a certain tile would force a closed loop as additional constraint - this is enough to deduce the ambiguous cases
def deduce_tile(board, pos, check_backwalk=False):
    mandatory_dirs = set()
    no_dirs = set()
    possible_dirs = set()

    neighbours = board.neighbours90(pos)
    for dir, neighbour in neighbours.items():
        if not neighbour or neighbour == OBSTRUCTED:
            no_dirs.add(dir)
        elif neighbour == DAMAGED:
            possible_dirs.add(dir)
        elif neighbour in TILE_CONNECTS_FROM[dir]:
            mandatory_dirs.add(dir)
        else:
            no_dirs.add(dir)

    if check_backwalk:
        if len(mandatory_dirs) == 1 and len(possible_dirs) > 1:
            for dir in list(possible_dirs):
                # Check with a backwalk if placing a tile leadingin this direction would close a short loop
                end_of_line, line_size = find_end_of_line(board, pos, next(iter(mandatory_dirs)))
                if step(pos, dir) == end_of_line:
                    possible_dirs.remove(dir)
                    no_dirs.add(dir)

    if len(mandatory_dirs) == 2:
        return get_tile_for(mandatory_dirs)
    if len(mandatory_dirs) + len(possible_dirs) == 2:
        return get_tile_for(mandatory_dirs | possible_dirs)
    
    return None


# Iterate damaged tiles, repair what we can find and repeat until no more can be found
def fill_missing_tiles(board, check_backwalk=False):
    tiles_placed = []
    none_found = False
    while not none_found:
        none_found = True
        
        for pos in board.all_pos():
            if board.get(pos) != DAMAGED: continue
            
            if tile := deduce_tile(board, pos, check_backwalk):
                board.set(pos, tile)
                tiles_placed.append(pos)
                none_found = False
    return tiles_placed

###
# Check whether we have a loop from a tile, return length if we reach the starting position
def has_loop_from(board, pos):
    dir = next(iter(TILE_DIRECTIONS[board.get(pos)]), None)
    end_pos, loop_size = find_end_of_line(board, pos, dir)
    return loop_size if end_pos == pos else 0
###

def solve(aoc_input, part1=True, part2=True, attr=None) :
    board = Grid.from_string(aoc_input)
    all_tiles = [ pos for pos in board.all_pos() if board.get(pos) != OBSTRUCTED ]

    tiles_placed = fill_missing_tiles(board, check_backwalk=False) #fill_obvious(board)
    #print(f"Filled {len(tiles_placed)} obvious damaged tiles")
    p1_result = print_time(board)


    tiles_placed = fill_missing_tiles(board, check_backwalk=True)
    #print(f"Filled {len(tiles_placed)} damaged tiles by additionally backwalk-checking for loops")

    if has_loop_from(board, all_tiles[0]) == len(all_tiles):
        #print("Full loop completed")
        p2_result = print_time(board)
    else:
        #print("Full loop not completed")
        p2_result = None
    #print(board.mapped(labmap))

    return p1_result, p2_result


#############
if __name__ == '__main__' :
    import sys
    import aoc
    puzzle = sys.modules[__name__]

    aoc.init(puzzle)
    aoc.run_tests(puzzle)
    aoc.run_puzzle(puzzle)



    # tiles_placed = fill_not_looping(board)
    # all_tiles = [ pos for pos in board.all_pos() if board.get(pos) != obstructed ]
    # global Full_loop_size
    # Full_loop_size = len(all_tiles)

    # repaired_board = repair_next(board, 0)
    # if repaired_board:
    #     print("Repair successful")
    #     if has_loop_from(repaired_board, (board.dim_x-1, 0)) == Full_loop_size:
    #         print("Full loop completed")
    #         print(repaired_board.mapped(labmap))
            
    #     p2_result = print_time(repaired_board)

    # else:
    #     print("Repair failed")
    # # while placed:=repair(board):
    #     #print(f"Placed {len(placed)} tiles")
    # #print(repaired_board.mapped(labmap))


# def repair(board):
#     corrupted_tiles_pos = [ pos for pos in board.all_pos() if board.get(pos) == damaged ]
#     placed = []
#     # Find one which has one mandatory and two optional directions
#     for pos in corrupted_tiles_pos:
#         if pos in placed:
#             continue
#         mandatory_dirs, no_dirs, possible_dirs = inspect_tile(board, pos)
#         if len(mandatory_dirs) == 1 and len(possible_dirs) == 2:



#             for dir in possible_dirs:
#                 if test_place_possible(board, pos, (mandatory_dirs | {dir})):
#                     board.set(pos, get_tile_for(mandatory_dirs | {dir}))
#                     placed.extend(fill_obvious(board))
#                     #corrupted_tiles_pos = [ pos for pos in board.all_pos() if board.get(pos) == damaged ]
#                     placed.append(pos)
#                     break
#     return placed

# # Recursively repair: 
# # - Find one pos
# # - Try one option and check for loops or impoosibles and leads to a valid placement
# # - If yes, recurse
# # - Try next if recursion fails
# # - Recursion succeeds if we reach the full loop
# def repair_next(board, depth):
#     if has_loop_from(board, (board.dim_x-1, 0)) == Full_loop_size:
#         return board

#     corrupted_tiles_pos = [ pos for pos in board.all_pos() if board.get(pos) == damaged ]

#     print(f"repair_next called at depth {depth} with {len(corrupted_tiles_pos)} corrupted tiles")

#     for pos in corrupted_tiles_pos:
#         mandatory_dirs, no_dirs, possible_dirs = inspect_tile(board, pos)
#         if len(mandatory_dirs) == 1 and len(possible_dirs) == 2:
#             for dir in possible_dirs:
#                 if new_board := test_place_possible(board, pos, (mandatory_dirs | {dir}), depth):
#                         repaired_board = repair_next(new_board, depth+1)
#                         if repaired_board:
#                             return repaired_board
#                         # If recursion fails, try next direction

#     return None



# def test_place_possible(board, pos, dirs, depth=0):
#     test_board = board.copy()
#     test_tile = get_tile_for(dirs)
#     test_board.set(pos, test_tile)
#     tiles_placed = fill_obvious(test_board)
#     tiles_placed.append(pos)
#     if not illegal_move_from(test_board, tiles_placed):
#         print(f"depth {depth}: placed {len(tiles_placed)} tiles")
#         print(test_board.mapped(labmap))
#         #board.set(pos, test_tile)
#         return test_board
#     return None


# # Walk from pos in dir until we either complete a loop or cannot go further
# def walk(board, origin, pos, dir, steps):
#     steps += 1
#     pos = step(pos, dir)
#     if pos == origin:
#         return steps

#     tile = board.get(pos)
#     if not tile or tile == obstructed or tile == damaged:
#         return 0
#     next_dir = next(iter(tiles[tile] ^ {reverse_dir[dir]}), None)
#     #tiles[tile][0] if tiles[tile][0] != reverse_dir[dir] else tiles[tile][1]
#     return walk(board, origin, pos, next_dir, steps)


# # Check if we have a loop from a tile
# def has_loop_from(board, pos):
#     dir = next(iter(tiles[board.get(pos)]), None)
#     loop_size = walk(board, pos, pos, dir, 0)
#     return loop_size

# def is_impossible(board, pos):
#     mandatory_dirs, no_dirs, possible_dirs = inspect_tile(board, pos)

#     if len(no_dirs) > 2:
#         return True

#     return False


# # Check whether the newly deduced tiles create an illegal move
# def illegal_move_from(board, pos_list):
#     neighbour_pos = set()
#     for pos in pos_list:
#         neighbour_pos.update(board.neighbour90_pos(pos).values())
#         loop_size = has_loop_from(board, pos)

#         if loop_size > 0 and loop_size < Full_loop_size:
#             return True

#     for pos in [ pos for pos in board.all_pos() if board.get(pos) == damaged ]:
#         if is_impossible(board, pos):
#             return True
#     return False
