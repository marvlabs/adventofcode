#!python3
'''AoC 2026 Day 07'''
import z3
#############
CONFIG = {
   'year'          :   '2026',
   'day'           :   '07',
   'url'           :   'https://adventofcode.com/2026/day/07',
   'name'          :   "Day 07: Lava Flows - follow the instructions",
   'difficulty'    :   'D3',
   'learned'       :   'Resorting to solver sucks, but is also cool?',
   't_used'        :   '180',
   'result_p1'     :   '11331,11094',
   'result_p2'     :   '19932,13975',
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
       'p1' : '10185,13797', #(10185, 13797)
       'p2' : None,
},
]
#################
# First approach: build instruction list and apply iteratively to find all possibles. Works for p1
# P2... not so much. Checked input data and
# - extended instruction set with reverse relations for relative and between types
# - tried to add equal type instructions for additional constraints
# Not good enough.
# Ultimately resorted to using Z3 solver for part 2, pouring in all orinal instructions as constraints.
# This immediately spits out p2


# Create all instructions into a list
# Also create 'reverse' instructions for relative and between types
def parse_instructions(aoc_input):
   instructions = []
   all_names = set()

   for line in aoc_input.splitlines():
       match line.split():
           case [name, 'is', 'at', xy]:
               x, y = map(int, xy.split(','))
               instructions.append({ 'id': name, 'type': 'at', 'loc': (x, y)})
               all_names.add(name)

           case [name, 'is', d, 'from', ref]:
               dx, dy = map(int, d.split(','))
               instructions.append({ 'id': name, 'type': 'relative', 'dx': dx, 'dy': dy, 'ref': ref })
               # These reverse instructions helped some, but not enough for part 2
               #instructions.append({ 'id': ref,  'type': 'relative', 'dx': -dx, 'dy': -dy, 'ref': name })
               all_names.add(name)
               all_names.add(ref)

           case [name, 'is', 'between', a, 'and', b]:
               instructions.append({ 'id': name, 'type': 'between', 'ref1': a, 'ref2': b })
               # These reverse instructions helped some, but not enough for part 2
               #instructions.append({ 'id': b,    'type': 'away',    'ref1': a, 'ref2': name })
               #instructions.append({ 'id': a,    'type': 'away',    'ref1': b, 'ref2': name })
               all_names.add(name)
               all_names.add(a)
               all_names.add(b)

           case _:
               raise ValueError(f"Unrecognized line format: {line}")
   
   return instructions, all_names


