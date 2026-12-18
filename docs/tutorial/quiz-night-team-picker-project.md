# Build a Quiz Night Team Picker with Easy Random and Easy CSV

Combine `easy_random` and `easy_csv` to shuffle a group of friends into random teams, pick team captains, save the roster to a CSV file, and look up who belongs to each team.

## A small real-world example

Imagine you are hosting a weekend trivia night for eight friends. Instead of manually splitting names on paper, this script shuffles the players, picks two captains, writes the final roster to a CSV file inside a `TemporaryDirectory` (so no stray files are left behind), and then filters the saved CSV by team name.

Install the package first:

```bash
python -m pip install py-simple-wrap
```

Now run the script:

```python
from pathlib import Path
from tempfile import TemporaryDirectory

from py_simple import easy_csv, easy_random

players = ["Aarav", "Diya", "Kabir", "Meera", "Rohan", "Sana", "Vikram", "Zoya"]

shuffled = easy_random.shuffle_list(players)
captains = easy_random.pick_random_items(shuffled, 2)
tiebreaker_roll = easy_random.roll_dice(20)

roster = []
for index, name in enumerate(shuffled):
    team = "Team Alpha" if index % 2 == 0 else "Team Beta"
    role = "Captain" if name in captains else "Player"
    roster.append({"name": name, "team": team, "role": role})

with TemporaryDirectory() as tmpdir:
    csv_path = str(Path(tmpdir) / "quiz_roster.csv")
    easy_csv.write_csv_from_list(csv_path, roster, headers=["name", "team", "role"])

    total_players = easy_csv.count_csv_rows(csv_path)
    alpha_team = easy_csv.filter_csv_rows(csv_path, "team", "Team Alpha")
    beta_team = easy_csv.filter_csv_rows(csv_path, "team", "Team Beta")

    print(f"Total players saved: {total_players}")
    print(f"Tiebreaker d20 roll: {tiebreaker_roll}")
    print("Team Alpha:", [row["name"] for row in alpha_team])
    print("Team Beta:", [row["name"] for row in beta_team])
    print("Captains:", captains)
```

Example output (names and numbers vary on each run):

```text
Total players saved: 8
Tiebreaker d20 roll: 14
Team Alpha: ['Meera', 'Kabir', 'Zoya', 'Aarav']
Team Beta: ['Rohan', 'Sana', 'Diya', 'Vikram']
Captains: ['Meera', 'Diya']
```

## What happened?

`easy_random.shuffle_list(players)` returns a new shuffled copy of the player list without mutating the original order.

`easy_random.pick_random_items(shuffled, 2)` selects two distinct captains from the shuffled list, and `easy_random.roll_dice(20)` gives you a quick 20-sided die roll to break ties between teams.

`easy_csv.write_csv_from_list(csv_path, roster, headers=["name", "team", "role"])` saves the list of dictionaries to a CSV file with explicit column headers.

`easy_csv.count_csv_rows(csv_path)` counts the data rows (excluding the header by default), and `easy_csv.filter_csv_rows(csv_path, "team", "Team Alpha")` reads back only the rows matching a specific team.

## Try it yourself

- Replace `players` with your own group and split them into three teams using `index % 3`.
- Use `easy_csv.append_row_to_csv(csv_path, {"name": "Neha", "team": "Team Alpha", "role": "Player"})` to add a latecomer after saving the roster.
- Try `easy_random.random_choice_weighted(...)` if you want to give returning champions a custom chance at picking the first category.

## Why use these helpers?

With the Python standard library alone, writing, counting, and filtering CSV records takes repeated `open()`, `csv.DictWriter`, and `csv.DictReader` boilerplate, while sampling unique captains and keeping a non-mutating shuffle means managing `random.shuffle` copies and `random.sample` manually. Combining `easy_random` and `easy_csv` keeps the entire script short, readable, and easy for beginners to customize.
