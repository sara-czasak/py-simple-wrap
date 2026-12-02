# Testing Numeric Results

Use `pytest.approx` when a floating-point calculation can have tiny rounding
differences. Use exact equality when a money helper promises a specific
amount in cents.

## Copy a working example first

After setting up the project as described in the
[Contributing Guide](../how-to/contributing.md), save this as
`tests/test_numeric_demo.py` while practicing.

```python
from decimal import Decimal

import pytest

from py_simple import calculate_tip, mean


def test_mean_with_fractional_inputs():
    result = mean([0.1, 0.2])
    assert result == pytest.approx(0.15)


def test_mean_when_values_cancel():
    result = mean([0.1, 0.2, -0.3])
    assert result == pytest.approx(0.0, abs=1e-12)


def test_calculate_tip_rounds_to_cents():
    result = calculate_tip("33.50", 15)
    assert isinstance(result, Decimal)
    assert result == Decimal("5.03")
```

From the repository root, run:

=== "Using uv"
    ```bash
    uv run pytest tests/test_numeric_demo.py -q
    ```

=== "Using pip"
    Activate the virtual environment you created during setup, then run:

    ```bash
    python -m pytest tests/test_numeric_demo.py -q
    ```

You should see **3 passed**. For a real contribution, put your cases in the
relevant module's test file, such as `tests/test_stats.py` or
`tests/test_money.py`.

## Adapt the example to your helper

1. Replace the helper and inputs with the case you want to test.
2. Work out the expected result separately. For example, 15% of `33.50` is
   `5.025`, which `calculate_tip` rounds to `5.03`.
3. Pick the assertion that matches the helper's return value. Use
   `pytest.approx(expected)` for calculated floats with rounding error and
   `== Decimal("...")` for exact money amounts.

## Choose a tolerance for floats

Python stores floats in binary, so values such as `0.1` can only be stored
approximately. The average of `0.1` and `0.2` can differ from `0.15` by a tiny
amount. `pytest.approx` checks whether that difference is small enough.

- Start with `pytest.approx(expected)` for ordinary rounding error. It allows
  a relative difference of `1e-6` times the size of the expected value or an
  absolute difference of `1e-12`.
- Use `rel` to set an allowed difference as a fraction of the expected
  value. Use `abs` to set a fixed difference in the result's units, especially
  when the expected result is zero or close to zero. Passing `abs` alone uses
  only that absolute tolerance. When you pass both, the comparison passes
  if the difference is within either tolerance.
- Base the tolerance on the precision the helper should deliver. In the
  cancellation example, the numbers are small and their mathematical sum
  is zero. `1e-12` leaves room for floating-point rounding while still
  catching a meaningful leftover. Explain any custom tolerance you choose.

## Compare money exactly

Write `Decimal("5.03")` so Python reads the exact decimal digits from the
string. `Decimal(5.03)` carries over the tiny error already in the float.
Compare the helper's result directly so a one-cent difference fails the
test. The `isinstance` check also verifies that the helper still returns a
`Decimal`.

## Before opening your PR

Run the relevant module tests and see the [Module Tests Template](tests_template.md)
for more ways to choose test cases.
