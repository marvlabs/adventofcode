#!python3
'''AoC 2026 Day 07'''
import sys

from grid import Grid
#############
CONFIG = {
    'year'          :   '2026',
    'day'           :   '07',
    'url'           :   'https://adventofcode.com/2026/day/07',
    'name'          :   "Day 07: Lava Flows - ",
    'difficulty'    :   'Dx',
    'learned'       :   '',
    't_used'        :   '',
    'result_p1'     :   '11331,11094',
    'result_p2'     :   None,
}
#############
TESTS = [
 {
        'name'  : 'test-1',
        'input' : '''A is at 10606,13707
B is +17,-161 from A
C is -91,+60 from D
E is at 10379,13888
G is +0,-0 from H
SHOVEL is between F and C
F is at 9960,13817
D is between E and B
''',
        'p1' : '10185,13797',
        'p2' : None,
},
]
(11551, 11479) 
#################
locations = {}
between = {}
relative = {}
away = {}

def parse_locations(aoc_input):
    for line in aoc_input.splitlines():
        if ' is at ' in line:
            name, rest = line.split(' is at ')
            x, y = map(int, rest.split(','))
            locations[name] = (x, y)
        elif ' is +' in line or ' is -' in line:
            name, rest = line.split(' is ')
            d, _, ref = rest.split()
            dx, dy = d.split(',')
            dx = int(dx.replace('+', ''))
            dy = int(dy.replace('+', ''))
            relative[name] = (dx, dy, ref)
        elif ' is between ' in line:
            name, rest = line.split(' is between ')
            a, _, b = rest.split()
            between[name] = (a, b)
            away[b] = (a, name)
            away[a] = (b, name)
        else:
            raise ValueError(f"Unrecognized line format: {line}")
    return locations, between, relative, away


def finditem(name):
    if name in locations:
        return locations[name]
    if name in between:
        a, b = between[name]
        a_loc = finditem(a)
        b_loc = finditem(b)
        if a_loc and b_loc:
            ax, ay = a_loc
            bx, by = b_loc
            print(f"Finding {name} between {a} at {a_loc} and {b} at {b_loc}")
            locations[name] = ((ax + bx) // 2, (ay + by) // 2)
            return ((ax + bx) // 2, (ay + by) // 2)
    if name in relative:
        dx, dy, ref = relative[name]
        ref_loc = finditem(ref)
        if ref_loc:
            rx, ry = ref_loc
            print(f"Finding {name} at {dx},{dy} from {ref} at {ref_loc}")
            locations[name] = (rx + dx, ry + dy)
            return (rx + dx, ry + dy)
    # if name in away:
    #     a, b = away[name]
    #     a_loc = finditem(a)
    #     b_loc = finditem(b)
    #     if a_loc and b_loc:
    #         ax, ay = a_loc
    #         bx, by = b_loc
    #         loc = (bx+bx-ax , by+by-ay) 
    #         print(f"Finding {name} away from {a} at {a_loc} and {b} at {b_loc}")
    #         locations[name] = loc
    #         return loc
    return None

def find_rest():
    for name in list(between.keys()) + list(relative.keys()):
        finditem(name)

def resolve_away():
    resolved = False
    for name in list(away.keys()):
        if name in locations: continue
        a, b = away[name]
        loc_a = finditem(a)
        loc_b = finditem(b)
        if loc_a is not None and loc_b is not None:
            ax, ay = loc_a
            bx, by = loc_b
            loc = (bx+bx-ax , by+by-ay)
            print(f"Resolving {name} away from {a} at {loc_a} and {b} at {loc_b}")
            locations[name] = loc
            resolved = True
    return resolved
        
        

def solve(aoc_input, part1=True, part2=True, attr=None) :
    global locations, between, relative, away
    locations = {}
    between = {}
    relative = {}
    away = {}
    locations, between, relative, away = parse_locations(aoc_input)
    print("\nlocations:", locations)
    print("\nbetween:", between)
    print("\nrelative:", relative)
    print("\naway:", away)

    loc = finditem('SHOVEL')
    p1_result = f"{loc[0]},{loc[1]}" if loc else None


    while resolve_away(): find_rest()
    #print("\nlocations:", locations)

    # last = 0
    # for name, loc in sorted(locations.items(), key=lambda item: item[1][1]):
    #     print(f"y {loc}   {loc[1] - last:4} - {name}")
    #     last = loc[1]

    offset_x = 19000
    offset_y = 13000
    factor = 2
    size_x = 1000
    size_y = 1000

    # g = Grid(size_x, size_y, '.')
    # for x,y in locations.values():
    #     grid_x = (x - offset_x) // factor
    #     grid_y = (y - offset_y) // factor
    #     if g.valid((grid_x, grid_y)):
    #         g.set((grid_x, grid_y), '#')
# JBH is between X and WMJVQ
    # print(g)
    JBH = finditem('JBH')
    WMJVQ = finditem('WMJVQ')
    print(f"JBH: {JBH}, WMJVQ: {WMJVQ}")
    sys.setrecursionlimit(10000)
    loc_X = finditem('X')
    print(f"loc_X: {loc_X}")
    p2_result = f"{loc_X[0]},{loc_X[1]}" if loc_X else None
    return p1_result, p2_result


#############
if __name__ == '__main__' :
    import sys
    import aoc
    puzzle = sys.modules[__name__]

    aoc.init(puzzle)
    aoc.run_tests(puzzle)
    aoc.run_puzzle(puzzle)
