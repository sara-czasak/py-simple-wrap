"""
easy_url reads and edits links without the urllib boilerplate.
"""

from urllib.parse import parse_qsl, unquote_plus, urlencode, urlparse, urlunparse


class EasyUrlError(Exception):
    """
    Raised when a link cannot be read or updated.

    Args:
        message (str): Description of what went wrong.
    """

    def __init__(self, message):
        self.message = message
        super().__init__(self.message)


def _parsed(url: str):
    if not isinstance(url, str) or not url.strip():
        raise EasyUrlError("\n\nERROR: url must be a non-empty string.") from None
    try:
        parsed = urlparse(url)
        hostname = parsed.hostname
        # urllib validates the port only when this property is accessed.
        _ = parsed.port
    except ValueError as error:
        raise EasyUrlError(f"\n\nERROR: {error}") from None
    if not parsed.scheme or not hostname:
        raise EasyUrlError("\n\nERROR: url must include a scheme and a host.") from None
    return parsed


def get_domain(url: str) -> str:
    """
    Return the host name from a link.

    Args:
        url (str): A full link, such as `"https://school.example/clubs"`.

    Returns:
        str: The host, such as `"school.example"`.

    Raises:
        EasyUrlError: If `url` is not a full link or has an invalid port.

    Example:
        === "The Py_simple Way"
            ```python
            from py_simple import get_domain

            print(get_domain("https://school.example/clubs"))
            ```

        === "The Traditional Way"
            ```python
            from urllib.parse import urlparse

            print(urlparse("https://school.example/clubs").hostname)
            ```
    """
    return _parsed(url).hostname or ""


def is_https(url: str) -> bool:
    """
    Check whether a link uses HTTPS.

    Args:
        url (str): A full link.

    Returns:
        bool: True when the scheme is `https`.

    Raises:
        EasyUrlError: If `url` is not a full link or has an invalid port.

    Example:
        === "The Py_simple Way"
            ```python
            from py_simple import is_https

            is_https("https://school.example")
            ```

        === "The Traditional Way"
            ```python
            from urllib.parse import urlparse

            urlparse("https://school.example").scheme == "https"
            ```
    """
    return _parsed(url).scheme == "https"


def add_query_param(url: str, key: str, value: str) -> str:
    """
    Add or replace one query parameter on a link.

    Replaces all occurrences of the selected key with one value at its
    first position, or appends it if absent. Other parameters retain
    their order, repeated values, and blank values.

    Args:
        url (str): A full link.
        key (str): Parameter name, such as `"page"`.
        value (str): Parameter value, such as `"2"`.

    Returns:
        str: The link with that parameter set.

    Raises:
        EasyUrlError: If `url` is not a full link, or if `key` or
            `value` is not a string.

    Example:
        === "The Py_simple Way"
            ```python
            from py_simple import add_query_param

            print(add_query_param("https://school.example/clubs", "page", "2"))
            ```

        === "The Traditional Way"
            ```python
            from urllib.parse import parse_qsl, urlencode, urlparse, urlunparse

            parsed = urlparse("https://school.example/clubs")
            pairs = parse_qsl(parsed.query, keep_blank_values=True)
            query = []
            replaced = False
            for key, value in pairs:
                if key == "page":
                    if not replaced:
                        query.append(("page", "2"))
                        replaced = True
                else:
                    query.append((key, value))
            if not replaced:
                query.append(("page", "2"))
            print(urlunparse(parsed._replace(query=urlencode(query))))
            ```
    """
    if not isinstance(key, str) or not isinstance(value, str) or key == "":
        raise EasyUrlError(
            "\n\nERROR: key and value must be strings, and key cannot be empty."
        ) from None
    parsed = _parsed(url)
    query = []
    replaced = False
    for name, current_value in parse_qsl(parsed.query, keep_blank_values=True):
        if name == key:
            if not replaced:
                query.append((key, value))
                replaced = True
        else:
            query.append((name, current_value))
    if not replaced:
        query.append((key, value))
    return urlunparse(parsed._replace(query=urlencode(query)))


