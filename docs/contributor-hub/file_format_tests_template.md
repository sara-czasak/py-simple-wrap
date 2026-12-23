# Testing File Formats and Failed Writes

When a helper reads or writes JSON, CSV, or another file format, a successful
return value is only part of the story. You also want to know what actually
ended up in the file and whether a rejected change damaged existing data.

## Copy this template

Fill in the placeholders for your helper and keep the checks that match its
documented behavior.

```python
from py_simple.easy_<module> import <write_helper>


def test_write_valid_data(tmp_path):
    path = tmp_path / "example.<extension>"
    data = <small_valid_input>

    <write_helper>(str(path), data)

    assert <read_file_with_standard_library> == <expected_contents>
```

For a helper that promises to preserve an existing file when input is invalid:

```python
import pytest

from py_simple.easy_<module> import <update_helper>, <expected_error>


def test_invalid_update_preserves_file(tmp_path):
    path = tmp_path / "example.<extension>"
    original = <valid_file_contents_as_bytes>
    path.write_bytes(original)

    with pytest.raises(<expected_error>):
        <update_helper>(str(path), <invalid_input>)

    assert path.read_bytes() == original
```

## Working example: JSON serialization

Serialization means turning Python data into a format that can be stored in a
file. JSON supports dictionaries, lists, strings, numbers, booleans and `None`,
but a Python set cannot be saved as JSON directly.

Copy this into `tests/test_json_format_demo.py`:

```python
import json

import pytest

from py_simple.easy_json import EasyJsonError, save_json_data, update_json


def test_save_json_contents(tmp_path):
    path = tmp_path / "profile.json"
    data = {"name": "Žan", "scores": [3, 5], "active": True}

    save_json_data(str(path), data)

    assert json.loads(path.read_text(encoding="utf-8")) == data


def test_invalid_update_preserves_file(tmp_path):
    path = tmp_path / "profile.json"
    original = b'{"name": "Sara", "active": true}\n'
    path.write_bytes(original)

    with pytest.raises(EasyJsonError):
        update_json(str(path), {"scores": {3, 5}})

    assert path.read_bytes() == original


def test_invalid_save_allows_retry(tmp_path):
    path = tmp_path / "profile.json"

    with pytest.raises(EasyJsonError):
        save_json_data(str(path), {"scores": {3, 5}})

    assert not path.exists()
    save_json_data(str(path), {"scores": [3, 5]})
    assert json.loads(path.read_text(encoding="utf-8")) == {"scores": [3, 5]}
```

These patterns come from [`tests/test_json_serialization.py`](https://github.com/sara-czasak/py-simple-wrap/blob/main/tests/test_json_serialization.py).
The JSON helpers serialize the data before opening the output file for writing.
The failure tests check what happens when serialization fails, before writing
begins. Failures during writing itself have a different set of guarantees.

## Working example: CSV quoting and delimiters

A CSV field can contain a delimiter or even a newline. The standard library's
`csv` module understands these rules, so it makes a useful independent reader
for testing the output of the project's CSV writer.

Copy this into `tests/test_csv_format_demo.py`:

```python
import csv

from py_simple.easy_csv import write_csv_from_list


def test_csv_preserves_field_contents(tmp_path):
    path = tmp_path / "people.csv"
    rows = [{"Name": "Žan", "Note": "hello; world\nnext line", "Age": 24}]

    write_csv_from_list(str(path), rows, delimiter=";")

    with path.open(encoding="utf-8", newline="") as file:
        reader = csv.DictReader(file, delimiter=";")
        assert reader.fieldnames == ["Name", "Note", "Age"]
        assert list(reader) == [
            {"Name": "Žan", "Note": "hello; world\nnext line", "Age": "24"}
        ]
```

CSV readers return text fields, so the expected age is `"24"`. The repository's
[`tests/test_csv.py`](https://github.com/sara-czasak/py-simple-wrap/blob/main/tests/test_csv.py)
also exercises custom delimiters, Unicode, and different newline styles.

## What should I assert?

- For structured content, parse the file with `json.loads`, `csv.DictReader`,
  or another independent reader and compare against a small expected result.
- For an exact output format promised by the helper, compare the actual text
  or bytes. For example, the JSON serialization tests also check indentation.
- For a rejected update that promises preservation, save the original bytes
  and compare them after the exception. A parsed comparison could miss changes
  to whitespace or encoding.
- For a rejected creation that promises no partial output, check that the
  path does not exist, then try again with valid input.

For temporary paths and cleanup, see [Keeping Tests Isolated](test_isolation_template.md).
For checking exception types, see [Testing Exceptions](testing_exceptions_template.md).

## Run the examples

From the repository root, with the project environment set up:

=== "Using uv"
    ```bash
    uv run pytest tests/test_json_format_demo.py tests/test_csv_format_demo.py -q
    ```

=== "Using pip"
    ```bash
    python -m pytest tests/test_json_format_demo.py tests/test_csv_format_demo.py -q
    ```

When adding your own tests, put them in the existing module test file where
possible and run that file before running the full suite.
