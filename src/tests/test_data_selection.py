import json
from pathlib import Path

import pytest

from prosiform import source
from prosiform.access import Absent, Outside, Symlinked, read_source
from prosiform.closure import Malformed, OutsideRoot, Unresolvable
from prosiform.data_selection import Selections, Target, pointer, target
from prosiform.limits import FILE_BYTES, FILES, INPUT_BYTES, NESTING, Crossed, in_force
from prosiform.source import Capture, Changed, SourceReads
from prosiform.structured import InvalidStructured, Number


def named(destination: str, document: str = "entry.md") -> Target:
    found = target(document, destination)
    assert found is not None
    return found


@pytest.mark.parametrize(
    ("fragment", "keys"),
    [
        ("/", ("",)),
        ("/empty//name", ("empty", "", "name")),
        ("/dotted.name/02", ("dotted.name", "02")),
        ("/Mixed/reading room", ("Mixed", "reading room")),
        ("/閱讀", ("閱讀",)),
        ("/a~1b/~0c/~01", ("a/b", "~c", "~1")),
    ],
)
def test_pointer_tokens_are_exact(fragment: str, keys: tuple[str, ...]) -> None:
    assert pointer(fragment) == keys


def test_uri_parts_decode_once_before_pointer_escaping() -> None:
    found = named(
        "../notes%23draft%3F%2523%2Ejson#%2F~01%2Fa%7E1b/%252F/%E9%96%B1",
        "docs/entry.md",
    )
    assert found.reference.path == "notes#draft?%23.json"
    assert found.reference.walk == "docs/../notes#draft?%23.json"
    assert found.reference.fragment == "/~01/a~1b/%2F/閱"
    assert found.pointer == ("~1", "a/b", "%2F", "閱")


@pytest.mark.parametrize(
    "destination",
    [
        "policy.json",
        "policy.json#",
        "policy.json#named-anchor",
        "policy.yaml?view=raw#%252Fname",
        "policy.yaml#named%GG",
        "notes.md#/heading",
        "notes.txt#/~",
        "https://example.org/policy.json#/name",
        "//example.org/policy.yaml#%2Fname",
        "#/name",
    ],
)
def test_non_pointer_links_have_no_structured_target(destination: str) -> None:
    assert target("entry.md", destination) is None


@pytest.mark.parametrize(
    "destination",
    [
        "policy.json#/trailing~",
        "policy.json#/bad~2",
        "policy.json#%2fbad~~0",
        "policy.json#/short%2",
        "policy.yaml#/%GG",
        "policy.yaml#/%FF",
        "policy.json?view=raw#/name",
        "policy.json?#/name",
        "pass%2Fpolicy.json#/name",
        "missing%ZZ/policy%2Ejson#/name",
        "bad%ZZ%2Ejson#/name",
        "bad%FF%2Eyaml#/name",
        "bad%ZZ/policy.json/#/name",
        "bad%ZZ/policy.json/%2E#/name",
        "bad%ZZ/policy.json/sub/..#/name",
    ],
)
def test_malformed_data_links_are_refused(destination: str) -> None:
    with pytest.raises(Malformed):
        named(destination)


def test_data_pointer_has_no_empty_or_named_path() -> None:
    for invalid in ("", "heading"):
        with pytest.raises(Malformed):
            pointer(invalid)


@pytest.mark.parametrize("destination", ["/policy.json#/name", "C:/policy.yaml#/name"])
def test_absolute_data_paths_are_refused(destination: str) -> None:
    with pytest.raises(OutsideRoot):
        named(destination)


