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
from datetime import datetime as RealDateTime, timezone

from my_package import report_dates


class FrozenDateTime(RealDateTime):
    """A datetime whose now() method always returns the chosen instant."""

    @classmethod
    def now(cls, tz=None):
        # Store one instant as UTC, then convert it to the requested zone.
        frozen_utc = cls(2026, 2, 28, 23, 59, 59, tzinfo=timezone.utc)
        if tz is None:
            # datetime.now() without tz returns a naive local datetime.
            return frozen_utc.astimezone().replace(tzinfo=None)
        return frozen_utc.astimezone(tz)


def test_report_timestamp_uses_the_frozen_clock(monkeypatch):
    monkeypatch.setattr(report_dates, "datetime", FrozenDateTime)

    assert report_dates.report_timestamp() == "2026-02-28 23:59:59"
```

Replace `my_package` and `report_dates` with the package and module you are testing. Keep the test's patch target as the module object plus the imported name: `monkeypatch.setattr(module_under_test, "datetime", FrozenDateTime)`.

The frozen value represents one UTC instant. Calling `.astimezone(tz)` converts that instant to the requested timezone; it does not merely attach timezone metadata. The `tz=None` branch mirrors `datetime.now()` by returning the same instant in the machine's local time as a naive datetime. For predictable cross-machine assertions, prefer code that explicitly requests a timezone, such as `datetime.now(timezone.utc)`.

## Why the patch target matters

Patch the name where the code under test looks it up:

| Production code | What the module looks up | Safe patch target |
| --- | --- | --- |
| `from datetime import datetime` | A class named `datetime` | `module.datetime` |
| `from datetime import date` | A class named `date` | `module.date` |
| `from time import time as wall_time` | A function named `wall_time` | `module.wall_time` |
| `import time` then `time.time()` | The module's reference named `time` | Replace `module.time` with a small fake object |

Do not patch `datetime.datetime` globally just because your function calls `datetime.now()`. That can change what unrelated code sees during the test. Patch the reference held by the module under test instead.

The examples above assume the module imports `datetime` or `date` directly. When the production module uses a different import style, adapt the target to that module's own reference.

## Test important calendar boundaries

Once the clock is fixed, boundary cases become repeatable. Pick dates that exercise the logic you care about:

- **Midnight:** check that a date rolls over only when the clock crosses midnight.
- **Month end:** check adding one day to the last day of a month.
- **Leap day:** check February 29 in a leap year and the transition into March.
- **Year end:** check that December 31 advances to January 1 of the next year.
- **Time zones:** when production code uses `datetime.now(timezone.utc)`, return an aware datetime in UTC; use `.astimezone(tz)` when the code requests another timezone.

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

For code that imports the `time` module and calls `time.time()`, do **not** patch `report_dates.time.time`: `report_dates.time` normally points to the shared standard-library module, so changing its `time` attribute also changes what unrelated imports see during the test. Instead, replace the module's `time` reference with a small fake object:

```python
from types import SimpleNamespace

from my_package import report_dates


def test_report_uses_fixed_timestamp(monkeypatch):
    fake_time = SimpleNamespace(time=lambda: 1_700_000_000.0)
    monkeypatch.setattr(report_dates, "time", fake_time)

    # Call the helper and assert its result here.
```

This works when the production helper only needs `time.time()`. If it also uses other functions from the `time` module, add those functions to the fake object. Another clean option is to import the function directly in production code, for example `from time import time as wall_time`, and patch only `report_dates.wall_time` with a lambda returning a fixed timestamp. Pytest restores the patched module attribute after the test.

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
