#!python3
'''AoC 2026 Day 02'''
#############
CONFIG = {
    'year'          :   '2026',
    'day'           :   '02',
    'url'           :   'https://adventofcode.com/2026/day/02',
    'name'          :   "Day 2: Fulminating Farmland - Robowalk optimization",
    'difficulty'    :   'D1',
    'learned'       :   'Index, sort with custom order',
    't_used'        :   '20',
    'result_p1'     :   3492,
    'result_p2'     :   5749,
}
#############
TESTS = [
 {
        'name'  : 'robo-0',
        'input' : 'obbvb',
        'p1' : 16,
        'p2' : None,
    },
 {
        'name'  : 'robo-1',
        'input' : 'roygbv',
        'p1' : 11,
        'p2' : None,
    }, {
        'name'  : 'robo-2',
        'input' : 'vbgyor',
        'p1' : 30,
        'p2' : None,
    },
 {
        'name'  : 'robo-3',
        'input' : 'vvvvvv',
        'p1' : 35,
        'p2' : None,
    },

{
        'name'  : 'opt-0',
        'input' : 'rybryb', # rrbbyy
        'p1' : None,
        'p2' : 32,
    },
{
        'name'  : 'opt-1',
        'input' : 'vrvbvg', # rvvvbg
        'p1' : None,
        'p2' : 33,
    },
{
        'name'  : 'opt-2',
        'input' : 'groovyyoyo',
        'p1' : None,
        'p2' : 55,
    },
{
        'name'  : 'opt-3',
        'input' : 'roygbvroygbvroygbv',
        'p1' : None,
        'p2' : 103,
    },

]
#################
pattern='roygbv' # Order of waypoints
arrange='rvbgyo' # Which is the next longest waypoint for optimization

def distance(pos, target):
    distance = pattern.index(target) - pattern.index(pos)
    return distance + len(pattern) if distance < 1 else distance

def solve(aoc_input, part1=True, part2=True, attr=None) :
    program = 'r' + aoc_input.strip()
    p1_result = sum(distance(program[i], program[i+1]) for i in range(len(program)-1))

    # Sort the program steps according to the optimization order
    arranged = sorted(program, key=lambda x: arrange.index(x))
    p2_result = sum(distance(arranged[i], arranged[i+1]) for i in range(len(arranged)-1))
    
    return p1_result, p2_result


#############
if __name__ == '__main__' :
    import sys
    import aoc
    puzzle = sys.modules[__name__]

    aoc.init(puzzle)
    aoc.run_tests(puzzle)
    aoc.run_puzzle(puzzle)
