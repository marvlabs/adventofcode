#!python3
'''AoC 2026 Day 08'''
#############
CONFIG = {
    'year'          :   '2026',
    'day'           :   '08',
    'url'           :   'https://adventofcode.com/2026/day/08',
    'name'          :   "Day 08: Word Pass - looong password algorithm",
    'difficulty'    :   'D3',
    'learned'       :   'Backwards thinking, off by what?',
    't_used'        :   '120',
    'result_p1'     :   'shjgrcqwhjqcshqc',
    'result_p2'     :   'csjhwqgrccjgrcsh',
}
#############
TESTS = [
 {
        'name'  : 'test-1',
        'input' : '''Seed: abcde
Password start: 60
Password length: 8
''',
        'p1' : 'dceacbed',
        'p2' : 'edebcaac',
},
]
#################

###
# P1: Forward algorithm implementation
def extend(seed, length):
    extended = seed
    index = 0
    while len(extended) < length:
        index += 1
        extended += extended[index+index-2:index-2 if index-2>=0 else None:-1]
    return extended
    
def gen_pw(seed, start, length):
    return extend(seed, start+length)[start-1:start+length-1]
###

### Ha ha, there were none to find.
# def cycle_detect(seed, length):
#     extended = extend(seed, length)
#     for c in list(seed):
#         positions = [i for i, x in enumerate(extended) if c == x]
#         print (f"Char diff {c}: { [positions[i+1]-positions[i] for i in range(len(positions)-1)]}", )
###

### P2 Backward: where does the needed character at index x come from in the previous iteration?

idx_to_iterations = {}
def compute_iterations(seed, length):
    size = len(seed)
    iterations = 0
    while size < length:
        size = size + iterations
        idx_to_iterations[iterations] = size
        iterations += 1
    return iterations

# To optimize: 
# - use search instead of traversal
# - or even some maths?
def idx_is_in_iterations(idx):
    for iterations, size in idx_to_iterations.items():
        if size >= idx:
            return iterations
    return None

def idx_to_iteration_and_offset(idx):
    iteration = idx_is_in_iterations(idx+1)
    offset = idx - idx_to_iterations[iteration-1]
    return iteration, offset

def idx_to_lastidx(idx):
    iteration, offset = idx_to_iteration_and_offset(idx)
    last_idx = iteration + iteration - offset - 2
    return last_idx


def solve(aoc_input, part1=True, part2=True, attr=None) :
    seed = aoc_input.splitlines()[0].split(': ')[1]
    password_start = int(aoc_input.splitlines()[1].split(': ')[1])
    password_length = int(aoc_input.splitlines()[2].split(': ')[1])
    p2_offset = 100000000000000

    p1_result = gen_pw(seed, password_start, password_length)

    global idx_to_iterations
    idx_to_iterations = {}
    compute_iterations(seed, p2_offset + password_start + password_length)

    password = ''
    for idx in range(password_start + p2_offset - 1, password_start + p2_offset+ password_length - 1):
        while idx >= len(seed):
            last_idx = idx_to_lastidx(idx)
            #print(f"idx: {idx}, last_idx: {last_idx}")
            idx = last_idx
        #print(f"Final idx: {idx}. Pass char: {seed[idx]}")
        password += seed[idx]

    p2_result = password

    return p1_result, p2_result


#############
if __name__ == '__main__' :
    import sys
    import aoc
    puzzle = sys.modules[__name__]

    aoc.init(puzzle)
    aoc.run_tests(puzzle)
    aoc.run_puzzle(puzzle)
