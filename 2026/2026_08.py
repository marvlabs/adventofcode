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
def extend_secret(seed, length):
    extended = seed
    index = 0
    while len(extended) < length:
        index += 1
        extended += extended[index+index-2:index-2 if index-2>=0 else None:-1]
    return extended
###

### Ha ha, there were none to find.
# def cycle_detect(seed, length):
#     extended = extend(seed, length)
#     for c in list(seed):
#         positions = [i for i, x in enumerate(extended) if c == x]
#         print (f"Char diff {c}: { [positions[i+1]-positions[i] for i in range(len(positions)-1)]}", )
###

### P2 Backward: where does the needed character at index x come from in the previous iteration?

# Use a table to store the extended size for each iteration for lookups, index is iteration.
# (Will be large - could probably be computed somehow)
size_for_iteration = []
def compute_iteration_table(seed, length):
    size = len(seed)
    iterations = 0
    while size < length:
        size = size + iterations
        size_for_iteration.append(size)
        iterations += 1
    return iterations

# Which extension iteration contains the given index
# To optimize: 
# - use list instead of dict: DONE. 
#   Not faster, but less memory. (dict was wrong without key ordering lookup, pure implementation luck that it worked...)
# - use search instead of traversal: 
#   DONE. Binary search is 8x faster
# - or even some maths instead of the lookup table?
def idx_is_in_iterations(idx):
    left = 0
    right = len(size_for_iteration) - 1

    while left <= right:
        mid = (left + right) // 2
        if size_for_iteration[mid] >= idx:
            if mid == 0 or size_for_iteration[mid-1] < idx:
                return mid
            right = mid - 1
        else:
            left = mid + 1
    return None

# Given an index, return the iteration and offset within that iteration.
def idx_to_iteration_and_offset(idx):
    iteration = idx_is_in_iterations(idx+1)
    offset = idx - size_for_iteration[iteration-1]
    return iteration, offset

# Given an index, back-track where the character came from in the previous iteration
def idx_to_lastidx(idx):
    iteration, offset = idx_to_iteration_and_offset(idx)
    last_idx = iteration + iteration - offset - 2
    return last_idx

###
# P1: forward PW generation
# P2: backward index following until reaching the seed
def solve(aoc_input, part1=True, part2=True, attr=None) :
    input = aoc_input.splitlines()
    seed            = input[0].split(': ')[1]
    password_start  = int(input[1].split(': ')[1])
    password_length = int(input[2].split(': ')[1])
    p2_offset       = 100000000000000

    # Part 1: generate password using forward method
    p1_result = extend_secret(seed, password_start+password_length)[password_start-1:password_start+password_length-1]

    # Part 2: compute password using backward method
    global size_for_iteration
    size_for_iteration = []
    compute_iteration_table(seed, p2_offset + password_start + password_length)

    p2_result = ''
    for idx in range(password_start + p2_offset - 1, password_start + p2_offset + password_length - 1):
        # Backtrack the needed character to the seed they came from
        while idx >= len(seed):
            last_idx = idx_to_lastidx(idx)
            #print(f"idx: {idx}, last_idx: {last_idx}")
            idx = last_idx
        #print(f"Final idx: {idx}. Pass char: {seed[idx]}")
        p2_result += seed[idx]

    return p1_result, p2_result


#############
if __name__ == '__main__' :
    import sys
    import aoc
    puzzle = sys.modules[__name__]

    aoc.init(puzzle)
    aoc.run_tests(puzzle)
    aoc.run_puzzle(puzzle)
