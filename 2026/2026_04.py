#!python3
'''AoC 2026 Day 04'''
#############
CONFIG = {
    'year'          :   '2026',
    'day'           :   '04',
    'url'           :   'https://adventofcode.com/2026/day/04',
    'name'          :   "Day 04: Perilous Pier - barcode pattern creation",
    'difficulty'    :   'D2',
    'learned'       :   'spaced thinking?',
    't_used'        :   '45',
    'result_p1'     :   7960,
    'result_p2'     :   1681,
}
#############
TESTS = [
 {
        'name'  : 'test-1',
        'input' : '''rgbrgbrgbr
?rv
o??v???y
??bg?v??
??b?????
???
''',
        'p1' : 16,
        'p2' : None,
},
 {
        'name'  : 'test-2',
        'input' : '''rro??
?g
?g???
??r?????
??g?
??
yy?v?o
???v
b?g??
?y??v?or
????r?o
??
?????
?r??v?r
''',
        'p1' : None,
        'p2' : 16,
},]
#################
# Barcode colours: red (r), orange (o), yellow (y), green (g), blue (b), and violet (v)

# Builds up a pattern to create the shortest repeating sequence that matches the barcode
# Tries ever increasing lengths until a repeating pattern is found
# Goes through the barcode and checks each position against the current pattern.
# Lazy-set color in the pattern only if necessary, meaning if bacode character is not '?'. 
# Once set, it must match subsequent occurrences or a longer pattern is needed.
def pattern_length(barcode):

    for l in range(1, len(barcode)):
        pattern = [None]*l

        # We don't build the longest possible pattern - if no shorter pattern works, the full length will be returned
        for i in range(len(barcode)):
            c = barcode[i] 
            if c == '?':
                # Pattern not needed
                pass 
            elif c == pattern[i % l] :
                # Fullfilled by existing pattern
                pass 
            elif pattern[i % l] is None:
                # Pattern can still be set to match this character
                pattern[i % l] = c
            else:
                # Conflict with existing pattern, need longer pattern
                break
        else:
            # Successfully found a repeating pattern of length l
            #print(f"Barcode {barcode} : pattern {pattern} : {l}")
            return l

    # If no repeating pattern is found, the full length will be returned
    #print(f"Barcode {barcode} : full length {len(barcode)}")
    return len(barcode)



def solve(aoc_input, part1=True, part2=True, attr=None) :
    p1_result = sum(pattern_length(line) for line in aoc_input.splitlines() if line)
    p2_result = pattern_length("".join(aoc_input.splitlines()))

    return p1_result, p2_result


#############
if __name__ == '__main__' :
    import sys
    import aoc
    puzzle = sys.modules[__name__]

    aoc.init(puzzle)
    aoc.run_tests(puzzle)
    aoc.run_puzzle(puzzle)
