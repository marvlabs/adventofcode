#!python3
'''AoC 2026 Day 11'''
#############
CONFIG = {
    'year'          :   '2026',
    'day'           :   '11',
    'url'           :   'https://adventofcode.com/2026/day/11',
    'name'          :   "Day 11: Sprawling Warehouse - reverse programs",
    'difficulty'    :   'D3',
    'learned'       :   'Ranges. F"*çing Ranges again!',
    't_used'        :   '300',
    'result_p1'     :   13651832,
    'result_p2'     :   142616960451768,
}
#############
TESTS = [
 {
        'name'  : 'testprogram',
        'input' : '''acc = acc + 48 if acc < 460
acc = 1538 - acc
acc = 2109 - acc if acc > 1055
acc = acc + 513
acc = acc + -8 if acc > 1554
acc = 3937 - acc
acc = 4773 - acc if acc > 2385
acc = acc + 1 if acc > 2380
acc = 4765 - acc if acc < 2382
acc = acc + -1 if acc < 2384
acc = 4769 - acc if acc < 2385
acc = acc + -359
''',
        'p1' : 3545,
        'p2' : 40,
},
]
#################
# P1: straight forward simulation of the program
# P2: Could be back-propagation through inverse functions, taking every possible path. 
#     But as we have 90 or so ifs in the input... impossible.
#     Idea: Backpropagate but only keep the lowest and highest possible values for each step.
#           This gives a range of possible inputs, which then can be test-run to find all valid outcomes.
#           -> not good enough - to many values.
#           Need: range groups. Every backwards-if instructions can split existing ranges into multiple sub-ranges.
#           Keep track of those and compute the range-space for the number of possible input values.
#           -> WORKS. But sloooow at the moment, 450s. 
#      Culprit for slooownes: the range consolidation used insert / remove operations which are costly for large lists.
#      OPTIMIZED: Trust the sorted order and append ranges or merge to last entry directly if overlapping.
#      -> 200ms !
###
INPUT = 2026

# Rather elaborate:
# - Create a lambda function for each instruction
# - For P2 create a reverse function which takes a range and back-translates into possibly multiple input ranges
#   (This took me a looong time to get right, with lots of scribbling on grid paper :-)
def parse(lines):
    program = []
    reverse = []
    for line in lines:
        match line.split():
            case ['acc', '=', 'acc', '+', X]:
                program.append( lambda acc, value=int(X): acc + value )
                def reverse_func(r, value=int(X)):
                    return [(r[0]-value, r[1]-value)]
                reverse.append(reverse_func)

            case ['acc', '=', X, '-', 'acc']:
                program.append( lambda acc, value=int(X): value - acc )
                def reverse_func(r, value=int(X)):
                    return [(value - r[1], value - r[0])]
                reverse.append(reverse_func)

            case ['acc', '=', 'acc', '+', X, 'if', 'acc', '<', Y]:
                program.append( lambda acc, value=int(X), limit=int(Y): acc + value if acc < limit else acc )
                def reverse_func(r, value=int(X), limit=int(Y)):
                    ranges = set()
                    if r[1] >= limit:
                        ranges.add((max(r[0], limit), r[1]))
                    bound_1 = r[0] - value
                    bound_2 = r[1] - value
                    if min(bound_1, bound_2) < limit:
                        ranges.add((min(bound_1, bound_2), min(max(bound_1, bound_2), limit -1)))
                    return ranges
                reverse.append(reverse_func)

            case ['acc', '=', 'acc', '+', X, 'if', 'acc', '>', Y]:
                program.append( lambda acc, value=int(X), limit=int(Y): acc + value if acc > limit else acc )
                def reverse_func(r, value=int(X), limit=int(Y)):
                    ranges = set()
                    if r[0] <= limit:
                        ranges.add((r[0], min(r[1], limit)))
                    bound_1 = r[0] - value
                    bound_2 = r[1] - value
                    if (max(bound_1, bound_2) > limit):
                        ranges.add((max(min(bound_1, bound_2), limit +1), max(bound_1, bound_2)))
                    return ranges
                reverse.append(reverse_func)

            case ['acc', '=', X, '-', 'acc', 'if', 'acc', '<', Y]:
                program.append( lambda acc, value=int(X), limit=int(Y): value - acc if acc < limit else acc )
                def reverse_func(r, value=int(X), limit=int(Y)):
                    ranges = set()
                    if r[1] >= limit:
                        ranges.add((max(r[0], limit), r[1]))
                    bound_1 = value - r[0]
                    bound_2 = value - r[1]
                    if min(bound_1, bound_2) < limit:
                        ranges.add((min(bound_1, bound_2), min(max(bound_1, bound_2), limit -1) ))
                    return ranges
                reverse.append(reverse_func)

            case ['acc', '=', X, '-', 'acc', 'if', 'acc', '>', Y]:
                program.append( lambda acc, value=int(X), limit=int(Y): value - acc if acc > limit else acc )
                def reverse_func(r, value=int(X), limit=int(Y)):
                    ranges = set()
                    if r[0] <= limit:
                        ranges.add((r[0], min(r[1], limit)))
                    bound_1 = value - r[0]
                    bound_2 = value - r[1]
                    if (max(bound_1, bound_2) > limit):
                        ranges.add((max(min(bound_1, bound_2), limit +1), max(bound_1, bound_2)))
                    return ranges
                reverse.append(reverse_func)

    reverse.reverse()
    return program, reverse


def run(program, acc):
    for instruction in program:
        acc = instruction(acc)
    return acc


