"""
Day 6: Obscured Airfield
https://adventofcode.com/2026/day/6
"""

from collections import defaultdict
import math

from aoc import Test, example  # noqa: F401

# Test(input, expected, **params). expected=None just shows what you got.
# params are passed to part1/part2 for that test only, e.g. Test("exampleinput", 22, size=7)
# Prefer not to commit AoC's text? Use example("day06") -> inputs/2026/examples/day06.txt
TESTS_1 = [
    Test(example("day06"), 6),
]
TESTS_2 = [
    Test(example("day06"), "12,22", spec="1:11,20|2:10,22|3:12,20", target="7"),
]

# Once AoC accepts an answer, record it here: it earns the star in the table
# and catches regressions if you refactor later.
ANSWER_1 = 700
ANSWER_2 = '34,50'


def parse(data: str):
    merp:dict[str, set[str]] = defaultdict(set)
    for line in data.splitlines():
        node, vals = line.split('-')
        for v in vals.split(','):
            merp[node].add(v)
            merp[v].add(node)
    return merp


def part1(data: dict[str, set[str]]):
    outer:set[str] = set()
    inner:set[str] = set()

    # Step 1: establish the outer layer
    for node, vals in data.items():
        if len(vals) < 4:
            outer.add(node)

    # Step 2: iteratively find layers moving toward the centre
    foundit = False
    while not foundit:
        for node, vals in data.items():
            if node in outer:
                continue
            if any(v in outer for v in vals):
                inner.add(node)
        if len(inner) == 1:
            foundit = True
        else:
            outer.update(inner)
            inner.clear()

    return inner.pop()


def part2(data: dict[str, set[str]], spec:str = "1:47,30|2:29,59|3:56,35", target:str = "2026"):
    
    # Step 1: sort nodes into layers (0=corners, 1=outer, etc)
    layers:list[set[str]] = []
    alldone = False
    connections = 1
    unplaced:set[str] = set(data.keys())
    while not alldone:
        thislayer:set[str] = set()
        connections = min(connections + 1, 4)
        for node, vals in data.items():
            if node in unplaced and len(vals) == connections and (connections < 4 or any(v in layers[-1] for v in vals)):
                thislayer.add(node)
                unplaced.remove(node)
        layers.append(thislayer)
        if len(thislayer) == 1:
            alldone = True
                
    # Step 2: pick a corner and build the grid from there
    gridsize = int(math.sqrt(len(data))) # We are told the grid is square, so this safe
    grid:list[list[str]] = [["." for _ in range(int(gridsize))] for _ in range(int(gridsize))]
    coord_map:dict[str, tuple[int,int]] = {}

    # 2.1: pick the first corner at (0,0)
    first_corner = layers[0].pop()
    coord_map[first_corner] = (0,0)
    grid[0][0] = first_corner
    
    # 2.2: start finding edge pieces that connect, and fill across the top
    for i in range(1, gridsize-1):
        for connected in data[grid[0][i-1]]:
            if connected in layers[1] and connected not in coord_map:
                grid[0][i] = connected
                coord_map[connected] = (0,i)
                break

    # 2.3: top right corner
    for node in layers[0]:
        if node in data[grid[0][gridsize-2]] and node not in coord_map:
            grid[0][gridsize-1] = node
            coord_map[node] = (0, gridsize-1)
            break

    
    # 2.4: fill down the both sides
    for i in range(1, gridsize-1):
        for connected in data[grid[i-1][0]]:
            if connected in layers[1] and connected not in coord_map:
                grid[i][0] = connected
                coord_map[connected] = (i,0)
                break        
        for connected in data[grid[i-1][gridsize-1]]:
            if connected in layers[1] and connected not in coord_map:
                grid[i][gridsize-1] = connected
                coord_map[connected] = (i, gridsize-1)
                break

    # 2.5: bottom left corner
    for node in layers[0]:
        if not node in coord_map and node in data[grid[gridsize-2][0]]:
            grid[gridsize-1][0] = node
            coord_map[node] = (gridsize-1, 0)
            break

    # 2.6: bottom right corner
    for node in layers[0]:
        if not node in coord_map and node in data[grid[gridsize-2][gridsize-1]]:
            grid[gridsize-1][gridsize-1] = node
            coord_map[node] = (gridsize-1, gridsize-1)
            break

    # 2.7: bottom row
    for i in range(1, gridsize-1):
        for connected in data[grid[gridsize-1][i-1]]:
            if connected in layers[1] and connected not in coord_map:
                grid[gridsize-1][i] = connected
                coord_map[connected] = (gridsize-1, i)
                break

    # 2.8: iteratively fill layers from the outside in
    for l in range(2,len(layers)):
        for node in layers[l]:
            for connected in data[node]:
                if connected in coord_map and connected in layers[l-1] and node not in coord_map:
                    con_r, con_c = coord_map[connected]
                    my_r, my_c = -1, -1
                    if con_r == l-2: # Top row
                        my_r, my_c = l-1, con_c 
                    elif con_r == gridsize - (l-1): # Bottom row
                        my_r, my_c = gridsize - l, con_c 
                    elif con_c == l-2: # Left col
                        my_r, my_c = con_r, l-1
                    elif con_c == gridsize - (l-1): # Right col
                        my_r, my_c = con_r, gridsize - l
                    else:
                        assert False
                    grid[my_r][my_c] = node
                    coord_map[node] = (my_r, my_c)
                    break

    # Step 3: try all combinations of flips and rotations until all three specified positions are correct
    # There are 8 possible combinations...
    transforms = [(1,0,0,1), 
                  (1,0,0,-1),
                  (-1,0,0,1), 
                  (-1,0,0,-1),
                  (0,1,1,0), 
                  (0,1,-1,0),
                  (0,-1,1,0), 
                  (0,-1,-1,0) 
                  ]

    # 3.1 Test each transform against the provided constraints
    # Constraints specified as spec = "nodeA:r,c|nodeB:r,c|..."
    constraints:list[tuple[str, int, int]] = []
    for s in spec.split('|'):
        [node, coords] = s.split(':')
        [r,c] = coords.split(',')
        constraints.append((node, int(r), int(c)))
    (anchornode, arow, acol) = constraints.pop()
    (offset_r, offset_c) = coord_map[anchornode]
    
    for t in transforms:
        success = True
        for (node, crow, ccol) in constraints:
            (my_r, my_c) = coord_map[node]
            new_r = arow + t[0]*(my_r - offset_r) + t[1]*(my_c - offset_c)
            new_c = acol + t[2]*(my_r - offset_r) + t[3]*(my_c - offset_c)
            if not (crow == new_r and ccol ==new_c):
                success = False
                break
        if success:
            (tr, tc) = coord_map[target]
            new_r = arow + t[0]*(tr - offset_r) + t[1]*(tc - offset_c)
            new_c = acol + t[2]*(tr - offset_r) + t[3]*(tc - offset_c)
            return f'{new_r},{new_c}' 


