import json
from decimal import Decimal

import pytest

from prosiform.diagnostics import INVALID_USAGE, Location, RelatedLocation
from prosiform.limits import FILE_BYTES, NESTING, RESOURCE_LIMIT, SCALAR_DIGITS
from prosiform.source import INVALID_ENCODING
from prosiform.structured import InvalidStructured, Number, Value, read


def parsed(text: str, suffix: str = "json", *, depth: int = NESTING.default) -> Value:
    return read(
        text.encode(),
        file=f"policy.{suffix}",
        max_bytes=FILE_BYTES.default,
        max_depth=depth,
    )


def test_collections_preserve_order_and_scalar_types() -> None:
    from_yaml = parsed(
        "'02': [true, null, [], {}, {résumé: 閱讀}]\nplain: 2026-12-19\n", "yaml"
    )
    from_json = parsed(
        r'{"02":[true,null,[],{},{"résumé":"閱讀"}],"plain":"2026-12-19"}'
    )
    assert (
        from_yaml
        == from_json
        == {
            "02": [True, None, [], {}, {"résumé": "閱讀"}],
            "plain": "2026-12-19",
        }
    )
    assert isinstance(from_json, dict)
    assert tuple(from_json) == ("02", "plain")


@pytest.mark.parametrize(
    ("yaml", "json_token"),
    [
        (
            "0.123456789012345678901234567890123456789",
            "0.123456789012345678901234567890123456789",
        ),
        (
            "-98765432123456789012345678901234567890",
            "-98765432123456789012345678901234567890",
        ),
        ("+.031E+003", "0.031e+003"),
        ("-00012.", "-12.0"),
        ("+00017", "17"),
        ("0xdeadbeef", "3735928559"),
        ("0o17", "15"),
        ("!!float 0007", "7"),
    ],
)
def test_exact_yaml_numbers_round_trip_through_strict_json(
    yaml: str, json_token: str
) -> None:
    value = parsed(yaml, "yaml")
    assert isinstance(value, Number)
    assert value.token == json_token
    assert json.loads(value.token, parse_float=Decimal, parse_int=Decimal) == Decimal(
        json_token
    )
    round_trip = parsed(value.token)
    assert isinstance(round_trip, Number)
    assert round_trip == value and round_trip.token == value.token


def test_numbers_compare_exactly_without_an_exponent_range() -> None:
    exponent = "9" * 5500
    value = parsed(f"1.5e{exponent}", "yaml")
    assert isinstance(value, Number)
    assert value.token == f"1.5e{exponent}"
    assert value == parsed(f"1.500e+000{exponent}")
    assert value != parsed(f"1.5001e{exponent}")
    assert parsed("1") == parsed("10e-1", "yaml")
    assert parsed("-0e999999999999999999999") == parsed("0.0")
    assert parsed("1") != parsed("true")
    assert parsed("0") != parsed("false")


def test_json_surrogate_pairs_decode_to_unicode_scalars() -> None:
    assert parsed(r'{"\uD834\uDD1E": "\uD83D\uDE42"}') == {"𝄞": "🙂"}


@pytest.mark.parametrize("name", ['"<<"', "!!str <<"])
def test_yaml_merge_spelling_can_be_a_literal_string_key(name: str) -> None:
    assert parsed(f"{name}: data\n", "yaml") == parsed('{"<<":"data"}')


def test_large_decimal_integer_keeps_its_original_digits() -> None:
    digits = "1234567890" * 500
    for suffix in ("yaml", "json"):
        value = parsed(digits, suffix)
        assert isinstance(value, Number)
        assert value.token == digits


@pytest.mark.parametrize(
    ("suffix", "text", "first", "second"),
    [
        ("json", '{\n"a":{\n"key":true,"k\\u0065y":false}}', (3, 1), (3, 12)),
        ("yaml", "a:\n  key: null\n  'key': 1\n", (2, 3), (3, 3)),
    ],
)
def test_duplicates_name_both_occurrences(
    suffix: str, text: str, first: tuple[int, int], second: tuple[int, int]
) -> None:
    with pytest.raises(InvalidStructured) as refused:
        parsed(text, suffix)
    file = f"policy.{suffix}"
    diagnostic = refused.value.diagnostic
    assert diagnostic.location == Location(file, *second)
    assert diagnostic.related == (
        RelatedLocation(file, *first, "first key occurrence"),
    )
    assert "duplicate" in diagnostic.message


