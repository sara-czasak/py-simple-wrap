import pytest

from py_simple_package.src.py_simple import (
    get_path as public_get_path,
)
from py_simple_package.src.py_simple.easy_url import (
    EasyUrlError,
    add_query_param,
    add_query_value,
    get_domain,
    get_fragment,
    get_path,
    get_query_value,
    get_query_values,
    is_https,
    remove_query_param,
    set_fragment,
)


def test_get_domain():
    assert get_domain("https://school.example/clubs") == "school.example"


def test_is_https():
    assert is_https("https://school.example") is True
    assert is_https("http://school.example") is False


def test_add_query_param_sets_and_replaces():
    start = "https://school.example/clubs"
    with_page = add_query_param(start, "page", "2")
    assert with_page == "https://school.example/clubs?page=2"
    assert (
        add_query_param(with_page, "page", "3") == "https://school.example/clubs?page=3"
    )


def test_get_path():
    assert get_path("https://school.example/clubs/art") == "/clubs/art"
    assert get_path("https://school.example/") == "/"
    assert get_path("https://school.example") == "/"
    assert get_path("https://school.example/search?q=test") == "/search"


def test_get_path_public_export():
    assert public_get_path is get_path


def test_rejects_incomplete_url():
    with pytest.raises(EasyUrlError):
        get_domain("school.example")
    with pytest.raises(EasyUrlError):
        get_path("school.example")
    with pytest.raises(EasyUrlError):
        add_query_param("https://school.example", "", "2")


@pytest.mark.parametrize(
    "query,key,value,expected",
    [
        ("tag=python&tag=beginner", "page", "2", "tag=python&tag=beginner&page=2"),
        (
            "tag=python&page=1&tag=beginner&page=3",
            "page",
            "2",
            "tag=python&page=2&tag=beginner",
        ),
        ("tag=&tag=python&empty=", "page", "2", "tag=&tag=python&empty=&page=2"),
        (
            "tag=c%2B%2B&tag=a%26b",
            "q",
            "hello world",
            "tag=c%2B%2B&tag=a%26b&q=hello+world",
        ),
    ],
)
def test_add_query_param_preserves_other_repeated_parameters(
    query, key, value, expected
):
    url = f"https://school.example/clubs?{query}#results"
    assert (
        add_query_param(url, key, value)
        == f"https://school.example/clubs?{expected}#results"
    )


def test_remove_query_param():
    start = "https://school.example/clubs?page=2&sort=name"
    assert remove_query_param(start, "page") == "https://school.example/clubs?sort=name"
    assert remove_query_param(start, "sort") == "https://school.example/clubs?page=2"
    assert (
        remove_query_param("https://school.example/clubs?page=2", "page")
        == "https://school.example/clubs"
    )
    assert remove_query_param(start, "missing") == start


def test_remove_query_param_keeps_repeated_keys():
    start = "https://school.example/clubs?tag=python&page=2&tag=beginner"
    assert (
        remove_query_param(start, "page")
        == "https://school.example/clubs?tag=python&tag=beginner"
    )


def test_remove_query_param_missing_key_leaves_encoded_url_untouched():
    start = "https://school.example/search?q=art%20club"
    assert remove_query_param(start, "missing") == start


@pytest.mark.parametrize(
    "url,key,expected",
    [
        (
            "https://school.example/?q=art%20club&page=2&flag&path=%2f",
            "page",
            "https://school.example/?q=art%20club&flag&path=%2f",
        ),
        (
            "https://school.example/?%70age=2&tag=a%26b&page=3&tag=c%2b%2b",
            "page",
            "https://school.example/?tag=a%26b&tag=c%2b%2b",
        ),
        (
            "https://school.example/?a+b=1&a%20b=2&a%2Bb=3",
            "a b",
            "https://school.example/?a%2Bb=3",
        ),
        (
            "HTTPS://School.Example/clubs;type=art?page=2&flag#",
            "page",
            "HTTPS://School.Example/clubs;type=art?flag#",
        ),
        (
            "https://school.example/?page=2#",
            "page",
            "https://school.example/#",
        ),
        (
            "https://school.example/?page=2&&flag&empty=&",
            "page",
            "https://school.example/?&flag&empty=&",
        ),
        (
            "https://school.example/#?page=2",
            "page",
            "https://school.example/#?page=2",
        ),
    ],
)
def test_remove_query_param_preserves_untouched_url_text(url, key, expected):
    assert remove_query_param(url, key) == expected


