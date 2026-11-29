"""Read complete title names and distinguish local selector requests."""

PICK = "?"


def read(text: str | None) -> frozenset[str]:
    """Normalize a decoded list of complete preset names.

    Literal commas separate names; whitespace is trimmed, case is folded,
    and empty names and repetitions are discarded. The resulting set has
    no selection order.
    """
    if text is None:
        return frozenset()
    return frozenset(
        name.casefold() for part in text.split(",") if (name := part.strip())
    )


def picks(tags: frozenset[str]) -> bool:
    """Whether a normalized list contains a bare or named selector request."""
    return any(name.startswith(PICK) for name in tags)


def names(tags: frozenset[str]) -> frozenset[str]:
    """The ordinary title names, excluding the selector namespace `picks` reads."""
    return frozenset(name for name in tags if not name.startswith(PICK))


def single_line(text: str) -> bool:
    """Whether one name is nonblank, printable and written on one line."""
    return bool(text.strip()) and not any(
        char in "\u0085\u2028\u2029"
        or ord(char) < 32
        or 127 <= ord(char) <= 159
        or 0xD800 <= ord(char) <= 0xDFFF
        or ord(char) in (0xFFFE, 0xFFFF)
        for char in text
    )
