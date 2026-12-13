import pytest

from py_simple_package.src.py_simple.easy_lists import (
    alternate_lists,
    chunk_list,
    find_duplicates,
    flatten_list,
    merge_lists,
    most_common_item,
    rotate_list,
    sort_numbers,
    sort_words,
    sum_all,
    unique_items,
)


@pytest.mark.parametrize(
    "items, expected",
    [
        ([1, 2, 2, 3], [1, 2, 3]),
        (["a", "b", "a", "c"], ["a", "b", "c"]),
        ([1, 1, 1], [1]),
        ([], []),
    ],
)
def test_unique_items(items, expected):
    assert unique_items(items) == expected


@pytest.mark.parametrize(
    "items,expected",
    [
        ([[1], [2], [1]], [[1], [2]]),
        ([{"id": 1}, {"id": 1}, {"id": 2}], [{"id": 1}, {"id": 2}]),
        ([1, [1], 1, [1], "a"], [1, [1], "a"]),
        ([{1}, frozenset({1}), {2}], [{1}, {2}]),
        ([frozenset({1}), {1}, {2}], [frozenset({1}), {2}]),
    ],
)
def test_unique_items_supports_unhashable_values(items, expected):
    original = items.copy()
    result = unique_items(items)
    assert result == expected
    assert result[0] is items[0]
    assert items == original


@pytest.mark.parametrize(
    "items, expected",
    [
        ([1, 2, 2, 3, 3, 3], [2, 3]),
        ([1, 2, 3], []),
        (["a", "b", "a"], ["a"]),
        ([], []),
    ],
)
def test_find_duplicates(items, expected):
    assert find_duplicates(items) == expected


@pytest.mark.parametrize(
    "items, expected",
    [
        ([[1], [2], [2], [1]], [[1], [2]]),
        ([{"id": 1}, {"id": 2}, {"id": 1}], [{"id": 1}]),
        ([1, [1], "a", [1], 1], [1, [1]]),
        ([{1}, frozenset({1}), {2}], [{1}]),
        ([frozenset({1}), {1}, {2}], [frozenset({1})]),
        ([[], [], []], [[]]),
        ([[1], {"id": 1}, {2}], []),
    ],
)
def test_find_duplicates_supports_unhashable_values(items, expected):
    from copy import deepcopy

    original = deepcopy(items)
    assert find_duplicates(items) == expected
    assert items == original


def test_find_duplicates_retains_first_equal_objects():
    first = {"id": [1]}
    second = {"id": [2]}
    items = [first, second, {"id": [2]}, {"id": [1]}]

    result = find_duplicates(items)

    assert len(result) == 2
    assert result[0] is first
    assert result[1] is second


@pytest.mark.parametrize(
    "items, size, expected",
    [
        ([1, 2, 3, 4, 5], 2, [[1, 2], [3, 4], [5]]),
        ([1, 2, 3], 5, [[1, 2, 3]]),
        ([1, 2, 3, 4], 2, [[1, 2], [3, 4]]),
        ([], 3, []),
    ],
)
def test_chunk_list(items, size, expected):
    assert chunk_list(items, size) == expected


@pytest.mark.parametrize("size", [0, -1, -5])
def test_chunk_list_rejects_invalid_size(size):
    with pytest.raises(ValueError):
        chunk_list([1, 2, 3], size)


@pytest.mark.parametrize(
    "items, expected, levels",
    [
        ([[1, 2], [3]], [1, 2, 3], None),
        ([1, [2, 3], 4], [1, 2, 3, 4], None),
        ([[], [1]], [1], None),
        ([], [], None),
        ([1, [2, 3, [4]]], [1, 2, 3, 4], None),
        ([1, [2, 3, [4]]], [1, 2, 3, [4]], 1),
    ],
)
def test_flatten_list(items, expected, levels):
    assert flatten_list(items, levels) == expected


def test_flatten_large_flat_list():
    import sys

    large_flat_list = list(range(sys.getrecursionlimit() * 5))
    assert flatten_list(large_flat_list) == large_flat_list


@pytest.mark.parametrize(
    "items, expected",
    [
        ([1, 1, 2], 1),
        (["a", "b", "b"], "b"),
        ([7], 7),
    ],
)
def test_most_common_item(items, expected):
    assert most_common_item(items) == expected