def test_remove_query_param_rejects_bad_key_and_url():
    with pytest.raises(EasyUrlError):
        remove_query_param("https://school.example/clubs?page=2", "")
    with pytest.raises(EasyUrlError):
        remove_query_param("https://school.example/clubs?page=2", 2)
    with pytest.raises(EasyUrlError):
        remove_query_param("school.example/clubs", "page")


def test_remove_query_param_public_imports():
    from py_simple import remove_query_param as public_remove
    from py_simple.easy_url import remove_query_param as module_remove

    assert public_remove is module_remove
    assert (
        public_remove("https://school.example/clubs?page=2", "page")
        == "https://school.example/clubs"
    )


@pytest.mark.parametrize(
    "url,key,expected",
    [
        (
            "https://school.example/?tag=a&other=x&tag=&tag=a&tag",
            "tag",
            ["a", "", "a", ""],
        ),
        (
            "https://school.example/?tag=art+club&tag=art%20club&tag=%2B",
            "tag",
            ["art club", "art club", "+"],
        ),
        ("https://school.example/?%74ag=one&tag=two&Tag=three", "tag", ["one", "two"]),
        (
            "https://school.example/?%E5%90%8D=%E9%9B%AA&%E5%90%8D=caf%C3%A9",
            "名",
            ["雪", "café"],
        ),
        ("https://school.example/?a+b=one&a%2Bb=two", "a b", ["one"]),
        ("https://school.example/?a+b=one&a%2Bb=two", "a+b", ["two"]),
        ("https://school.example/?%2574ag=encoded&tag=plain", "%74ag", ["encoded"]),
        ("https://school.example/?key=a%26b%3Dc&key=%2520", "key", ["a&b=c", "%20"]),
        ("https://school.example/?key=%FF&key=%ZZ", "key", ["�", "%ZZ"]),
        ("https://school.example/?key=first;key=second", "key", ["first;key=second"]),
        ("https://school.example/?key=query#key=fragment", "key", ["query"]),
        ("https://school.example/?=unnamed&%20=space", " ", ["space"]),
        ("https://school.example/?other=value", "key", []),
        ("https://school.example/?Tag=value", "tag", []),
        ("https://school.example/?", "tag", []),
        ("https://school.example/", "tag", []),
        ("https://school.example/#?tag=fragment", "tag", []),
    ],
)
def test_get_query_values(url, key, expected):
    assert get_query_values(url, key) == expected


@pytest.mark.parametrize("key", ["", None, 1, True, [], b"tag"])
def test_get_query_values_rejects_invalid_keys(key):
    with pytest.raises(EasyUrlError, match="key must be a non-empty string"):
        get_query_values("https://school.example/?tag=a", key)


@pytest.mark.parametrize(
    "url",
    [
        None,
        1,
        True,
        [],
        b"https://school.example",
        "",
        "  ",
        "school.example",
        "/clubs",
        "https:///clubs",
    ],
)
def test_get_query_values_rejects_invalid_urls(url):
    with pytest.raises(EasyUrlError, match="url must"):
        get_query_values(url, "tag")


def test_get_query_values_key_validation_precedes_url_validation():
    with pytest.raises(EasyUrlError, match="key must"):
        get_query_values(None, "")


def test_get_query_values_does_not_change_url_or_share_results():
    link = "HTTPS://School.example/clubs;params?tag=art%20club&tag=&tag#list"
    values = get_query_values(link, "tag")
    values.append("new")
    assert get_query_values(link, "tag") == ["art club", "", ""]
    assert link == "HTTPS://School.example/clubs;params?tag=art%20club&tag=&tag#list"


def test_get_query_values_public_imports():
    from py_simple import get_query_values as public_get
    from py_simple.easy_url import get_query_values as module_get

    assert public_get is module_get
    assert public_get(url="https://school.example/?tag=one&tag=two", key="tag") == [
        "one",
        "two",
    ]


@pytest.mark.parametrize(
    "url",
    [
        "https://[",
        "https://[invalid]",
        "https://example.com／path",
        "https://user@",
        "https://:443",
    ],
)
@pytest.mark.parametrize(
    "helper",
    [get_domain, get_path, is_https, lambda url: add_query_param(url, "page", "2")],
)
def test_url_helpers_wrap_malformed_or_missing_hosts(url, helper):
    with pytest.raises(EasyUrlError):
        helper(url)


def test_get_domain_accepts_ipv6_and_user_information():
    assert get_domain("https://[::1]:443/path") == "::1"
    assert get_domain("https://user:password@school.example/path") == "school.example"