def test_select_returns_the_exact_typed_subtree(tmp_path: Path) -> None:
    items = [True, False, None, {"Reading Room": "閱讀"}]
    data = {
        "": {
            "dotted.name": {"02": items},
            "a/b": {"~1": None},
            "%2F": "percent",
            "\x00": "control",
        }
    }
    raw = json.dumps(data).encode()
    (tmp_path / "source.json").write_bytes(raw)
    selections = Selections(SourceReads(tmp_path))
    limits = in_force({})
    captures: dict[str, Capture] = {}

    def selected(fragment: str) -> object:
        return selections(named(f"source.json#{fragment}"), limits, captures).value

    assert selected("/") == data[""]
    assert selected("//dotted.name/02") == items
    assert selected("//a~1b/~01") is None
    assert selected("//%252F") == "percent"
    assert selected("//%00") == "control"
    assert captures["source.json"].digest == source.hashed(raw)

    for fragment in ("//dotted.Name", "//dotted.name/2", "//a~1b/missing"):
        with pytest.raises(Unresolvable, match="names no key"):
            selected(fragment)
    for fragment in ("//dotted.name/02/0", "//a~1b/~01/child"):
        with pytest.raises(Unresolvable, match="requires a mapping"):
            selected(fragment)


def test_yaml_selection_preserves_exact_numbers_and_strings(tmp_path: Path) -> None:
    (tmp_path / "policy.yaml").write_text(
        "rules:\n  rate: 1.2345678901234567890123456789\n  '01': 'true'\n"
    )
    selected = Selections(SourceReads(tmp_path))(
        named("policy.yaml#/rules"), in_force({}), {}
    )
    assert selected.value == {
        "rate": Number("1.2345678901234567890123456789"),
        "01": "true",
    }


