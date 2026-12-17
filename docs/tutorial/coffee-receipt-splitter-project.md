# Build a Coffee Receipt Splitter with Easy Money and Easy JSON

Combine **Easy Money** and **Easy JSON** to calculate tax, tip, and exact per-person shares for a group coffee order, then save and print the formatted receipt.

## A small real-world example

This script is handy for friends or teammates splitting a shared cafe tab without losing a cent to rounding drift. It writes the finished receipt into a `TemporaryDirectory`, so running it will not leave extra files behind on your disk.

Install the package with `python -m pip install py-simple-wrap`, then run:

```python
from decimal import Decimal
from pathlib import Path
from tempfile import TemporaryDirectory
from py_simple import (
    add_tax,
    calculate_tip,
    format_money,
    open_json,
    pretty_json,
    save_json_data,
    split_bill_exact,
)

subtotal = Decimal("34.50")
with_tax = add_tax(subtotal, 8.0)
tip = calculate_tip(subtotal, 15.0)
grand_total = with_tax + tip
shares = split_bill_exact(grand_total, 3)

receipt = {
    "cafe": "Bean & Byte",
    "subtotal": format_money(subtotal),
    "tax": format_money(with_tax - subtotal),
    "tip": format_money(tip),
    "total": format_money(grand_total),
    "shares": [format_money(s) for s in shares],
}

with TemporaryDirectory() as tmp:
    path = Path(tmp) / "receipt.json"
    save_json_data(str(path), receipt)
    loaded = open_json(str(path))
    print(pretty_json(loaded))
```

Example output:

```text
{
  "cafe": "Bean & Byte",
  "subtotal": "$34.50",
  "tax": "$2.76",
  "tip": "$5.18",
  "total": "$42.44",
  "shares": [
    "$14.15",
    "$14.15",
    "$14.14"
  ]
}
```

## What happened?

`add_tax` and `calculate_tip` from **Easy Money** compute the taxed amount and tip using `Decimal` arithmetic, avoiding floating-point cents drift. `split_bill_exact` divides the total across three people so the individual shares add back up to `$42.44` down to the penny (`$14.15`, `$14.15`, `$14.14`), and `format_money` turns each `Decimal` into a readable currency string.

`save_json_data`, `open_json`, and `pretty_json` from **Easy JSON** write the receipt dictionary to `receipt.json`, read it back as a Python dictionary, and format it with clean indentation for display.

## Try it yourself

Change the group size in `split_bill_exact(grand_total, 4)` or raise the tip to `20.0`, or call `calculate_discount` on the subtotal first to model a cafe loyalty coupon before tax and tip.

## Why use these helpers?

With the standard library alone, you would have to configure `decimal.Decimal` rounding contexts, manually distribute leftover cents so split shares sum back to the exact total, format currency strings by hand, and open and close files around `json.dump` and `json.load`. Combining **Easy Money** and **Easy JSON** keeps the entire workflow concise and readable.

Learn more in the [Easy Money](easy_money.md) and [Easy JSON](easy_json.md) tutorials.
