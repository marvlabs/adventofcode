#!python3
'''AoC 2026 Day xx'''
#############
CONFIG = {
    'year'          :   '2026',
    'day'           :   'xx',
    'url'           :   'https://adventofcode.com/2026/day/xx',
    'name'          :   "Day xx: ",
    'difficulty'    :   'D0',
    'learned'       :   '-',
    't_used'        :   '0',
    'result_p1'     :   None,
    'result_p2'     :   None,
}
#############
TESTS = [
 {
        'name'  : 'test-1',
        'input' : '''line1
line2
''',
        'p1' : None,
        'p2' : None,
},
]
#################

def solve(aoc_input, part1=True, part2=True, attr=None) :
    p1_result = 0
    p2_result = 0

    return p1_result, p2_result


#############
if __name__ == '__main__' :
    import sys
    import aoc
    puzzle = sys.modules[__name__]

    aoc.init(puzzle)
    aoc.run_tests(puzzle)
    aoc.run_puzzle(puzzle)
