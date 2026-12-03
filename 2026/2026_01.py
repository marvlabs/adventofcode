#!python3
'''AoC 2026 Day 01'''
# from pprint import pprint as pp
from operator import mul
from functools import reduce
from collections import Counter

#############
CONFIG = {
    'year'          :   '2026',
    'day'           :   '01',
    'url'           :   'https://adventofcode.com/2026/day/01',
    'name'          :   "Day 1: Dusty Shed - Elvelist counting",
    'difficulty'    :   'D1',
    'learned'       :   'List Counter & reduce',
    't_used'        :   '7',
    'result_p1'     :   145344468,
    'result_p2'     :   11290448,
}
#############
TESTS = [
 {
        'name'  : 'testlist',
        'input' : '''57
57
55
57
76
78
57
45
43
78
43
76
43
78
57
45
57
76
43
43
76
''',
        'p1' : 186276,
        'p2' : 193050,
    },
]
#################


def solve(aoc_input, part1=True, part2=True, attr=None) :
    counts = Counter(map(int, aoc_input.splitlines()))
    p1_result = reduce(mul, (x for x, _ in counts.most_common(3)))
    p2_result = reduce(mul, (x for x, _ in counts.most_common()[:-4:-1]))
    return p1_result, p2_result

#############
if __name__ == '__main__' :
    import sys
    import aoc
    puzzle = sys.modules[__name__]

    aoc.init(puzzle)
    aoc.run_tests(puzzle)
    aoc.run_puzzle(puzzle)
