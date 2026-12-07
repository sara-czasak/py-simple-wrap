# Build a Treasure Map Clue Finder with Easy CSV and Easy Math

Combine **Easy CSV** and **Easy Math** to find the closest clue on a
treasure map.

## A small real-world example

You're setting up a treasure hunt and have marked three hiding spots on
a grid. Your team starts at `(0, 0)`. Which clue is closest in a straight
line? This script reads your map from a CSV file and prints the answer.
Both the starting point and each clue must use whole numbers from
**−100 to 100** on each axis, including both ends. Write coordinates as
integers such as `-2` and `100`, without decimals or scientific notation.

Install the package with `python -m pip install py-simple-wrap`.
Save this as `clues.csv`. Each row contains a clue name and its `x` and
`y` coordinates in grid squares.

```csv
clue,x,y
Old Oak,3,4
Stone Bridge,-2,0
Lookout Tower,0,7
```

Save this as `treasure_map.py` in the same folder and run
`python treasure_map.py`.

```python
from csv import Error as CSVError
from pathlib import Path

from py_simple import distance_between_points, read_csv_to_list


def grid_coordinate(value, label):
    """Read a whole-number coordinate within the map's bounds."""
    message = f"{label} must be a whole number from -100 to 100."
    try:
        coordinate = int(str(value))
    except ValueError:
        raise ValueError(message) from None
    if not -100 <= coordinate <= 100:
        raise ValueError(message)
    return coordinate


def find_closest_clue(csv_path, start_x, start_y):
    """Return the name and distance of the closest clue on the map."""
    start_x = grid_coordinate(start_x, "Starting x")
    start_y = grid_coordinate(start_y, "Starting y")
    header, *rows = read_csv_to_list(str(csv_path), return_dict=False)
    if header != ["clue", "x", "y"]:
        raise ValueError("The first row must be clue,x,y.")

    clues = []
    for row in rows:
        if not row:
            continue
        name, x, y = row
        name = name.strip()
        if not name:
            raise ValueError("Each clue needs a name.")
        x = grid_coordinate(x, f"{name} x")
        y = grid_coordinate(y, f"{name} y")
        distance = distance_between_points(start_x, start_y, x, y)
        clues.append((name, distance))

    if not clues:
        raise ValueError("Add at least one clue to clues.csv.")

    return min(clues, key=lambda clue: clue[1])


map_path = Path(__file__).with_name("clues.csv")
try:
    name, distance = find_closest_clue(map_path, start_x=0, start_y=0)
except (OSError, ValueError, CSVError) as error:
    raise SystemExit(f"Could not read the treasure map: {error}") from None

print(f"Closest clue: {name} ({distance:.2f} grid units away)")
```

Example output:

```text
Closest clue: Stone Bridge (2.00 grid units away)
```

## What happened?

`read_csv_to_list()` reads the map as rows. With `return_dict=False`, the
header stays in the list, so we can check the column order before reading
the clues. `grid_coordinate()` converts the CSV text to integers and
checks that each coordinate is on the grid. It checks the starting point the
same way. An unsupported value stops the script with a message naming the
clue or starting point and the axis to fix.

`distance_between_points()` measures the straight-line distance from the
starting point to each clue. We save each clue's name and distance as a
pair. `min()` compares the second item in each pair, the distance. If two
clues are equally close, it picks the one listed first in the CSV.

## Try it yourself

Change the starting point to `(3, 4)` and run the script again. Which clue
is already at your feet? Then add another clue at the same coordinates
and swap the order of those two rows to see how ties work.

## Why use these helpers?

With Python's standard library, you'd set up a CSV reader and subtract
each pair of coordinates before calling `math.hypot()`. These helpers
let you focus on the map and what to do with the distances. See
[Easy CSV](easy_csv.md) and [Easy Math](easy_math.md) for more examples.
