#!python3
'''AoC 2026 Day 05'''
import re
#############
CONFIG = {
    'year'          :   '2026',
    'day'           :   '05',
    'url'           :   'https://adventofcode.com/2026/day/05',
    'name'          :   "Day 05: Rhythmic Factory - mash these buttons!",
    'difficulty'    :   'D2',
    'learned'       :   'lambda closures!',
    't_used'        :   '60',
    'result_p1'     :   25836,
    'result_p2'     :   38417765,
}
#############
TESTS = [
 {
        'name'  : 'test-1',
        'input' : '[9] [*9] [/2] [1->9] [oct] [bksp]',
        'p1' : 4268,
        'p2' : 35332647,
},
]
#################

## [A]: When pressed, appends A to the displayed value. (If the displayed value was 0, it is replaced with A instead.) So, if the screen currently shows 0, pushing [3] once would change the value to 3, and pushing it a second time would change the value to 33.
def number(value, A):
    v = 10*value + A
    return v if v < 10000 else value
## [*A]: When pressed, multiplies the displayed value by A. If the screen currently shows 0, pushing [*11] once would leave the value as 0; if the screen currently shows 123, pushing [*11] would change the value to 1353.
def multiply(value, A):
    v = value * A
    return v if v < 10000 else value
## [/A]: When pressed, divides the displayed value by A, rounded down. If the screen currently shows 118, pushing [/7] would change the value to 16; pushing [/7] again would change the value to 2.
def divide(value, A):
    v = value // A
    return v if v < 10000 else value
## [A->B]: When pressed, replaces all instances of A in the displayed value with B. If the screen currently shows 101, pushing [1->8] would change the value to 808. If the screen currently shows 0, pushing [0->8] would change the value to 8.
def replace(value, A, B):
    v = int(str(value).replace(A, B))
    return v if v < 10000 else value
## [oct]: When pressed, replaces the displayed value with the digits of its octal representation. If the screen currently shows 123, pushing [oct] would change the value to 173; pushing [oct] a second time would change the value to 255.
def octal(value):
    v = int(oct(value)[2:])
    return v if v < 10000 else value
## [bksp]: When pressed, removes the rightmost digit of the displayed value. (If the displayed value only had one digit, the value becomes 0 instead.) If the screen currently shows 26, pushing [bksp] would change the value to 2; pushing [bksp] a second time would change the value to 0, and pushing [bksp] again would leave the value as 0.
def backspace(value):
    return value // 10 if value >= 10 else 0


def parse_buttons(input_str):
    buttons = []

    for s in input_str.split(" "):
        #cmd = s[1:-1]
        match  list(s[1:-1]):
            case A,     : buttons.append(lambda value, n=int(A): number(value, n))
            case '*',A  : buttons.append(lambda value, n=int(A): multiply(value, n))
            case '/',A  : buttons.append(lambda value, n=int(A): divide(value, n))
            case 'b',*_ : buttons.append(lambda value          : backspace(value))
            case 'o',*_ : buttons.append(lambda value          : octal(value))
            case A,*_,B : buttons.append(lambda value, A=A, B=B: replace(value, A, B))
            case _:
                print(f"Unknown button: {s}")
                exit(1)

    return buttons


# Press each button once for all input values, return the set of resulting values
def press_next(buttons, value_list):
    results = set()
    for value in value_list:
        for button in buttons:
            results.add(button(value))
    return results


def solve(aoc_input, part1=True, part2=True, attr=None) :
    buttons = parse_buttons(aoc_input.strip())
    all_values = set([0])

    # Press all buttons and record the resulting values until no new values are generated anymore.
    # Save the result after three presses for p1.
    values_to_test = all_values
    iteration = 0

    while values_to_test:
        resulting_values = press_next(buttons, values_to_test)
        values_to_test = [v for v in resulting_values if v not in all_values]
        all_values.update(values_to_test)

        iteration += 1
        if iteration == 3:
            p1_result = sum(all_values)

    p2_result = sum(all_values)

    #print (f"Pressed max {iteration} buttons for {len(all_values)} resulting values")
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
# All combinations pressed at most three times, not very efficient but worked for p1.
# But the p2 solution is much better and also works for p1.
# def three_press(buttons):
#     # make all possible three-button combinations in any order
#     from itertools import product
#     three_button_combinations = list(product(buttons, repeat=3))
#     three_button_combinations.extend(list(product(buttons, repeat=2)))
#     three_button_combinations.extend(list(product(buttons, repeat=1)))
#
#     # now press them all with input 0 and add to a unique set
#     results = set()
#     for combo in three_button_combinations:
#         value = 0
#         for button in combo:
#             value = button(value)
#         results.add(value)
#
#     #print(sorted(results))
#     return list(results)
#############