def test_most_common_item_rejects_empty_list():
    with pytest.raises(ValueError):
        most_common_item([])


@pytest.mark.parametrize(
    "items, expected_index",
    [
        ([[1], [2], [2]], 1),
        ([{"id": 1}, {"id": 2}, {"id": 1}], 0),
        ([1, [1], [1], 1], 0),
        ([[1], 1, 1, [1]], 0),
        ([{1}, frozenset({1}), {2}], 0),
        ([frozenset({1}), {1}, {2}], 0),
        ([[], [], []], 0),
        ([[1], [2], [2], [1]], 0),
    ],
)
def test_most_common_item_supports_unhashable_values(items, expected_index):
    from copy import deepcopy

    original = deepcopy(items)
    assert most_common_item(items) is items[expected_index]
    assert items == original


@pytest.mark.parametrize(
    "items, steps, expected",
    [
        ([1, 2, 3], 1, [3, 1, 2]),
        ([1, 2, 3], -1, [2, 3, 1]),
        ([1, 2, 3], 3, [1, 2, 3]),
        ([1, 2, 3, 4], 2, [3, 4, 1, 2]),
        ([1, 2, 3], 4, [3, 1, 2]),
        ([], 1, []),
    ],
)
def test_rotate_list(items, steps, expected):
    assert rotate_list(items, steps) == expected


@pytest.mark.parametrize(
    "list_a, list_b, expected",
    [
        ([1, 2], [3, 4], [1, 2, 3, 4]),
        (["a"], ["b", "c"], ["a", "b", "c"]),
        ([], [1], [1]),
        ([], [], []),
    ],
)
def test_merge_lists(list_a, list_b, expected):
    assert merge_lists(list_a, list_b) == expected


@pytest.mark.parametrize(
    "list_a, list_b, expected",
    [
        ([1, 2], [3, 4], [1, 3, 2, 4]),
        ([1, 2, 3], [4], [1, 4, 2, 3]),
        (["a"], ["x", "y"], ["a", "x", "y"]),
        ([], [1, 2], [1, 2]),
        ([], [], []),
    ],
)
def test_alternate_lists(list_a, list_b, expected):
    assert alternate_lists(list_a, list_b) == expected


@pytest.mark.parametrize(
    "items, expected",
    [
        ([1, 2, 3], 6),
        ([1, [2, 3], 4], 10),
        ([1.5, 2.5], 4.0),
        ([], 0),
    ],
)
def test_sum_all(items, expected):
    assert sum_all(items) == expected


@pytest.mark.parametrize(
    "items, expected",
    [
        ([3, 1, 2], [1, 2, 3]),
        ([3.5, 1.2], [1.2, 3.5]),
        ([-1, 5, -3], [-3, -1, 5]),
        ([], []),
    ],
)
def test_sort_numbers(items, expected):
    assert sort_numbers(items) == expected


@pytest.mark.parametrize(
    "items, expected",
    [
        (["banana", "Apple", "cherry"], ["Apple", "banana", "cherry"]),
        (["Zebra", "apple", "mango"], ["apple", "mango", "Zebra"]),
        (["a", "a"], ["a", "a"]),
        ([], []),
    ],
)
def test_sort_words(items, expected):
    assert sort_words(items) == expected


@pytest.mark.parametrize(
    "items,expected",
    [
        ([1, 2, 2, 1], [1, 2]),
        (
            ["first", "second", "third", "third", "second", "first"],
            ["first", "second", "third"],
        ),
        ([0, 1, 2, 2, 1, 1, 3], [1, 2]),
    ],
)
def test_find_duplicates_keeps_first_occurrence_order(items, expected):
    original = items.copy()
    assert find_duplicates(items) == expected
    assert items == original


@pytest.mark.parametrize(
    "items, expected",
    [
        ([2, 1], 2),
        ([2, 1, 1, 2], 2),
        ([3, 2, 3, 2, 1], 3),
        (["zebra", "apple", "apple", "zebra"], "zebra"),
    ],
)
def test_most_common_item_ties_keep_first_occurrence(items, expected):
    original = items.copy()
    assert most_common_item(items) == expected
    assert items == original
