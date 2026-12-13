from collections.abc import Generator
import itertools
import string
import uuid

import pytest

from py_simple_package.src.py_simple import (
    generate_coupon_code as public_generate_coupon_code,
    generate_random_hex as root_generate_random_hex,
)
from py_simple_package.src.py_simple.easy_generator import (
    EasyGeneratorError,
    generate_api_key,
    generate_coupon_code,
    generate_otp,
    generate_password,
    generate_pin,
    generate_qr_code,
    generate_random_hex,
    generate_slug,
    generate_username,
    generate_uuid,
    generate_passphrase,
)


@pytest.mark.parametrize(
    "length, uppercase, digits, special",
    [
        (12, 2, 2, 2),
        (16, 3, 3, 3),
        (20, 5, 2, 4),
        (8, 1, 1, 1),
        (4, 0, 0, 0),
    ],
)
def test_generate_password_length(length, uppercase, digits, special):
    password = generate_password(
        length,
        uppercase_chars=uppercase,
        digit_chars=digits,
        special_chars=special,
    )

    assert len(password) == length


@pytest.mark.parametrize(
    "length, uppercase, digits, special",
    [
        (12, 2, 2, 2),
        (16, 3, 3, 3),
        (20, 5, 2, 4),
    ],
)
def test_generate_password_character_counts(length, uppercase, digits, special):
    password = generate_password(
        length,
        uppercase_chars=uppercase,
        digit_chars=digits,
        special_chars=special,
    )

    assert sum(char in string.ascii_uppercase for char in password) == uppercase

    assert sum(char in string.digits for char in password) == digits

    assert sum(char in string.punctuation for char in password) == special

    lowercase = length - (uppercase + digits + special)

    assert sum(char in string.ascii_lowercase for char in password) == lowercase


@pytest.mark.parametrize(
    "length",
    [8, 12, 16, 20],
)
def test_generate_password_no_adjacent_duplicates(length):
    password = generate_password(length)

    assert all(first != second for first, second in itertools.pairwise(password))


@pytest.mark.parametrize(
    "text, expected_slug",
    [
        ("Hello World", "hello-world"),
        ("Fiancé", "fiance"),
        ("What_a!string  name ", "what-a-string-name"),
        ("   spaces at start", "spaces-at-start"),
        ("test-slug", "test-slug"),
    ],
)
def test_generate_slug_passing(text, expected_slug):
    actual_slug = generate_slug(text)

    assert actual_slug == expected_slug


@pytest.mark.parametrize(
    "text",
    [
        "",
        "  ",
        "!!!",
        None,
        456,
        -421.99,
    ],
)
def test_generate_slug_rejects_invalid_string(text):
    with pytest.raises(EasyGeneratorError):
        generate_slug(text)


@pytest.mark.parametrize(
    "data",
    [
        "https://example.com",
        "Hello World",
        "123456789",
        "test@example.com",
    ],
)
def test_generate_qr_code(tmp_path, monkeypatch, data):
    monkeypatch.chdir(tmp_path)

    generate_qr_code(data)

    assert (tmp_path / "qrcode0.png").exists()


@pytest.mark.parametrize(
    "data",
    ["", None],
)
def test_generate_qr_code_rejects_empty_data(data):
    with pytest.raises(EasyGeneratorError):
        generate_qr_code(data)


def test_generate_qr_code_avoids_existing_file(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)

    (tmp_path / "qrcode0.png").touch()

    generate_qr_code("https://example.com")

    assert (tmp_path / "qrcode0.png").exists()
    assert (tmp_path / "qrcode1.png").exists()


def test_generate_qr_code_wraps_generation_error(monkeypatch):
    def fail(*args, **kwargs):
        raise RuntimeError("QR generation failed")

    monkeypatch.setattr(
        "qrcode.make",
        fail,
    )

    with pytest.raises(
        EasyGeneratorError,
        match="QR generation failed",
    ):
        generate_qr_code("hello")


