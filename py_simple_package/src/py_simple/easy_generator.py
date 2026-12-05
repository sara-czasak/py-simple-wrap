"""
easy_generator helps generate things faster.
"""

import os
import random
import re
import secrets
import string
import unicodedata
import uuid
from collections.abc import Generator


class EasyGeneratorError(Exception):
    """
    Raised when a value can't be generated.

    Wraps whatever the underlying operation raises internally (bad
    length/character counts, missing data, qrcode/PIL errors, etc.)
    so py_simple functions can fail with one consistent,
    easy-to-read exception instead of a random builtin or
    library-specific one.

    Args:
        message (str): Human-readable description of what went wrong.
    """

    def __init__(self, message):
        self.message = message
        super().__init__(self.message)


def generate_password(
    pass_length: int = 12,
    uppercase_chars: int = 2,
    digit_chars: int = 2,
    special_chars: int = 2,
) -> str:
    """
    Generates a randomized password of a given length in one call,
    shuffling the character categories and choosing each character while
    excluding the preceding one. Generation does not retry whole passwords.

    Args:
        pass_length (int, optional): Total number of characters in the
            generated password. Defaults to `12`.
        uppercase_chars (int, optional): Number of uppercase letters to
            include. Defaults to `2`.
        digit_chars (int, optional): Number of digits to include.
            Defaults to `2`.
        special_chars (int, optional): Number of punctuation characters
            to include. Defaults to `2`.

    Returns:
        str: The generated password, made up of lowercase letters,
            uppercase letters, digits, and special characters shuffled
            together, with no two identical characters placed next to
            each other. The number of lowercase letters is calculated
            as `pass_length - (uppercase_chars + digit_chars + special_chars)`.

    Raises:
        EasyGeneratorError: If the length is not a positive integer, a category
            count is not a non-negative integer, or category counts exceed
            the length. Booleans are not accepted as counts.

    Example:
        === "The Py_simple Way"
            ```python
            from py_simple import generate_password

            password = generate_password(16, uppercase_chars=3, digit_chars=3, special_chars=3)
            ```

        === "The Traditional Way"
            ```python
            import random
            import secrets
            import string

            pools = (
                [string.ascii_lowercase] * 7
                + [string.ascii_uppercase] * 3
                + [string.digits] * 3
                + [string.punctuation] * 3
            )
            random.SystemRandom().shuffle(pools)
            characters = []
            for pool in pools:
                available = pool.replace(characters[-1], "") if characters else pool
                characters.append(secrets.choice(available))
            password = "".join(characters)
            ```
    """
    counts = {
        "pass_length": pass_length,
        "uppercase_chars": uppercase_chars,
        "digit_chars": digit_chars,
        "special_chars": special_chars,
    }
    for name, count in counts.items():
        minimum = 1 if name == "pass_length" else 0
        if isinstance(count, bool) or not isinstance(count, int) or count < minimum:
            raise EasyGeneratorError(
                f"{name} must be an integer of at least {minimum}."
            )
    lowercase_chars = pass_length - (uppercase_chars + digit_chars + special_chars)
    if lowercase_chars < 0:
        raise EasyGeneratorError("Character counts must not exceed pass_length.")

    pools = (
        [string.ascii_lowercase] * lowercase_chars
        + [string.ascii_uppercase] * uppercase_chars
        + [string.digits] * digit_chars
        + [string.punctuation] * special_chars
    )
    random.SystemRandom().shuffle(pools)
    characters = []
    for pool in pools:
        # Each pool has multiple choices, so excluding the previous character
        # always leaves a valid choice without retrying an impossible shuffle.
        available = pool.replace(characters[-1], "") if characters else pool
        characters.append(secrets.choice(available))
    return "".join(characters)