def get_path(url: str) -> str:
    """
    Return the path component from a link.

    Args:
        url (str): A full link, such as `"https://school.example/clubs/art"`.

    Returns:
        str: The path, such as `"/clubs/art"`. Returns `"/"` if no path is given.

    Raises:
        EasyUrlError: If `url` is not a full link or has an invalid port.

    Example:
        === "The Py_simple Way"
            ```python
            from py_simple import get_path

            print(get_path("https://school.example/clubs/art"))
            ```

        === "The Traditional Way"
            ```python
            from urllib.parse import urlparse

            print(urlparse("https://school.example/clubs/art").path or "/")
            ```
    """
    return _parsed(url).path or "/"


def remove_query_param(url: str, key: str) -> str:
    """
    Remove one query parameter from a link.

    The counterpart to `add_query_param`: where that function sets a
    parameter, this one drops it. All other parameters, and the rest
    of the link, are left unchanged, including percent encoding and
    parameters without an equals sign. Removing a parameter that is
    not present returns the link unchanged.

    Args:
        url (str): A full link.
        key (str): Parameter name to remove, such as `"page"`.

    Returns:
        str: The link without that parameter.

    Raises:
        EasyUrlError: If `url` is not a full link, or if `key` is not
            a non-empty string.

    Example:
        === "The Py_simple Way"
            ```python
            from py_simple import remove_query_param

            print(remove_query_param("https://school.example/clubs?page=2&sort=name", "page"))
            ```

        === "The Traditional Way"
            ```python
            from urllib.parse import parse_qsl, urlencode, urlparse, urlunparse

            parsed = urlparse("https://school.example/clubs?page=2&sort=name")
            query = [(k, v) for k, v in parse_qsl(parsed.query) if k != "page"]
            print(urlunparse(parsed._replace(query=urlencode(query))))
            ```
    """
    if not isinstance(key, str) or key == "":
        raise EasyUrlError("\n\nERROR: key must be a non-empty string.") from None
    _parsed(url)
    # Decode only names for matching; rebuilding parsed pairs changes other values.
    base, fragment_separator, fragment = url.partition("#")
    prefix, query_separator, query = base.partition("?")
    if not query_separator:
        return url
    parts = query.split("&")
    remaining = [part for part in parts if unquote_plus(part.partition("=")[0]) != key]
    if len(remaining) == len(parts):
        return url
    updated_query = "&".join(remaining)
    return (
        prefix
        + ("?" + updated_query if remaining else "")
        + fragment_separator
        + fragment
    )


def get_query_values(url: str, key: str) -> list[str]:
    """
    Return all values for one query parameter, in their original order.

    Args:
        url (str): A full link, including a scheme and host.
        key (str): Non-empty, decoded parameter name, such as `"tag"`.
            Names are case-sensitive.

    Returns:
        list[str]: Decoded values, including repeats and empty strings for
            blank values or parameters without `=`. Returns an empty list
            when the name is absent. Percent escapes are decoded as UTF-8
            with replacement for invalid bytes; `+` becomes a space.
            The link is not changed.

    Raises:
        EasyUrlError: If `url` is not a full link, or `key` is not a
            non-empty string.

    Example:
        === "The Py_simple Way"
            ```python
            from py_simple import get_query_values

            link = "https://school.example/clubs?tag=python&tag=&tag=art+club#list"
            print(get_query_values(link, "tag"))
            ```

        === "The Traditional Way"
            ```python
            from urllib.parse import parse_qsl, urlparse

            link = "https://school.example/clubs?tag=python&tag=&tag=art+club#list"
            pairs = parse_qsl(urlparse(link).query, keep_blank_values=True)
            print([value for name, value in pairs if name == "tag"])
            ```
    """
    if not isinstance(key, str) or key == "":
        raise EasyUrlError("\n\nERROR: key must be a non-empty string.") from None
    parsed = _parsed(url)
    return [
        value
        for name, value in parse_qsl(parsed.query, keep_blank_values=True)
        if name == key
    ]