def merge_ranges(ranges):
    merged = []
    for r in sorted(ranges):
        if merged and r[0] <= merged[-1][1] + 1:
            merged[-1] = (merged[-1][0], max(merged[-1][1], r[1]))
        else:
            merged.append(r)
    return merged


def run_reverse(reverse, acc):
    ranges = [(acc, acc)]

    for instruction in reverse:
        new_ranges = []
        for r in ranges:
            new_ranges.extend(instruction(r))
        if len(ranges) != len(new_ranges):
            ranges = merge_ranges(new_ranges)
        else:
            ranges = new_ranges
    return ranges


def solve(aoc_input, part1=True, part2=True, attr=None) :
    program, reverse = parse(aoc_input.splitlines())
    
    p1_result = run(program, INPUT)
    
    p2_result = 0
    ranges = run_reverse(reverse, INPUT)
    for r in ranges:
        p2_result += r[1] - r[0] + 1

    return p1_result, p2_result


#############
if __name__ == '__main__' :
    import sys
    import aoc
    puzzle = sys.modules[__name__]

    aoc.init(puzzle)
    aoc.run_tests(puzzle)
    aoc.run_puzzle(puzzle)
#############

    #: assert run(program, testinput) == INPUT

    # testinput = set([412, 415, 416, 421, 422, 423, 424, 429, 430, 433, 438, 441, 442, 447, 448, 449, 450, 455, 456, 459, 460, 463, 464, 469, 470, 471, 472, 477, 478, 481, 486, 489, 490, 495, 496, 497, 498, 503, 504, 507])
    # #: assert run(program, testinput) == INPUT


# def trace_all_values(program, acc, inputs):
#     accs = list(inputs)
#     for instr in program:
#         accs = set( [ instr(acc) for acc in accs])
#         print("\t".join(map(str, sorted(accs))))


# def run(program, acc, input_lines):
#     for instr, line in zip(program, input_lines):
#         print(f"{acc} -> {line}")
#         acc = instr(acc)
#     return acc

# def run_reverse_one_range(reverse, acc, lines):
#     min_max = [acc, acc]
#     # for instr in reverse:
#     for instr, line in zip(reverse, reversed(lines)):
#             print(f"{min_max} -> {line}")
#             min_acc, max_acc = min_max
#             min_max = instr(min_acc)
#             min_max.extend(instr(max_acc))
#             min_max = [ min(min_max), max(min_max)]
#     return min_max[0], min_max[1]


# def consolidate_rules(rules) :
#     new_rules = list(rules.copy())
#     consolidated = []

#     while len(new_rules) :
#         vetted_rules = []
#         r_new = new_rules.pop()
        
#         # Test the next new rule against all already seen
#         while len(consolidated) :
#             r = consolidated.pop()

#             if r_new[0] >= r[0] and r_new[1] <= r[1] :
#                 # new rule contained in existing rule
#                 vetted_rules.append(r)
#                 r_new = None
#                 break
        
#             if r[0] >= r_new[0] and r[1] <= r_new[1] :
#                 # existing rule contained in new rule, r no longer necessary
#                 continue

#             if r_new[0] < r[0] and r_new[1] >= r[0]-1 :
#                 # New rule extends lower bounds of existing -> scratch both rules and add combined to the new rules, and re-start checking
#                 new_rules.append((r_new[0], r[1]))
#                 r_new = None
#                 break

#             if r_new[0] <= r[1]+1 and r_new[1] > r[1] :
#                 # New rule extends upper bounds of existing -> scratch both rules and add combined to the new rules, and re-start checking
#                 new_rules.append((r[0], r_new[1]))
#                 r_new = None
#                 break
            
#             vetted_rules.append(r) # the rule still holds

#         if r_new :
#             vetted_rules.append(r_new) # the new rule is ok for now

#         vetted_rules.extend(consolidated) # re-add the ones that we didn't check in this pass
#         consolidated = vetted_rules

#     return consolidated


# def consolidate_ranges(ranges):
#     consolidated = []
#     for r in sorted(ranges):
#         min_r, max_r = r
#         merged = False
#         for c in consolidated:
#             min_c, max_c = c
#             if (min_r-1 <= max_c and max_r+1 >= min_c) :#or (min_c-1 <= max_r and max_c+1 >= min_r ):
#                 consolidated.remove(c)
#                 consolidated.append((min(min_r, min_c), max(max_r, max_c)))
#                 merged = True
#                 #print(f"Merged {r} into {c} -> {(min(min_r, min_c), max(max_r, max_c))}")
#                 break
#         if not merged:
#             consolidated.append(r)
    
#     #print(f"Consolidated: {len(ranges)} -> {len(consolidated)}")
#     return consolidated

# def consolidate_ranges(ranges):
#     consolidated = []
#     for r in sorted(ranges):
#         insert_range(consolidated, r)
    
#     #print(f"Consolidated: {len(ranges)} -> {len(consolidated)}")
#     return consolidated

# def insert_range(consolidated, r):
#     min_r, max_r = r
#     merged = False
#     for c in consolidated:
#         min_c, max_c = c
#         if (min_r-1 <= max_c and max_r+1 >= min_c) :#or (min_c-1 <= max_r and max_c+1 >= min_r ):
#             consolidated.remove(c)
#             consolidated.append((min(min_r, min_c), max(max_r, max_c)))
#             merged = True
#             #print(f"Merged {r} into {c} -> {(min(min_r, min_c), max(max_r, max_c))}")
#             break
#     if not merged:
#         consolidated.append(r)