def generate_slug(text: str) -> str:
    """
    Generates a slug(URL-friendly string) from string.

    Args:
        text (str): The text to be converted to a slug.

    Returns:
        str: A URL-friendly slug.

    Raises:
        EasyGeneratorError: If `str` is empty, or if the
        slug conversion fails.

    Example:
        === "The Py_simple Way"
            ```python
            from py_simple import generate_slug

            text = "Hello This-Becomes_A slug"
            slug = generate_slug(text)
            print(slug)  # 'hello-this-becomes-a-slug'
            ```

        === "The Traditional Way"
            ```python
            import re
            import unicodedata

            text = "Hello This-Becomes_A slug"

            normalized = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode("ascii")
            lowercased = normalized.lower()
            slug = re.sub(r"[^a-z0-9]+", "-", lowercased).strip("-")
            print(slug)
            ```
    """
    if not isinstance(text, str):
        raise EasyGeneratorError("You need to provide a string.")
    normalized_text = (
        unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode("ascii")
    )
    lowercased_text = normalized_text.lower()
    slug = re.sub(r"[^a-z0-9]+", "-", lowercased_text).strip("-")
    if not slug:
        raise EasyGeneratorError("This string has no valid characters to convert.")
    return slug


def generate_qr_code(data_to_encode: str) -> None:
    """
    Generates a QR code image from the given data and saves it to disk
    in one call, handling the qrcode image creation and non-overwriting
    filename selection every QR code generator needs.

    Args:
        data_to_encode (str): The text or data to encode in the QR
            code (e.g. a URL, message, or other string).

    Returns:
        None: The QR code is saved directly to disk as
            `qrcode{num}.png`, where `num` is the smallest
            non-negative integer that does not collide with an
            existing file in the current directory.

    Raises:
        EasyGeneratorError: If `data_to_encode` is empty, or if the
            QR code image can't be created or saved (e.g. an
            underlying qrcode/PIL error).

    Example:
        === "The Py_simple Way"
            ```python
            from py_simple import generate_qr_code

            generate_qr_code("[https://example.com](https://example.com)")
            ```

        === "The Traditional Way"
            ```python
            import qrcode
            import os

            data = "[https://example.com](https://example.com)"
            img = qrcode.make(data)

            num = 0
            while os.path.exists(f'qrcode{num}.png'):
                num += 1
            img.save(f'qrcode{num}.png')
            ```
    """
    if not data_to_encode:
        raise EasyGeneratorError("You need to provide some data to encode")
    try:
        import qrcode

        img = qrcode.make(data_to_encode)
        num = 0
        good_filename = False
        while not good_filename:
            if os.path.exists(f"qrcode{num}.png"):
                num += 1
            else:
                good_filename = True
        img.save(f"qrcode{num}.png")
    except Exception as e:
        raise EasyGeneratorError(f"\n\n\nERROR: {e}")


def generate_uuid() -> str:
    """
    Generates a random UUID (version 4) as a string in one call, so
    you don't need to import `uuid` and remember which version to use.

    Returns:
        str: A randomly generated UUID, formatted as the standard
            `8-4-4-4-12` hex string (e.g.
            `"3f2504e0-4f89-11d3-9a0c-0305e82c3301"`).

    Example:
        === "The Py_simple Way"
            ```python
            from py_simple import generate_uuid

            result = generate_uuid()  # -> "3f2504e0-4f89-11d3-9a0c-0305e82c3301"
            ```

        === "The Traditional Way"
            ```python
            import uuid

            result = str(uuid.uuid4())
            ```
    """
    return str(uuid.uuid4())


def generate_api_key() -> str:
    """
    Generates a secure, random, URL-safe API key in one call, using
    Python's `secrets` module so the result is safe for tokens,
    API keys, and other security-sensitive values.

    Returns:
        str: A random, URL-safe text string suitable for use as an
            API key or access token.

    Example:
        === "The Py_simple Way"
            ```python
            from py_simple import generate_api_key

            key = generate_api_key()
            ```

        === "The Traditional Way"
            ```python
            import secrets

            key = secrets.token_urlsafe(64)
            ```
    """
    return secrets.token_urlsafe(64)