@pytest.mark.parametrize("port", ["abc", "-1", "65536", "80.5"])
@pytest.mark.parametrize("host", ["example.com", "[::1]"])
def test_url_helpers_reject_invalid_ports(host, port):
    url = f"https://{host}:{port}/path?tag=one"
    helpers = [
        get_domain,
        get_path,
        is_https,
        lambda link: add_query_param(link, "page", "2"),
        lambda link: remove_query_param(link, "tag"),
        lambda link: get_query_values(link, "tag"),
    ]
    for helper in helpers:
        with pytest.raises(EasyUrlError):
            helper(url)


@pytest.mark.parametrize("port", ["0", "443", "65535"])
def test_url_helpers_preserve_valid_port_boundaries(port):
    url = f"https://[::1]:{port}/path"
    assert get_domain(url) == "::1"
    assert get_path(url) == "/path"
    assert add_query_param(url, "page", "2") == url + "?page=2"


def test_get_query_value_returns_first_blank_or_missing_value():
    url = "https://school.example/?tag=art+club&tag=music&blank=&bare#list"
    assert get_query_value(url, "tag") == "art club"
    assert get_query_value(url, "blank") == ""
    assert get_query_value(url, "bare") == ""
    assert get_query_value(url, "missing") is None


def test_get_query_value_validates_input():
    with pytest.raises(EasyUrlError):
        get_query_value("https://school.example", "")
    with pytest.raises(EasyUrlError):
        get_query_value("school.example", "tag")


def test_get_query_value_is_public():
    from py_simple import get_query_value as public_get
    from py_simple.easy_url import get_query_value as module_get

    assert public_get is module_get


def test_add_query_value_appends_or_creates_parameter():
    url = "https://school.example/clubs?tag=art&other=&tag=music#list"
    assert add_query_value(url, "tag", "dance") == (
        "https://school.example/clubs?tag=art&other=&tag=music&tag=dance#list"
    )
    assert add_query_value("https://school.example/clubs#list", "tag", "art club") == (
        "https://school.example/clubs?tag=art+club#list"
    )
    assert add_query_value(url, "tag", "").endswith("&tag=#list")


def test_add_query_value_validates_input():
    for key, value in [("", "x"), (None, "x"), ("tag", None)]:
        with pytest.raises(EasyUrlError):
            add_query_value("https://school.example", key, value)
    with pytest.raises(EasyUrlError):
        add_query_value("school.example", "tag", "x")


def test_add_query_value_is_public():
    from py_simple import add_query_value as public_add
    from py_simple.easy_url import add_query_value as module_add

    assert public_add is module_add


def test_get_fragment():
    assert get_fragment("https://school.example/clubs#schedule") == "schedule"
    assert get_fragment("https://school.example/clubs#") == ""
    assert get_fragment("https://school.example/clubs") == ""
    assert get_fragment("https://school.example/search?q=test#top") == "top"


def test_get_fragment_validates_input():
    with pytest.raises(EasyUrlError):
        get_fragment("school.example#schedule")
    with pytest.raises(EasyUrlError):
        get_fragment("")
    with pytest.raises(EasyUrlError):
        get_fragment(123)


def test_get_fragment_is_public():
    from py_simple import get_fragment as public_get_fragment
    from py_simple.easy_url import get_fragment as module_get_fragment

    assert public_get_fragment is module_get_fragment


def test_set_fragment():
    assert (
        set_fragment("https://school.example/clubs", "schedule")
        == "https://school.example/clubs#schedule"
    )
    assert (
        set_fragment("https://school.example/clubs", "#schedule")
        == "https://school.example/clubs#schedule"
    )
    assert (
        set_fragment("https://school.example/clubs#old", "new")
        == "https://school.example/clubs#new"
    )
    assert (
        set_fragment("https://school.example/clubs#old", "")
        == "https://school.example/clubs"
    )
    assert (
        set_fragment("https://school.example/search?q=test#old", "results")
        == "https://school.example/search?q=test#results"
    )


def test_set_fragment_validates_input():
    with pytest.raises(EasyUrlError):
        set_fragment("school.example", "section")
    with pytest.raises(EasyUrlError):
        set_fragment("https://school.example", 123)
    with pytest.raises(EasyUrlError):
        set_fragment("https://school.example", None)


def test_set_fragment_is_public():
    from py_simple import set_fragment as public_set_fragment
    from py_simple.easy_url import set_fragment as module_set_fragment

    assert public_set_fragment is module_set_fragment