# Run all instructions and locate what we can.
# Call this function iteratively until no more locations can be found
def check_all_instructions(locations, instructions):
   found = []
   for instr in instructions:

       name = instr['id']
       loc = None

       if instr['type'] == 'at':
           loc = instr['loc']

       elif instr['type'] == 'relative':
           ref = instr['ref']
           if ref in locations:
               loc = (locations[ref][0] + instr['dx'], locations[ref][1] + instr['dy'])

       elif instr['type'] == 'between':
           ref1 = instr['ref1']
           ref2 = instr['ref2']
           if (ref1 in locations) and (ref2 in locations):
               loc = ((locations[ref1][0] + locations[ref2][0]) // 2,
                      (locations[ref1][1] + locations[ref2][1]) // 2)

       elif instr['type'] == 'away':
           ref1 = instr['ref1']
           ref2 = instr['ref2']
           if (ref1 in locations) and (ref2 in locations):
               loc = (locations[ref2][0] + (locations[ref2][0] - locations[ref1][0]),
                      locations[ref2][1] + (locations[ref2][1] - locations[ref1][1]))

       elif instr['type'] == 'equal':
           ref = instr['ref']
           if ref in locations:
               loc = locations[ref]

       else:
           raise ValueError(f"Unrecognized instruction type: {instr['type']}")

       if loc:
           if name not in locations:
               locations[name] = loc
               found.append(name)
           else:
               if locations[name] != loc:
                   raise ValueError(f"Conflicting location for {name}: {locations[name]} vs {loc}")
               #print(f"Location for {name} CONFIRMED: {locations[name]}")
   return found


# Check whether some points have to be equal based on the instructions
# This could help find more locations
def find_equal_instructions(instructions):
   equal_points = []
   for instr in instructions:
       name = instr['id']
       for check in instructions:
           if check['id'] == name: continue
           elif instr['type'] == 'relative' and check['type'] == 'relative' and instr['ref'] == check['ref'] and instr['dx'] == check['dx'] and instr['dy'] == check['dy']:
               equal_points.append((name, check['id']))
           elif instr['type'] == 'between' and check['type'] == 'between' and instr['ref1'] == check['ref1'] and instr['ref2'] == check['ref2']:
               equal_points.append((name, check['id']))
           elif instr['type'] == 'away' and check['type'] == 'away' and instr['ref1'] == check['ref1'] and instr['ref2'] == check['ref2']:
               equal_points.append((name, check['id']))
   return equal_points


#############
# Part 2: resorting to Z3 solver after trying all else that came to mind. Not really satisfying...

# Z3 Real-helper
def xv(name): return z3.Real(f'X_{name}')
def yv(name): return z3.Real(f'Y_{name}')

# Create solver equations from the instruction list
def generate_solver(instructions):
    S = z3.Solver()
    for instr in instructions:
        name = instr['id']
        if instr['type'] == 'at':
            x, y = instr['loc']
            S.add(xv(name) == x)
            S.add(yv(name) == y)
        elif instr['type'] == 'relative':
            ref = instr['ref']
            dx = instr['dx']
            dy = instr['dy']
            S.add(xv(name) == xv(ref) + dx)
            S.add(yv(name) == yv(ref) + dy)
        elif instr['type'] == 'between':
            a = instr['ref1']
            b = instr['ref2']
            S.add(xv(name) == (xv(a) + xv(b)) / 2)
            S.add(yv(name) == (yv(a) + yv(b)) / 2)
        # The 'derived' instructions would only over-specify the solution and are not necessary for the solver.
        # elif instr['type'] == 'away':
        #     ref1 = instr['ref1']
        #     ref2 = instr['ref2']
        #     S.add(xv(name) == xv(ref2) + (xv(ref2) - xv(ref1)))
        #     S.add(yv(name) == yv(ref2) + (yv(ref2) - yv(ref1)))
        # elif instr['type'] == 'equal':
        #     ref = instr['ref']
        #     S.add(xv(name) == xv(ref))
        #     S.add(yv(name) == yv(ref))
    if S.check() == z3.unsat:
        raise ValueError(f"Solver is unsatisfiable")

    return S
#############

def solve(aoc_input, part1=True, part2=True, attr=None) :
    locations = {}
    instructions, all_names = parse_instructions(aoc_input)
    S = generate_solver(instructions)

    # Create more criteria: deduce equal points from existing instructions
    # ...did help some, but not enoug...
    # equal_points = find_equal_instructions(instructions)
    # for name1, name2 in equal_points:
    #     instructions.append({'id': name2, 'type': 'equal', 'ref': name1})
    #     instructions.append({'id': name1, 'type': 'equal', 'ref': name2})

    # Iteratively check all instructions and update locations until no more can be found
    # Remove instructions for items whose locations have been found
    while found := check_all_instructions(locations, instructions):
        instructions = [instr for instr in instructions if instr['id'] not in found]
        #print(f"Found locations: {len(found)}. Remaining instructions: {len(instructions)}")
    #print(f"Final found locations: {len(locations)}, remaining locations: {len(all_names) - len(locations)}")

    # This is enough to find the shovel, but unfortunately nothing helped to pinpoint the rest of the locations containing 'X'
    p1_result = f"{locations['SHOVEL'][0]},{locations['SHOVEL'][1]}" if 'SHOVEL' in locations else None


    # Resorting to Z3 solver to find the remaining locations
    M = S.model()
    #print(f"{M[xv('SHOVEL')]},{M[yv('SHOVEL')]}")
    #print(f"{M[xv('X')]},{M[yv('X')]}")
    p2_result = f"{M[xv('X')]},{M[yv('X')]}" if part2 else None

    return p1_result, p2_result


#############
if __name__ == '__main__' :
   import sys
   import aoc
   puzzle = sys.modules[__name__]

   aoc.init(puzzle)
   aoc.run_tests(puzzle)
   aoc.run_puzzle(puzzle)
