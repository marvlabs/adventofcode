#!python3
'''AoC 2026 Day 03'''
from grid import Grid

#############
CONFIG = {
    'year'          :   '2026',
    'day'           :   '03',
    'url'           :   'https://adventofcode.com/2026/day/03',
    'name'          :   "Day 03: Foggy Forest - rotated squares",
    'difficulty'    :   'D2',
    'learned'       :   'Thinking in rotations',
    't_used'        :   '40',
    'result_p1'     :   292,
    'result_p2'     :   1021,
}
#############
TESTS = [
 {
        'name'  : 'sq1-1',
        'input' : '''
#...#
.....
.....
.....
#...#
''',
        'p1' : 1,
        'p2' : None,
},
 {
        'name'  : 'sq1-2',
        'input' : '''
.#..#
.....
.....
.#..#
.....
''',
        'p1' : 1,
        'p2' : None,
},
 {
        'name'  : 'sq1-3',
        'input' : '''
.....
.....
.##..
.##..
.....
''',
        'p1' : 1,
        'p2' : None,
},
{
        'name'  : 'sq1-4',
        'input' : '''
#.###
.##.#
##.##
.#.#.
.##.#
''',
        'p1' : 1,
        'p2' : None,
},

 {
        'name'  : 'sq2-1',
        'input' : '''
#..#
.##.
.##.
#..#
''',
        'p1' : 2,
        'p2' : None,
},
 {
        'name'  : 'sq2-2',
        'input' : '''
#...#
.....
..#.#
.....
#.#.#
''',
        'p1' : 2,
        'p2' : None,
},
 {
        'name'  : 'sq2-3',
        'input' : '''
#...#..
.......
..#...#
.......
#...#..
.......
..#...#
''',
        'p1' : 2,
        'p2' : None,
},
 {
        'name'  : 'sq2-4',
        'input' : '''
.##..
.##.#
.....
#.##.
..##.
''',
        'p1' : 2,
        'p2' : None,
},
{
        'name'  : 'sq5',
        'input' : '''
#.#.#
.....
#.#.#
.....
#.#.#
''',
        'p1' : 5,
        'p2' : None,
},
{
        'name'  : 'sq30',
        'input' : '''
#####
#####
#####
#####
#####
''',
        'p1' : 30,
        'p2' : None,
},
{
        'name'  : 'rot1-1',
        'input' : '''
#...#
.....
.....
.....
#...#
''',
        'p1' : None,
        'p2' : 1,
},
{
        'name'  : 'rot1-2',
        'input' : '''
.#...
....#
.....
#....
...#.
''',
        'p1' : None,
        'p2' : 1,
},
{
        'name'  : 'rot1-3',
        'input' : '''
..#..
.....
#...#
.....
..#..
''',
        'p1' : None,
        'p2' : 1,
},
{
        'name'  : 'rot1-4',
        'input' : '''
....#..
.......
#......
.......
......#
.......
..#....
''',
        'p1' : None,
        'p2' : 1,
},
{
        'name'  : 'rot6-1',
        'input' : '''
#..#..#
.......
.......
#..#..#
.......
.......
#..#..#
''',
        'p1' : None,
        'p2' : 6,
},
{
        'name'  : 'rot6-2',
        'input' : '''
..#....
....#..
.#....#
...#...
#....#.
..#....
....#..
''',
        'p1' : None,
        'p2' : 6,
},
{
        'name'  : 'rot5',
        'input' : '''
#.###
.##.#
##.##
.#.#.
.##.#
''',
        'p1' : None,
        'p2' : 5,
},  
{
        'name'  : 'rotN',
        'input' : '''
#######
#######
#######
#######
#######
#######
#######
''',
        'p1' : None,
        'p2' : 196,
},
]
#################

def find_squares(g, x, y):
    if g.get((x, y)) != '#': return 0;

    count = 0
    for size in range(1, min(g.dim_x - x, g.dim_y - y)):
        if (g.get((x + size, y       )) == '#' and 
            g.get((x       , y + size)) == '#' and 
            g.get((x + size, y + size)) == '#'):
            count += 1
    return count


def find_rotated(g, x, y):
    if g.get((x, y)) != '#': return 0;

    count = 0
    for size in range(1, g.dim_y-y):
        for d1 in range(max(1, size-x), min(size+1, g.dim_x-x)):
            d2 = size - d1
            if (g.get((x + d1,      y + d2     )) == '#' and
                g.get((x + d1 - d2, y + d2 + d1)) == '#' and
                g.get((x - d2,      y + d1     )) == '#'):
                count += 1
    return count



def solve(aoc_input, part1=True, part2=True, attr=None) :
    p1_result = 0
    p2_result = 0
    g = Grid.from_string(aoc_input)
    for y in range(g.dim_y-1):
        for x in range(g.dim_x-1):
            p1_result += find_squares(g, x, y)
            p2_result += find_rotated(g, x, y)

    return p1_result, p2_result


#############
if __name__ == '__main__' :
    import sys
    import aoc
    puzzle = sys.modules[__name__]

    aoc.init(puzzle)
    aoc.run_tests(puzzle)
    aoc.run_puzzle(puzzle)