def generate_otp(length: int = 4, with_letters: bool = False) -> str:
    """
    Generates a random one-time password (OTP) code of a given length
    in one call, handling the character-pool selection every OTP
    generator needs.

    Args:
        length (int, optional): Number of characters in the generated
            code. Defaults to `4`.
        with_letters (bool, optional): If `True`, the code is drawn
            from both letters and digits. If `False`, the code is
            digits only. Defaults to `False`.

    Returns:
        str: The generated OTP code.

    Example:
        === "The Py_simple Way"
            ```python
            from py_simple import generate_otp

            code = generate_otp(6, with_letters=True)
            ```

        === "The Traditional Way"
            ```python
            import random
            import string

            length = 6
            otp_chars = string.ascii_letters + string.digits
            code = "".join(random.choice(otp_chars) for _ in range(length))
            ```
    """
    otp = ""
    if length >= 4:
        if with_letters:
            otp_chars = string.ascii_letters + string.digits
            for i in range(length):
                otp += str(secrets.choice(otp_chars))
        else:
            for i in range(length):
                otp += str(secrets.randbelow(10))
        return otp
    else:
        raise EasyGeneratorError("\n\n\nERROR: OTP length must be at least 4") from None


def generate_pin(length: int = 4) -> str:
    """
    Generates a numeric PIN code of a chosen length in one call.

    Args:
        length (int, optional): Number of digits in the generated PIN.
            Defaults to `4`.

    Returns:
        str: A numeric PIN string that keeps leading zeros when they
            are generated.

    Raises:
        EasyGeneratorError: If `length` is less than 1.

    Example:
        === "The Py_simple Way"
            ```python
            from py_simple import generate_pin

            pin = generate_pin(6)
            ```

        === "The Traditional Way"
            ```python
            import secrets

            pin = "".join(str(secrets.randbelow(10)) for _ in range(6))
            ```
    """
    if length < 1:
        raise EasyGeneratorError("\n\n\nERROR: PIN length must be at least 1") from None

    return "".join(str(secrets.randbelow(10)) for _ in range(length))


def generate_username(separator: str = "-") -> str:
    """
    Generates a random, friendly username using a combination of a random
    adjective, noun, and number, handling the word-pool selection in one call.

    Args:
        separator (str, optional): The character used to separate words
            in the username. Defaults to `-`.

    Returns:
        str: A randomly generated username string (e.g., "swift-coder-42").

    Example:
        === "The Py_simple Way"
            ```python
            from py_simple import generate_username

            username = generate_username(separator="_")
            ```

        === "The Traditional Way"
            ```python
            import random

            adjectives = ["swift", "clever", "brave", "calm"]
            nouns = ["coder", "hacker", "ninja", "wizard"]
            username = f"{random.choice(adjectives)}_{random.choice(nouns)}_{random.randint(10, 99)}"
            ```
    """
    adjectives = ["swift", "clever", "brave", "calm", "bright", "cool"]
    nouns = ["coder", "hacker", "ninja", "wizard", "geek", "dev"]

    adj = secrets.choice(adjectives)
    noun = secrets.choice(nouns)
    num = secrets.randbelow(90) + 10  # 2-digit number between 10 and 99

    return f"{adj}{separator}{noun}{separator}{num}"


def generate_passphrase(words: int = 4, separator: str = "-") -> str:
    """
        Generates a random, easy-to-remember passphrase in one call, like
        "Brave-river-Calm-lamp-47". It is the readable counterpart to
        `generate_password`: words alternate between adjectives and nouns,
        each one is randomly capitalized, and a 2-digit number is added at
        the end, all picked with the `secrets` module.

        For high-security needs, prefer `generate_password`, or ask for more
        words: each extra word makes the passphrase stronger.

        Args:
            words (int, optional): Number of words in the passphrase, not
                counting the number at the end. Defaults to `4`.
            separator (str, optional): The character placed between words.
                Defaults to `-`.

        Returns:
            str: The generated passphrase (e.g., "Brave-river-Calm-lamp-47").

        Raises:
            EasyGeneratorError: If `words` is less than 1.

        Example:
            === "The Py_simple Way"
    ```python
                from py_simple import generate_passphrase

                passphrase = generate_passphrase(separator="_")
    ```

            === "The Traditional Way"
    ```python
                import secrets

                adjectives = ["brave", "calm", "bright", "quick"]
                nouns = ["river", "lamp", "cloud", "stone"]

                words = []
                for i in range(4):
                    word = secrets.choice(adjectives if i % 2 == 0 else nouns)
                    if secrets.randbelow(2):
                        word = word.capitalize()
                    words.append(word)
                words.append(str(secrets.randbelow(90) + 10))
                passphrase = "_".join(words)
    ```
    """
    if words < 1:
        raise EasyGeneratorError(
            "\n\n\nERROR: Passphrase must have at least 1 word"
        ) from None

    adjectives = [
        "brave",
        "calm",
        "bright",
        "quick",
        "gentle",
        "happy",
        "clever",
        "silent",
        "wild",
        "bold",
        "lucky",
        "sunny",
        "swift",
        "proud",
        "fresh",
        "cozy",
        "jolly",
        "eager",
        "humble",
        "noble",
    ]
    nouns = [
        "river",
        "lamp",
        "cloud",
        "stone",
        "tiger",
        "maple",
        "ocean",
        "forest",
        "rocket",
        "garden",
        "falcon",
        "harbor",
        "island",
        "comet",
        "willow",
        "pebble",
        "lantern",
        "meadow",
        "panda",
        "candle",
    ]

    passphrase_words = []
    for i in range(words):
        word = secrets.choice(adjectives if i % 2 == 0 else nouns)
        if secrets.randbelow(2):
            word = word.capitalize()
        passphrase_words.append(word)

    number = secrets.randbelow(90) + 10  # 2-digit number between 10 and 99
    passphrase_words.append(str(number))

    return separator.join(passphrase_words)


