# Testing Time-Dependent Helpers

A test that calls `datetime.now()` or `date.today()` can pass on your computer and fail a few seconds later, around midnight, or on a different day. Pin the clock to a known value so the test checks your code rather than the real calendar.

This guide uses only pytest's built-in `monkeypatch` fixture. You do not need an extra time-freezing dependency.

## Start with a small clock-dependent helper

Imagine the module under test is `my_package/report_dates.py`:

```python
from datetime import datetime, timezone


def report_timestamp() -> str:
    """Return the current UTC timestamp in a stable display format."""
    return datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S")
```

The important detail is that the module imports the `datetime` class directly. The test must replace the name that `report_dates.py` looks up.

## Copy this test and fill in the blanks

Save the test beside your other tests, for example as `tests/test_report_dates.py`:

```python
from datetime import datetime as RealDateTime

from my_package import report_dates


class FrozenDateTime(RealDateTime):
    """A datetime whose now() method always returns the chosen instant."""

    @classmethod
    def now(cls, tz=None):
        frozen = cls(2026, 2, 28, 23, 59, 59)
        if tz is not None:
            frozen = frozen.replace(tzinfo=tz)
        return frozen


def test_report_timestamp_uses_the_frozen_clock(monkeypatch):
    monkeypatch.setattr(report_dates, "datetime", FrozenDateTime)

    assert report_dates.report_timestamp() == "2026-02-28 23:59:59"
```

Replace `my_package` and `report_dates` with the package and module you are testing. Keep the test's patch target as the module object plus the imported name: `monkeypatch.setattr(module_under_test, "datetime", FrozenDateTime)`.

## Why the patch target matters

Patch the name where the code under test looks it up:

| Production code | What the module looks up | Patch that module attribute |
| --- | --- | --- |
| `from datetime import datetime` | A class named `datetime` | `module.datetime` |
| `from datetime import date` | A class named `date` | `module.date` |
| `import time` then `time.time()` | The imported `time` module | `module.time.time` |

Do not patch `datetime.datetime` globally just because your function calls `datetime.now()`. That can change what unrelated code sees during the test. Patch the reference held by the module under test instead.

The examples above assume the module imports `datetime` or `date` directly. When the production module uses a different import style, adapt the target to that module's own reference.

## Test important calendar boundaries

Once the clock is fixed, boundary cases become repeatable. Pick dates that exercise the logic you care about:

- **Midnight:** check that a date rolls over only when the clock crosses midnight.
- **Month end:** check adding one day to the last day of a month.
- **Leap day:** check February 29 in a leap year and the transition into March.
- **Year end:** check that December 31 advances to January 1 of the next year.
- **Time zones:** when production code uses `datetime.now(timezone.utc)`, return an aware datetime with the requested `tz`; do not compare it with a naive datetime.

For date arithmetic, freeze the starting value and then use the real `timedelta` logic in the function. The clock is controlled; the behaviour you want to verify is still executed for real.

## If the function uses `date.today()` or `time.time()`

Use the same principle: patch the exact attribute the module reads.

For code that imports `date` directly:

```python
from datetime import date as RealDate


class FrozenDate(RealDate):
    @classmethod
    def today(cls):
        return cls(2026, 2, 28)


def test_report_uses_fixed_day(monkeypatch):
    monkeypatch.setattr(report_dates, "date", FrozenDate)
    assert report_dates.report_day() == "2026-02-28"
```

For code that imports the `time` module and calls `time.time()`, patch `report_dates.time.time` with a fixed numeric timestamp. Convert that timestamp with the same timezone rules as production code.

## Run the test

From the repository root:

=== "Using uv"
    ```bash
    uv run pytest tests/test_report_dates.py -q
    ```

=== "Using pip"
    ```bash
    python -m pytest tests/test_report_dates.py -q
    ```

A fixed clock removes dependence on the machine's current date and time. It does not remove the need to test more than one instant: include normal values and the boundaries relevant to your helper.

## Before submitting

- [ ] Patch the reference held by the module under test, not a global standard-library object.
- [ ] Use a fixed instant or date that makes the expected result obvious.
- [ ] Include a relevant boundary such as midnight, month end, leap day, or year end.
- [ ] Keep timezone-aware and naive datetimes separate.
- [ ] Run the focused test, then run the full test suite.
