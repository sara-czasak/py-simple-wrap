# Build a Dungeon Loot Roller with Easy Random and Easy Terminal

Combine **Easy Random** and **Easy Terminal** to roll weighted treasure chests, generate gold drops, and display the haul in a clean terminal table and summary panel.

## A small real-world example

This script is great for tabletop RPG sessions, text-based games, or quick loot-table prototypes where you want weighted drop rates and readable terminal output without boilerplate.

Install the package with `python -m pip install py-simple-wrap`, then run:

```python
import random
from py_simple import (
    pick_random_item,
    print_panel,
    print_rule,
    print_table,
    random_choice_weighted,
    roll_dice,
)

random.seed(42)

rarities = ["Common", "Rare", "Epic", "Legendary"]
weights = [0.55, 0.28, 0.13, 0.04]
items_by_rarity = {
    "Common": ["Iron Dagger", "Healing Herb", "Torch"],
    "Rare": ["Silver Compass", "Runed Buckler", "Frost Vial"],
    "Epic": ["Stormblade", "Shadow Cloak", "Phoenix Feather"],
    "Legendary": ["Crown of Dawn", "Starforged Staff"],
}

chests = []
for idx in range(1, 5):
    rarity = random_choice_weighted(rarities, weights)
    item = pick_random_item(items_by_rarity[rarity])
    gold = roll_dice(20) * 5
    chests.append((f"Chest #{idx}", rarity, item, f"{gold} gp"))

print_rule("Dungeon Loot Summary")
print_table({
    "Chest": [c[0] for c in chests],
    "Rarity": [c[1] for c in chests],
    "Item": [c[2] for c in chests],
    "Gold": [c[3] for c in chests],
})
print_panel(f"Best haul: {chests[0][2]} ({chests[0][1]}) + {chests[0][3]}", title="Party Stash")
```

Example output:

```text
──────────────────────────── Dungeon Loot Summary ─────────────────────────────
┌──────────┬────────┬────────────────┬───────┐
│ Chest    │ Rarity │ Item           │ Gold  │
├──────────┼────────┼────────────────┼───────┤
│ Chest #1 │ Rare   │ Silver Compass │ 45 gp │
│ Chest #2 │ Common │ Iron Dagger    │ 20 gp │
│ Chest #3 │ Rare   │ Frost Vial     │ 15 gp │
│ Chest #4 │ Rare   │ Silver Compass │ 5 gp  │
└──────────┴────────┴────────────────┴───────┘
┌──────────────────────────────── Party Stash ────────────────────────────────┐
│ Best haul: Silver Compass (Rare) + 45 gp                                    │
└─────────────────────────────────────────────────────────────────────────────┘
```

## What happened?

`random_choice_weighted` from **Easy Random** picks a chest rarity according to the probability weights, `pick_random_item` selects an item from that rarity tier, and `roll_dice(20)` rolls a d20 to determine the bonus gold. Setting `random.seed(42)` makes the sample run reproducible; remove that line for fresh random rolls on every run.

`print_rule`, `print_table`, and `print_panel` from **Easy Terminal** format the results with a section divider, a bordered table of all four chests, and a highlighted summary panel.

## Try it yourself

Remove `random.seed(42)` for true randomness, add a `"Mythic"` tier with a `0.01` weight, or change the loop range to open 10 chests at once.

## Why use these helpers?

With the standard library alone, you would need to unwrap single-element lists from `random.choices`, wire up `random.randint` for dice, and hand-align ASCII table borders and padding. Combining **Easy Random** and **Easy Terminal** keeps the loot logic and terminal presentation short and expressive.

Learn more in the [Easy Random](easy_random.md) and [Easy Terminal](easy_terminal.md) tutorials.