def generate_coupon_code(length: int = 8, prefix: str = "") -> str:
    """
    Generates a short coupon code made of uppercase letters and digits.

    Characters that are easy to mix up (0, O, 1, and I) are left out, so
    a code is easier to read aloud or type from a receipt.

    Args:
        length (int, optional): How many random characters to add after
            the prefix. Defaults to `8`.
        prefix (str, optional): Text placed at the start of the code,
            such as `"SAVE"`. Defaults to an empty string.

    Returns:
        str: The coupon code, for example `"SAVE-K7MNP2QX"`. A hyphen is
            added between the prefix and the random part when a prefix
            is given.

    Raises:
        EasyGeneratorError: If `length` is less than 1.

    Example:
        === "The Py_simple Way"
            ```python
            from py_simple import generate_coupon_code

            code = generate_coupon_code(prefix="SAVE")
            ```

        === "The Traditional Way"
            ```python
            import secrets

            alphabet = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"
            random_part = "".join(secrets.choice(alphabet) for _ in range(8))
            code = f"SAVE-{random_part}"
            ```
    """
    if length < 1:
        raise EasyGeneratorError(
            "\n\n\nERROR: Coupon code length must be at least 1"
        ) from None

    alphabet = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"
    random_part = "".join(secrets.choice(alphabet) for _ in range(length))
    if prefix:
        return f"{prefix}-{random_part}"
    return random_part


def generate_random_hex(
    length: int = 16,
    count: int = 1,
) -> Generator[str, None, None]:
    """
    Generates random hexadecimal strings of a chosen length in one call,
    yielding each value lazily from a generator.

    Args:
        length (int, optional): Number of hexadecimal characters in each
            generated string. Defaults to `16`.
        count (int, optional): Number of hexadecimal strings to generate.
            Defaults to `1`.

    Returns:
        Generator[str, None, None]: A generator yielding `count` random
            hexadecimal strings, each of length `length`.

    Raises:
        EasyGeneratorError: If `length` is less than 1, or `count` is less
            than 1.

    Example:
        === "The Py_simple Way"
            ```python
            from py_simple import generate_random_hex

            for hex_val in generate_random_hex(length=16, count=3):
                print(hex_val)
            ```

        === "The Traditional Way"
            ```python
            import secrets


            def generate_random_hex(length=16, count=1):
                for _ in range(count):
                    yield secrets.token_hex((length + 1) // 2)[:length]


            for hex_val in generate_random_hex(length=16, count=3):
                print(hex_val)
            ```
    """
    if not isinstance(length, int) or isinstance(length, bool) or length < 1:
        raise EasyGeneratorError("\n\n\nERROR: Hex length must be at least 1") from None

    if not isinstance(count, int) or isinstance(count, bool) or count < 1:
        raise EasyGeneratorError("\n\n\nERROR: Count must be at least 1") from None

    def _generate() -> Generator[str, None, None]:
        for _ in range(count):
            yield secrets.token_hex((length + 1) // 2)[:length]

    return _generate()
