# Build a Radio Show Clock with Easy Lists and Easy Converter

Make a running order for a pretend 15-minute radio show. Mix a few songs with short announcements, then print when each item should begin and see how much time remains.

## A small real-world example

A show producer has two lists: tracks to play and announcements to read. It is easy to mix up minutes and seconds while changing the plan. This script keeps the two lists separate and does all the time arithmetic in seconds. No audio files or extra dependencies are needed.

Install the package:

```bash
python -m pip install py-simple-wrap
```

Save this as `radio_show_clock.py`:

```python
from py_simple import alternate_lists, hh_mm_ss_to_seconds, seconds_to_hh_mm_ss


def show_clock(seconds):
    return seconds_to_hh_mm_ss(seconds).zfill(8)


songs = [
    ("Song: Morning Mix", 3, 15),
    ("Song: Rooftop Rain", 4, 5),
    ("Song: Last Light", 3, 40),
]
announcements = [
    ("Talk: Weekend picks", 0, 45),
    ("Talk: Listener shout-outs", 1, 20),
]

budget = hh_mm_ss_to_seconds(0, 15, 0)
elapsed = 0

for title, minutes, seconds in alternate_lists(songs, announcements):
    print(f"{show_clock(elapsed)}  {title}")
    elapsed += hh_mm_ss_to_seconds(0, minutes, seconds)

print(f"Total: {show_clock(elapsed)}")
if elapsed <= budget:
    print(f"Time left: {show_clock(budget - elapsed)}")
else:
    print(f"Over budget: {show_clock(elapsed - budget)}")
```

Run it:

```bash
python radio_show_clock.py
```

```text
00:00:00  Song: Morning Mix
00:03:15  Talk: Weekend picks
00:04:00  Song: Rooftop Rain
00:08:05  Talk: Listener shout-outs
00:09:25  Song: Last Light
Total: 00:13:05
Time left: 00:01:55
```

## What happened?

[Easy Lists](easy_lists.md) takes turns picking entries from the two lists. There are three songs but only two announcements, so the last song still plays. Each row is printed **before** its length is added, which makes it a start time rather than an end time.

[Easy Converter](easy_converter.md) turns each duration into seconds. Adding durations in one unit avoids mistakes at minute boundaries; the script formats times only when printing them. Try changing the budget from 15 minutes to 12. The same schedule should show `Over budget: 00:01:05`.

## Why use these helpers?

You can focus on a useful programming pattern: combine source lists, keep calculations in one unit, and format only the final result. Try adding a third announcement or changing the length of a song and see which start times move.
