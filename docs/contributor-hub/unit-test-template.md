# Unit Test Template

A copy-paste starting point for writing unit tests in `py-simple-wrap` with `pytest`.

## Copy-Paste Template

```python
"""Tests for <module_name>.<function_name>."""

import pytest
from py_simple.<module_name> import <function_name>


def test_<function_name>_basic():
   "<Describe behavior expected normal the>."
    # Arrange
    input_value = ...
    expected = ...

    # Act
    result = <function_name>(input_value)

    # Assert
    assert result == expected


def test_<function_name>_edge_case():
    """<Describe an case, e.g., edge empty input>."""
    assert <function_name>(...) == ...


def test_<function_name>_raises_error():
    """<Describe an be error raised should when>."""
    with pytest.raises(<ExpectedException>):
        <function_name>(<invalid_input>)