def test_one_canonical_read_serves_settings_and_bundle_consumers(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    raw = b"review:\n  cap: 2\n  labels: [first, second]\n"
    (tmp_path / "policy.yaml").write_bytes(raw)
    (tmp_path / "sub").mkdir()
    opened: list[str] = []

    def record(
        root: Path,
        path: str,
        *,
        limit: int | None = None,
        observed: list[tuple[str, int, int]] | None = None,
    ) -> bytes:
        opened.append(path)
        return read_source(root, path, limit=limit, observed=observed)

    monkeypatch.setattr(source, "read_source", record)
    reads = SourceReads(tmp_path)
    selections = Selections(reads)
    limits = in_force({FILES: 1, INPUT_BYTES: len(raw)})
    settings = reads.read(
        "policy.yaml",
        walk="policy.yaml",
        chain=("entry.md", "policy.yaml"),
        limits=limits,
        before=0,
    )
    captures = {"policy.yaml": settings.capture}
    cap = selections(named("sub/../policy.yaml#/review/cap"), limits, captures)
    labels = selections(named("./policy.yaml#/review/labels"), limits, captures)
    child_captures: dict[str, Capture] = {}
    child = selections(named("policy.yaml#%2Freview%2Fcap"), limits, child_captures)

    assert cap.value == child.value == Number("2")
    assert labels.value == ["first", "second"]
    assert cap.capture is labels.capture is child.capture is settings.capture
    assert captures == child_captures == {"policy.yaml": settings.capture}
    assert opened == ["policy.yaml"]


def test_cache_hits_verify_walks_and_current_file_identity(tmp_path: Path) -> None:
    policy = tmp_path / "policy.json"
    policy.write_text('{"cap": 2}')
    (tmp_path / "real").mkdir()
    (tmp_path / "alias").symlink_to("real", target_is_directory=True)
    limits = in_force({})
    selections = Selections(SourceReads(tmp_path))
    captures: dict[str, Capture] = {}
    selections(named("policy.json#/cap"), limits, captures)

    with pytest.raises(Absent):
        selections(named("missing/../policy.json#/cap"), limits, captures)
    with pytest.raises(Symlinked):
        selections(named("alias/../policy.json#/cap"), limits, captures)

    (tmp_path / "policy-bak.json").write_text('{"cap": 2}')
    (tmp_path / "policy-bak.json").replace(policy)
    with pytest.raises(Changed, match="changed identity"):
        selections(named("policy.json#/cap"), limits, captures)


def test_a_bound_directory_cannot_change_around_the_same_file(tmp_path: Path) -> None:
    original = tmp_path / "attached"
    replacement = tmp_path / "replacement"
    original.mkdir()
    replacement.mkdir()
    (original / "policy.json").write_text('{"cap": 2}')
    (replacement / "policy.json").hardlink_to(original / "policy.json")
    selections = Selections(SourceReads(tmp_path))
    found = named("attached/policy.json#/cap")
    limits = in_force({})
    captures: dict[str, Capture] = {}
    selections(found, limits, captures)

    original.rename(tmp_path / "original")
    replacement.rename(original)
    with pytest.raises(Changed, match="directory.*changed identity"):
        selections(found, limits, captures)


def test_an_uncached_walk_refuses_missing_and_symbolic_files(tmp_path: Path) -> None:
    (tmp_path / "real.json").write_text('{"cap": 2}')
    (tmp_path / "alias.json").symlink_to("real.json")
    selections = Selections(SourceReads(tmp_path))
    limits = in_force({})
    with pytest.raises(Absent):
        selections(named("missing.json#/cap"), limits, {})
    with pytest.raises(Symlinked):
        selections(named("alias.json#/cap"), limits, {})


def test_a_relative_parent_path_stays_bound_to_the_invocation_directory(
    tmp_path: Path,
) -> None:
    (tmp_path / "policy.json").write_text('{"cap": 2}')
    root = tmp_path / "invocation"
    root.mkdir()
    selected = Selections(SourceReads(root))(
        named("../policy.json#/cap"), in_force({}), {}
    )
    assert selected.value == Number("2")
    assert selected.capture.identity == str(tmp_path / "policy.json")


@pytest.mark.parametrize("absolute", [False, True])
def test_a_capture_walk_has_to_name_its_canonical_path(
    tmp_path: Path, absolute: bool
) -> None:
    (tmp_path / "policy.json").write_text('{"cap": 2}')
    reads = SourceReads(tmp_path)
    with pytest.raises(Outside):
        reads.read(
            str(tmp_path / "policy.json") if absolute else "other.json",
            walk=str(tmp_path / "policy.json") if absolute else "policy.json",
            chain=("entry.md", "policy.json"),
            limits=in_force({}),
            before=0,
        )


def test_lexically_distinct_hard_links_are_distinct_sources(tmp_path: Path) -> None:
    policy = tmp_path / "policy.json"
    policy.write_text('{"cap": 2}')
    (tmp_path / "hard.json").hardlink_to(policy)
    selections = Selections(SourceReads(tmp_path))
    limits = in_force({FILES: 1})
    captures: dict[str, Capture] = {}
    selections(named("policy.json#/cap"), limits, captures)
    with pytest.raises(Crossed) as refused:
        selections(named("hard.json#/cap"), limits, captures)
    assert refused.value.budget == FILES
    assert refused.value.counted == 2


def test_sparse_selection_charges_whole_source_and_other_captures(
    tmp_path: Path,
) -> None:
    raw = b'{"cap":2,"unselected":[1,2,3,4,5,6,7,8,9]}'
    (tmp_path / "policy.json").write_bytes(raw)
    (tmp_path / "entry.md").write_bytes(b"# Entry\n")
    reads = SourceReads(tmp_path)
    selections = Selections(reads)
    found = named("policy.json#/cap")

    with pytest.raises(Crossed) as one:
        selections(found, in_force({FILE_BYTES: len(raw) - 1}), {})
    assert one.value.budget == FILE_BYTES
    assert one.value.counted == len(raw)

    entry = reads.read(
        "entry.md", walk="entry.md", chain=("entry.md",), limits=in_force({}), before=0
    )
    captures = {"entry.md": entry.capture}
    budget = entry.capture.size + len(raw)
    assert selections(found, in_force({INPUT_BYTES: budget}), captures).value == Number(
        "2"
    )

    other_bundle = {"entry.md": entry.capture}
    with pytest.raises(Crossed) as total:
        selections(found, in_force({INPUT_BYTES: budget - 1}), other_bundle)
    assert total.value.budget == INPUT_BYTES
    assert total.value.counted == budget
    assert other_bundle == {"entry.md": entry.capture}


def test_lower_nesting_budget_rechecks_a_parsed_capture(tmp_path: Path) -> None:
    (tmp_path / "policy.json").write_text('{"cap": [[2]]}')
    selections = Selections(SourceReads(tmp_path))
    found = named("policy.json#/cap")
    assert selections(found, in_force({}), {}).value == [[Number("2")]]
    with pytest.raises(InvalidStructured, match="nesting"):
        selections(found, in_force({NESTING: 2}), {})