def test_generate_qr_code_wraps_save_error(monkeypatch):
    class BrokenImage:
        def save(self, filename):
            raise OSError(f"Cannot save {filename}")

    monkeypatch.setattr(
        "qrcode.make",
        lambda data: BrokenImage(),
    )

    with pytest.raises(EasyGeneratorError, match="Cannot save qrcode0.png"):
        generate_qr_code("hello")


def test_generate_uuid():
    result = generate_uuid()

    parsed_uuid = uuid.UUID(result)

    assert parsed_uuid.version == 4
    assert str(parsed_uuid) == result


def test_generate_api_key():
    api_key = generate_api_key()

    assert isinstance(api_key, str)
    assert len(api_key) > 0
    assert all(char.isalnum() or char in "-_=" for char in api_key)


def test_generate_api_key_uses_64_bytes(monkeypatch):
    captured = {}

    def fake_token_urlsafe(length):
        captured["length"] = length
        return "fake-api-key"

    monkeypatch.setattr(
        "py_simple_package.src.py_simple.easy_generator.secrets.token_urlsafe",
        fake_token_urlsafe,
    )

    assert generate_api_key() == "fake-api-key"
    assert captured["length"] == 64


@pytest.mark.parametrize(
    "length",
    [4, 5, 6, 8, 10],
)
def test_generate_otp(length):
    otp = generate_otp(length)

    assert len(otp) == length
    assert otp.isdigit()


@pytest.mark.parametrize(
    "length",
    [4, 6, 8, 10],
)
def test_generate_otp_with_letters(length):
    otp = generate_otp(length, with_letters=True)

    assert len(otp) == length
    assert all(char in string.ascii_letters + string.digits for char in otp)


@pytest.mark.parametrize(
    "length",
    [0, 1, 2, 3],
)
def test_generate_otp_rejects_short_length(length):
    with pytest.raises(EasyGeneratorError, match="at least 4"):
        generate_otp(length)


def test_generate_otp_accepts_minimum_length():
    otp = generate_otp(4)

    assert len(otp) == 4
    assert otp.isdigit()


def test_generate_pin_default_length():
    pin = generate_pin()

    assert len(pin) == 4
    assert pin.isdigit()


@pytest.mark.parametrize("length", [1, 4, 6, 8])
def test_generate_pin_length(length):
    pin = generate_pin(length)

    assert len(pin) == length
    assert pin.isdigit()


def test_generate_pin_keeps_leading_zero(monkeypatch):
    digits = iter([0, 4, 2, 9])

    monkeypatch.setattr(
        "py_simple_package.src.py_simple.easy_generator.secrets.randbelow",
        lambda upper_bound: next(digits),
    )

    assert generate_pin(4) == "0429"


@pytest.mark.parametrize("length", [0, -1])
def test_generate_pin_rejects_invalid_length(length):
    with pytest.raises(EasyGeneratorError, match="at least 1"):
        generate_pin(length)


def test_generate_username():
    username = generate_username()
    assert isinstance(username, str)
    assert len(username.split("-")) == 3

    custom_username = generate_username(separator="_")
    assert "_" in custom_username


def test_generate_username_uses_word_pools_and_two_digit_number(monkeypatch):
    choices = iter(["swift", "coder"])

    monkeypatch.setattr(
        "py_simple_package.src.py_simple.easy_generator.secrets.choice",
        lambda options: next(choices),
    )
    monkeypatch.setattr(
        "py_simple_package.src.py_simple.easy_generator.secrets.randbelow",
        lambda upper_bound: 7,
    )

    assert generate_username() == "swift-coder-17"


def test_generate_username_respects_custom_separator(monkeypatch):
    choices = iter(["bright", "dev"])

    monkeypatch.setattr(
        "py_simple_package.src.py_simple.easy_generator.secrets.choice",
        lambda options: next(choices),
    )
    monkeypatch.setattr(
        "py_simple_package.src.py_simple.easy_generator.secrets.randbelow",
        lambda upper_bound: 89,
    )

    assert generate_username(separator="_") == "bright_dev_99"


