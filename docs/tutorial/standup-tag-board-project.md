# Build a Team Standup Tag & Mention Board with Easy Regex and Easy Dict

Combine **Easy Regex** and **Easy Dict** to pull `#tags` and `@mentions` out of daily standup messages and rank the busiest topics and teammates.

## A small real-world example

Your project channel collects quick daily updates that include extra spaces, `#topic` tags, and `@name` mentions. This script runs completely in memory without writing any files to disk, so you can run it as many times as you like.

Install the package with `python -m pip install py-simple-wrap`, then run:

```python
from py_simple import (
    clean_extra_whitespace,
    extract_hashtag_names,
    extract_mentions,
    sort_dict_by_value,
)

updates = [
    "  @maya  fixed login timeout   #backend #urgent  ",
    "@liam finished navbar polish #frontend #ux",
    "@maya paired with @noah on retry queue #backend #tests",
]

tag_counts = {}
mention_counts = {}

for raw in updates:
    cleaned = clean_extra_whitespace(raw)
    for tag in extract_hashtag_names(cleaned):
        tag_counts[tag] = tag_counts.get(tag, 0) + 1
    for person in extract_mentions(cleaned):
        mention_counts[person] = mention_counts.get(person, 0) + 1

print("Top tags:", sort_dict_by_value(tag_counts, reverse=True))
print("Most mentioned:", sort_dict_by_value(mention_counts, reverse=True))
```

Example output:

```text
Top tags: {'backend': 2, 'urgent': 1, 'frontend': 1, 'ux': 1, 'tests': 1}
Most mentioned: {'@maya': 2, '@liam': 1, '@noah': 1}
```

## What happened?

`clean_extra_whitespace()` trims leading and trailing spaces and collapses repeated spaces inside each standup update.

`extract_hashtag_names()` pulls out every `#tag` without the `#` prefix (such as `"backend"` and `"urgent"`), while `extract_mentions()` extracts every `@handle` (such as `"@maya"`).

`sort_dict_by_value(..., reverse=True)` orders both count dictionaries from highest to lowest so the most active topics and teammates appear first.

## Try it yourself

Add a fourth standup line with `#frontend` and `@liam`, or pass `reverse=False` to `sort_dict_by_value()` to list the quietest tags first.

## Why use these helpers?

Writing this with the standard library means hand-crafting regular expressions for hashtags and mentions, stripping whitespace, and wiring up `sorted(d.items(), key=lambda item: item[1], reverse=True)`. **Easy Regex** and **Easy Dict** replace those patterns with readable helper names. For more examples, see [Easy Regex](easy_regex.md) and [Easy Dict](easy_dict.md).
