# Build a Pocket Planet Atlas with Easy Random and Easy Text

Combine **Easy Random** and **Easy Text** to invent a tiny atlas of fictional planets. Each entry gets a name and a moon count.

## A small real-world example

Imagine making a handout for a space-themed drawing club. Generate three planet entries, then use them as drawing prompts. This script only prints to the terminal and needs no extra files.

Install the package:

```bash
python -m pip install py-simple-wrap
```

Save this as `planet_atlas.py`:

```python
import random

from py_simple import capitalize_title, pick_random_item, pluralize, random_int

# Repeat the same fictional discoveries for this demonstration.
random.seed(1)

adjectives = ["amber", "silver", "mossy"]
nouns = ["comet", "garden", "harbor"]

print("Pocket Planet Atlas")
for number in range(1, 4):
    name = capitalize_title(
        f"{pick_random_item(adjectives)} {pick_random_item(nouns)}"
    )
    moons = random_int(1, 4)
    print(f"{number}. {name} — {moons} {pluralize('moon', moons)}")
```

Run it from your terminal:

```bash
python planet_atlas.py
```

Example output:

```text
Pocket Planet Atlas
1. Amber Harbor — 1 moon
2. Silver Comet — 4 moons
3. Silver Garden — 4 moons
```

## What happened?

`pick_random_item()` selects one word from each list. The two words become a planet name. A word can be picked again on a later turn.

`capitalize_title()` capitalizes the words in the name so each entry looks like a title.

`random_int(1, 4)` picks a whole number from 1 through 4, including both ends. Here it decides how many moons the planet has.

`pluralize("moon", moons)` returns `moon` for one and `moons` for the other counts in this example.

The standard library's `random.seed(1)` makes this demonstration repeatable. The loop runs three times, and `range(1, 4)` supplies the entry numbers 1, 2, and 3.

## Try it yourself

Remove `random.seed(1)` to generate a fresh set of entries on each run. Add a few words to either list or change the range of moon counts. Names can repeat, which might inspire a family of related planets.

## Why use these helpers?

Python's standard library can choose words and numbers with `random.choice()` and `random.randint()`. The helpers give those steps readable names alongside the text formatting and plural handling, so the loop stays focused on building the atlas.

For more examples, see [Easy Random](easy_random.md) and [Easy Text](easy_text.md).