def test_generate_passphrase_default_shape():
    parts = generate_passphrase().split("-")

    assert len(parts) == 5
    assert all(part.isalpha() for part in parts[:4])
    assert parts[4].isdigit()
    assert 10 <= int(parts[4]) <= 99


@pytest.mark.parametrize("words", [1, 3, 6])
def test_generate_passphrase_word_count(words):
    parts = generate_passphrase(words).split("-")

    assert len(parts) == words + 1


def test_generate_passphrase_capitalizes_and_adds_number(monkeypatch):
    choices = iter(["brave", "river", "calm", "lamp"])
    coin_flips_then_number = iter([1, 0, 1, 0, 37])

    monkeypatch.setattr(
        "py_simple_package.src.py_simple.easy_generator.secrets.choice",
        lambda options: next(choices),
    )
    monkeypatch.setattr(
        "py_simple_package.src.py_simple.easy_generator.secrets.randbelow",
        lambda upper_bound: next(coin_flips_then_number),
    )

    assert generate_passphrase() == "Brave-river-Calm-lamp-47"


def test_generate_passphrase_alternates_adjectives_and_nouns(monkeypatch):
    pools = []

    def fake_choice(options):
        pools.append(options)
        return options[0]

    monkeypatch.setattr(
        "py_simple_package.src.py_simple.easy_generator.secrets.choice",
        fake_choice,
    )

    generate_passphrase(4)

    assert pools[0] == pools[2]
    assert pools[1] == pools[3]
    assert pools[0] != pools[1]


def test_generate_passphrase_respects_custom_separator(monkeypatch):
    choices = iter(["bold", "comet"])
    coin_flips_then_number = iter([0, 0, 89])

    monkeypatch.setattr(
        "py_simple_package.src.py_simple.easy_generator.secrets.choice",
        lambda options: next(choices),
    )
    monkeypatch.setattr(
        "py_simple_package.src.py_simple.easy_generator.secrets.randbelow",
        lambda upper_bound: next(coin_flips_then_number),
    )

    assert generate_passphrase(2, separator="_") == "bold_comet_99"


@pytest.mark.parametrize("words", [0, -1])
def test_generate_passphrase_rejects_invalid_word_count(words):
    with pytest.raises(EasyGeneratorError, match="at least 1"):
        generate_passphrase(words)


def test_generate_coupon_code_uses_readable_alphabet():
    alphabet = set("ABCDEFGHJKLMNPQRSTUVWXYZ23456789")
    code = generate_coupon_code(12)
    assert len(code) == 12
    assert set(code) <= alphabet


def test_generate_coupon_code_adds_prefix():
    code = generate_coupon_code(4, prefix="SAVE")
    prefix, random_part = code.split("-", maxsplit=1)
    assert prefix == "SAVE"
    assert len(random_part) == 4


def test_generate_coupon_code_rejects_short_length():
    with pytest.raises(EasyGeneratorError, match="at least 1"):
        generate_coupon_code(0)


def test_generate_coupon_code_public_import():
    assert public_generate_coupon_code is generate_coupon_code


def test_generate_random_hex_exported_at_root():
    assert root_generate_random_hex is generate_random_hex


def test_generate_random_hex_default_parameters():
    gen = generate_random_hex()
    assert isinstance(gen, Generator)
    results = list(gen)
    assert len(results) == 1
    val = results[0]
    assert len(val) == 16
    assert all(c in string.hexdigits for c in val)


@pytest.mark.parametrize("length", [1, 2, 7, 16, 32, 64])
def test_generate_random_hex_length(length):
    gen = generate_random_hex(length=length, count=1)
    results = list(gen)
    assert len(results) == 1
    assert len(results[0]) == length
    assert all(c in string.hexdigits for c in results[0])