def get_query_value(url: str, key: str) -> str | None:
    """
    Return the first value for a query parameter, or None if it is absent.

    Args:
        url (str): A full link, including a scheme and host.
        key (str): Non-empty parameter name.

    Returns:
        str | None: The first decoded value, including an empty string for a
        blank value, or None when the parameter is absent.

    Raises:
        EasyUrlError: If `url` is not a full link, or `key` is not a
            non-empty string.

    Example:
        === "The Py_simple Way"
            ```python
            from py_simple import get_query_value

            print(get_query_value("https://school.example/?tag=art&tag=music", "tag"))
            ```

        === "The Traditional Way"
            ```python
            from urllib.parse import parse_qsl, urlparse

            url = "https://school.example/?tag=art&tag=music"
            values = [v for k, v in parse_qsl(urlparse(url).query) if k == "tag"]
            print(values[0] if values else None)
            ```
    """
    values = get_query_values(url, key)
    return values[0] if values else None


def add_query_value(url: str, key: str, value: str) -> str:
    """
    Append a query value without replacing existing values for the key.

    Args:
        url (str): A full link.
        key (str): Non-empty parameter name.
        value (str): Parameter value, including an empty string if needed.

    Returns:
        str: The link with the new value added after existing parameters.

    Raises:
        EasyUrlError: If `url` is not a full link, or `key` or `value`
            is not a string, or `key` is empty.

    Example:
        === "The Py_simple Way"
            ```python
            from py_simple import add_query_value

            print(add_query_value("https://school.example/?tag=art", "tag", "music"))
            ```

        === "The Traditional Way"
            ```python
            from urllib.parse import parse_qsl, urlencode, urlparse, urlunparse

            parsed = urlparse("https://school.example/?tag=art")
            pairs = parse_qsl(parsed.query, keep_blank_values=True)
            pairs.append(("tag", "music"))
            print(urlunparse(parsed._replace(query=urlencode(pairs))))
            ```
    """
    if not isinstance(key, str) or not isinstance(value, str) or key == "":
        raise EasyUrlError(
            "\n\nERROR: key and value must be strings, and key cannot be empty."
        ) from None
    parsed = _parsed(url)
    pairs = parse_qsl(parsed.query, keep_blank_values=True)
    pairs.append((key, value))
    return urlunparse(parsed._replace(query=urlencode(pairs)))


def get_fragment(url: str) -> str:
    """
    Return the fragment identifier (hash anchor) from a link.

    Args:
        url (str): A full link, such as `"https://school.example/clubs#schedule"`.

    Returns:
        str: The fragment part after the hash symbol `#`, such as `"schedule"`.
            Returns an empty string if no fragment is present.

    Raises:
        EasyUrlError: If `url` is not a full link or has an invalid port.

    Example:
        === "The Py_simple Way"
            ```python
            from py_simple import get_fragment

            print(get_fragment("https://school.example/clubs#schedule"))
            # -> "schedule"
            ```

        === "The Traditional Way"
            ```python
            from urllib.parse import urlparse

            print(urlparse("https://school.example/clubs#schedule").fragment)
            ```
    """
    return _parsed(url).fragment


def set_fragment(url: str, fragment: str) -> str:
    """
    Set or update the fragment identifier (hash anchor) on a link.

    Args:
        url (str): A full link.
        fragment (str): The new fragment name (with or without a leading `#`).
            Pass an empty string `""` to remove the fragment.

    Returns:
        str: The link with the fragment set or removed.

    Raises:
        EasyUrlError: If `url` is not a full link, or if `fragment` is not a string.

    Example:
        === "The Py_simple Way"
            ```python
            from py_simple import set_fragment

            print(set_fragment("https://school.example/clubs", "schedule"))
            # -> "https://school.example/clubs#schedule"
            ```

        === "The Traditional Way"
            ```python
            from urllib.parse import urlparse, urlunparse

            parsed = urlparse("https://school.example/clubs")
            print(urlunparse(parsed._replace(fragment="schedule")))
            ```
    """
    if not isinstance(fragment, str):
        raise EasyUrlError("\n\nERROR: fragment must be a string.") from None
    clean_fragment = fragment.lstrip("#")
    parsed = _parsed(url)
    return urlunparse(parsed._replace(fragment=clean_fragment))