@pytest.mark.parametrize(
    ("suffix", "text", "message"),
    [
        ("yaml", "1: true", "must be a string"),
        ("yaml", "[a]: true", "must be a string"),
        ("yaml", "some: !something a", "tag"),
        ("yaml", "key: !!timestamp 2026-12-19", "tag"),
        ("yaml", "left: &a [1]\nright: *a", "aliases"),
        ("yaml", "<<: {a: 3}", "merge keys"),
        ("yaml", "---\nnull\n---\n[]", "one YAML"),
        ("yaml", "# No document\n", "one YAML"),
        ("yaml", "cap: .NaN", "non-finite"),
        ("yaml", "-.Inf", "non-finite"),
        ("yaml", r'key: "\U00110000"', "invalid Unicode"),
        ("json", "a: 1", "Expecting value"),
        ("json", "{a: 1}", "object key"),
        ("json", "{'a': 1}", "object key"),
        ("json", '{"a" 1}', "after the JSON object key"),
        ("json", '[{"a": 1] }', "expected ',' or"),
        ("json", "[1,]", "Expecting value"),
        ("json", '{"a":1,}', "object key"),
        ("json", '{"a": NaN}', "non-finite"),
        ("json", "Infinity", "non-finite"),
        ("json", "[-Infinity]", "non-finite"),
        ("json", "012", "one JSON value"),
        ("json", "+1", "Expecting value"),
        ("json", "1.", "one JSON value"),
        ("json", "{} []", "one JSON value"),
        ("json", "# comment\n[]", "Expecting value"),
        ("json", r'{"key":"\uD800"}', "invalid Unicode"),
        ("json", r'{"\uDC00":1}', "invalid Unicode"),
    ],
)
def test_sources_fail_with_a_location(suffix: str, text: str, message: str) -> None:
    with pytest.raises(InvalidStructured) as refused:
        parsed(text, suffix)
    diagnostic = refused.value.diagnostic
    assert diagnostic.code == INVALID_USAGE
    assert message in diagnostic.message
    assert diagnostic.location is not None
    assert diagnostic.location.file == f"policy.{suffix}"
    assert diagnostic.location.line >= 1 and diagnostic.location.column >= 1


def test_invalid_utf8_is_located_in_characters() -> None:
    with pytest.raises(InvalidStructured) as refused:
        read(
            b'[\n "\xc3\xa9\xff"]',
            file="policy.json",
            max_bytes=100,
            max_depth=2,
        )
    assert refused.value.diagnostic.code == INVALID_ENCODING
    assert refused.value.diagnostic.location == Location("policy.json", 2, 4)


@pytest.mark.parametrize("line_break", ["\n", "\r\n", "\r"])
@pytest.mark.parametrize("suffix", ["yaml", "json"])
def test_error_coordinates_follow_physical_lines(suffix: str, line_break: str) -> None:
    payload = '{\n "key":null,\n "key":true\n}'
    with pytest.raises(InvalidStructured) as refused:
        parsed(payload.replace("\n", line_break), suffix)
    assert refused.value.diagnostic.location == Location(f"policy.{suffix}", 3, 2)


@pytest.mark.parametrize("suffix", ["yaml", "json"])
def test_nesting_budget_names_the_collection_that_crosses(suffix: str) -> None:
    payload = '[\n [{"a": null}]]'
    assert parsed(payload, suffix, depth=3) == [[{"a": None}]]
    with pytest.raises(InvalidStructured) as refused:
        parsed(payload, suffix, depth=2)
    diagnostic = refused.value.diagnostic
    assert diagnostic.code == RESOURCE_LIMIT
    assert diagnostic.location == Location(f"policy.{suffix}", 2, 3)
    assert "nesting" in diagnostic.message


@pytest.mark.parametrize("suffix", ["yaml", "json"])
def test_configured_nesting_is_not_the_interpreter_stack(suffix: str) -> None:
    depth = 1100
    node = parsed("[" * depth + "null" + "]" * depth, suffix, depth=depth)
    for _ in range(depth):
        assert isinstance(node, list) and len(node) == 1
        node = node[0]
    assert node is None


@pytest.mark.parametrize("suffix", ["yaml", "json"])
def test_quadratic_exponent_notation_has_a_work_bound(suffix: str) -> None:
    payload = "1e" + "9" * (SCALAR_DIGITS - 1)
    with pytest.raises(InvalidStructured) as refused:
        parsed(payload, suffix)
    assert refused.value.diagnostic.code == RESOURCE_LIMIT
    assert str(SCALAR_DIGITS) in refused.value.diagnostic.message


def test_byte_budget_precedes_decoding() -> None:
    with pytest.raises(InvalidStructured) as refused:
        read(b"\xff\xff", file="policy.json", max_bytes=1, max_depth=2)
    assert refused.value.diagnostic.code == RESOURCE_LIMIT
    assert refused.value.diagnostic.location == Location("policy.json", 1, 1)
    assert "file-bytes" in refused.value.diagnostic.message
