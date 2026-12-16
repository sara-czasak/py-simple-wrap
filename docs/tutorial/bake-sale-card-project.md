# Build a Bake Sale Recipe & Price Card with Easy Converter and Easy Money

Combine **Easy Converter** and **Easy Money** to convert a baking recipe from US units to metric and print a matching early-bird price tag with sales tax.

## A small real-world example

You are sharing a brownie recipe with a friend who bakes in metric, while also pricing trays for a weekend bake sale with a 15% early-bird discount and 8% local sales tax. This script runs completely in memory and does not write any files to disk.

Install the package with `python -m pip install py-simple-wrap`, then run:

```python
from py_simple import (
    add_tax,
    calculate_discount,
    fahrenheit_to_celsius,
    fluid_oz_to_ml,
    format_money,
    lb_to_kg,
)

oven_c = fahrenheit_to_celsius(350)
milk_ml = fluid_oz_to_ml(8)
flour_kg = lb_to_kg(2)

tray_price = 24.00
member_price = calculate_discount(tray_price, 15)
final_price = add_tax(member_price, 8)

print("=== Bake Sale Metric Recipe ===")
print(f"Oven temperature: {oven_c:.1f} C")
print(f"Milk: {milk_ml:.1f} ml")
print(f"Flour: {flour_kg:.2f} kg")
print()
print("=== Tray Price Tag ===")
print(f"Base price:        {format_money(tray_price)}")
print(f"Early-bird (-15%): {format_money(member_price)}")
print(f"Total with tax:    {format_money(final_price)}")
```

Example output:

```text
=== Bake Sale Metric Recipe ===
Oven temperature: 176.7 C
Milk: 236.6 ml
Flour: 0.91 kg

=== Tray Price Tag ===
Base price:        $24.00
Early-bird (-15%): $20.40
Total with tax:    $22.03
```

## What happened?

`fahrenheit_to_celsius()` converts the `350°F` oven setting to Celsius so you do not have to remember `(f - 32) * 5 / 9`.

`fluid_oz_to_ml()` and `lb_to_kg()` convert the liquid and dry ingredients into milliliters and kilograms using consistent unit factors.

`calculate_discount()` applies the 15% early-bird discount to the `$24.00` tray price, and `add_tax()` adds 8% tax on top of the discounted subtotal.

`format_money()` formats each amount to two decimal places with a currency symbol so the price tag is ready to print.

## Try it yourself

Double the recipe by changing `2` pounds of flour to `4` and `8` fluid ounces of milk to `16`. You can also call `format_money(final_price, symbol="€")` to display a euro symbol on the price tag. This changes only the symbol; it does not convert the amount to euros.

## Why use these helpers?

Writing this by hand means juggling conversion constants, percentage math, and floating-point currency formatting in the same script. **Easy Converter** and **Easy Money** keep each step readable so you can see what the recipe and price tag are doing at a glance. For more examples, see [Easy Converter](easy_converter.md) and [Easy Money](easy_money.md).