@pytest.mark.parametrize("count", [1, 3, 5])
def test_generate_random_hex_count(count):
    results = list(generate_random_hex(length=8, count=count))
    assert len(results) == count
    assert all(len(item) == 8 for item in results)


def test_generate_random_hex_positional_args():
    results = list(generate_random_hex(12, 2))
    assert len(results) == 2
    assert all(len(item) == 12 for item in results)


def test_generate_random_hex_lazy_iteration():
    gen = generate_random_hex(length=10, count=3)
    first = next(gen)
    assert len(first) == 10
    remaining = list(gen)
    assert len(remaining) == 2


def test_generate_random_hex_uniqueness():
    results = list(generate_random_hex(length=16, count=10))
    assert len(set(results)) == 10


def test_generate_random_hex_mocked(monkeypatch):
    monkeypatch.setattr(
        "py_simple_package.src.py_simple.easy_generator.secrets.token_hex",
        lambda n: "0123456789abcdef",
    )
    results = list(generate_random_hex(length=10, count=2))
    assert results == ["0123456789", "0123456789"]


@pytest.mark.parametrize("length", [0, -1, -10, "16", None, 1.5, False])
def test_generate_random_hex_rejects_invalid_length(length):
    with pytest.raises(EasyGeneratorError, match="at least 1"):
        generate_random_hex(length=length)


@pytest.mark.parametrize("count", [0, -1, -5, "2", None, 2.5, False])
def test_generate_random_hex_rejects_invalid_count(count):
    with pytest.raises(EasyGeneratorError, match="at least 1"):
        generate_random_hex(length=16, count=count)


@pytest.mark.parametrize(
    "kwargs",
    [
        {"pass_length": 0, "uppercase_chars": 0, "digit_chars": 0, "special_chars": 0},
        {"pass_length": -1},
        {"pass_length": 3},
        {"pass_length": True},
        {"pass_length": 2.5},
        {"pass_length": "12"},
        {"uppercase_chars": -1},
        {"digit_chars": -1},
        {"special_chars": -1},
        {"uppercase_chars": True},
        {"digit_chars": 1.5},
        {"special_chars": None},
    ],
)
def test_password_rejects_invalid_counts_before_randomness(monkeypatch, kwargs):
    def unexpected(*args, **kw):
        pytest.fail("invalid counts reached random generation")

    monkeypatch.setattr(
        "py_simple_package.src.py_simple.easy_generator.secrets.choice", unexpected
    )
    monkeypatch.setattr(
        "py_simple_package.src.py_simple.easy_generator.random.shuffle", unexpected
    )
    with pytest.raises(EasyGeneratorError):
        generate_password(**kwargs)


def test_password_does_not_retry_impossible_character_multisets(monkeypatch):
    shuffles = []

    def bounded_shuffle(values):
        shuffles.append(1)
        if len(shuffles) > 3:
            pytest.fail("password generation is stuck reshuffling identical characters")

    monkeypatch.setattr(
        "py_simple_package.src.py_simple.easy_generator.secrets.choice",
        lambda pool: pool[0],
    )
    monkeypatch.setattr(
        "py_simple_package.src.py_simple.easy_generator.random.shuffle", bounded_shuffle
    )
    password = generate_password(8, 0, 0, 0)
    assert len(password) == 8
    assert password.islower()
    assert all(a != b for a, b in itertools.pairwise(password))


@pytest.mark.parametrize(
    "counts", [(1, 0, 0, 0), (8, 8, 0, 0), (8, 0, 8, 0), (8, 0, 0, 8)]
)
def test_password_accepts_single_character_categories(counts):
    length, uppercase, digits, special = counts
    password = generate_password(*counts)
    assert len(password) == length
    assert sum(c in string.ascii_uppercase for c in password) == uppercase
    assert sum(c in string.digits for c in password) == digits
    assert sum(c in string.punctuation for c in password) == special
    assert all(a != b for a, b in itertools.pairwise(password))
