![Advent of Code](./aoc-2026.jpg)
# Advent of Code 2026
Progress and quick overview of completed puzzles  
_Run `python3 2026.py readme` to refresh this file._  

Run `python3 2026.py all stat` to run the puzzles and print the below statistics.

## Notes
- Inputs in `input/<day>.txt` and stats are kept in `2026_stat.json` by the framework
- Day 07 uses Z3 solver
- Animated solutions: XXX `2026_xx_anim.py`, ... (none yet)
- The animations use pygame  

Install dependencies if necessary  
  ```
  python -m venv .venv   
  source .venv/bin/activate
  pip install -r requirements.txt
  ```

## Puzzle statistics

       Advent of Code 2026                               Tests [run time]  Puzzle [Difficulty, work time, run time]      lessons learned
       ---------------------------------------------------------------------------------------------------------------------------------------
       2026-01 Day 1: Dusty Shed - Elvelist counting                     0.001s   D1  0:07    0.000s   List Counter & reduce
       2026-02 Day 2: Fulminating Farmland - Robowalk optimization       0.000s   D1  0:20    0.000s   Index, sort with custom order
       2026-03 Day 03: Foggy Forest - rotated squares                    0.001s   D2  0:40    0.412s   Thinking in rotations
       2026-04 Day 04: Perilous Pier - barcode pattern creation          0.000s   D2  0:45    0.054s   spaced thinking?
       2026-05 Day 05: Rhythmic Factory - mash these buttons!            0.007s   D2  1:00    0.022s   lambda closures!
       2026-06 Day 06: Obscured Airfield - puzzle-fill the numbers       0.000s   D2  1:00    0.008s   sometimes tedious works
       2026-07 Day 07: Lava Flows - follow the instructions              0.017s   D3  3:00    0.102s   Resorting to solver sucks, but is also cool?
       2026-08 Day 08: Word Pass - looong password algorithm             0.000s   D3  2:30    0.000s   Backwards works. Off by what? Math beats table lookups
       2026-09 Day 09: Peaceful Parlor - Fix this PCB labyrinth!         0.002s   D3  4:00    0.554s   Closed loop detection can be too much
       2026-10 Day 10: Icy Expanse - Parallel Robot Walk                 0.075s   D3  3:00  161.185s   BFS & A* ... with not easy node management
       2026-11 Day 11: Sprawling Warehouse - reverse programs            0.000s   D3  5:00    0.233s   Ranges. F"*çing Ranges again!
       2026-12 Day 12: Unfathomable Workshop - TRULY large labyrinth     0.001s   D3  5:00    0.325s   Dijkstra strange constraints and stranger thinking
       ---------------------------------------------------------------------------------------------------------------------------------------
       Advent of Code 2026 Total:   work 26h22m,   runtime 161 seconds
