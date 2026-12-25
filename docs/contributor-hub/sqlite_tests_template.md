# Testing SQLite Helpers

A database test should start with its own data, check the rows that a
helper returns or changes, and close its connection even if an assertion
fails. SQLite comes with Python, so you do not need a database server
or a real database file to practise.

## Copy a working example first

Follow the environment setup in [CONTRIBUTING.md](../how-to/contributing.md),
then save this practice file as `tests/test_sqlite_demo.py`:

```python
import sqlite3
from contextlib import closing

import pytest

from py_simple.easy_sql import (
    EasySqlError,
    run_insert,
    run_select,
    run_update,
)


@pytest.fixture
def database():
    with closing(sqlite3.connect(":memory:")) as conn:
        cursor = conn.cursor()
        cursor.execute("CREATE TABLE books (id INTEGER PRIMARY KEY, title TEXT)")
        cursor.executemany(
            "INSERT INTO books VALUES (?, ?)",
            [(1, "Moon Map"), (2, "Star Atlas")],
        )
        conn.commit()
        yield conn, cursor


def test_select_returns_the_expected_rows(database):
    conn, cursor = database

    rows = run_select(conn, cursor, "books", "id, title")

    assert sorted(rows) == [(1, "Moon Map"), (2, "Star Atlas")]


def test_update_changes_only_the_matching_row(database):
    conn, cursor = database

    run_update(conn, cursor, "books", {"title": "Night Sky"}, "id = ?", (1,))

    rows = conn.execute("SELECT id, title FROM books ORDER BY id").fetchall()
    assert rows == [(1, "Night Sky"), (2, "Star Atlas")]


def test_update_rejects_missing_column(database):
    conn, cursor = database

    with pytest.raises(EasySqlError):
        run_update(conn, cursor, "books", {"missing": "Night Sky"}, "id = ?", (1,))

    rows = conn.execute("SELECT id, title FROM books ORDER BY id").fetchall()
    assert rows == [(1, "Moon Map"), (2, "Star Atlas")]


def test_select_can_close_the_connection(database):
    conn, cursor = database

    rows = run_select(conn, cursor, "books", "id", close_conn_after=True)

    assert sorted(rows) == [(1,), (2,)]
    with pytest.raises(sqlite3.ProgrammingError):
        conn.execute("SELECT * FROM books")


def test_insert_commits_the_row(tmp_path):
    path = tmp_path / "books.db"

    with closing(sqlite3.connect(path)) as writer:
        cursor = writer.cursor()
        cursor.execute("CREATE TABLE books (title TEXT)")
        writer.commit()

        run_insert(writer, cursor, ["Reader's Guide"], "books", ["title"])

        with closing(sqlite3.connect(path)) as reader:
            rows = reader.execute("SELECT title FROM books").fetchall()

        assert rows == [("Reader's Guide",)]
```

From the repository root, run:

=== "Using uv"
    ```bash
    uv run pytest tests/test_sqlite_demo.py -q
    ```

=== "Using pip"
    ```bash
    python -m pytest tests/test_sqlite_demo.py -q
    ```

You should see **5 passed**. Remove the practice file afterward. When
contributing real cases, add them to the existing module's test file,
such as [`tests/test_sql.py`](https://github.com/sara-czasak/py-simple-wrap/blob/main/tests/test_sql.py),
rather than submitting this practice file.

## Fill in the parts for your helper

| Part | Replace it with |
| --- | --- |
| `books` and its columns | A small table with the schema your helper needs. |
| The two sample rows | Made-up starting data, including a row that must not change for update or delete tests. |
| `run_select`, `run_update` or `run_insert` | The public helper you are testing. Check its signature first. |
| The final row assertions | The exact rows your helper promises to return, write or leave unchanged. |
| `EasySqlError` and the missing column | The documented error type and an invalid input for your helper. |
| `tmp_path / "books.db"` | A test-only database path when you need to check persistence across connections. |

## Why these tests work

**Start fresh.** The fixture runs once per test by default and creates a
new `:memory:` database. Each connection has its own in-memory database,
so opening a second in-memory connection will not show the first one's
rows. Use a temporary file if you need multiple connections to the same
database.

**Check actual rows.** The update test checks both the changed and unchanged
row using SQLite directly instead of relying on another Easy SQL helper to
verify the result. The read tests sort the results because SQL does not
guarantee row order without an `ORDER BY` clause.

**Check commits separately.** The insert test opens a second connection to
the same temporary file and reads the row while the writer is still open.
It deliberately does not call `writer.commit()` after `run_insert()`:
that would hide a missing commit in the helper. The apostrophe in
`Reader's Guide` also checks that a string value is stored as data.
Keep SQL conditions fixed and pass input values through `?` placeholders
and the helper's parameters, instead of building SQL from user input.

**Close connections reliably.** `closing()` calls `close()` when the block
ends, including when a test fails. A plain `with sqlite3.connect(...) as
conn:` commits or rolls back transactions, but does not close the connection.
The fourth test checks the helper's optional `close_conn_after=True`
behavior explicitly.

For more on choosing temporary paths and avoiding shared state, see
[Keeping Tests Isolated](test_isolation_template.md). For assertions about
invalid inputs, see [Testing Exceptions and Error Handling](testing_exceptions_template.md).
For the database helpers themselves, see the [Easy SQL tutorial](../tutorial/easy_sql.md).
