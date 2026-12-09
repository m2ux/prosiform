"""Assert each catalogue is the design's codes, and that fixtures state them.

The design linked from the README specifies a prefix for each severity.
Each schema catalogue holds exactly the codes the design names under
that prefix. Each code appears in a corpus fixture.
"""

import re

import pytest
from manifests import CATALOGUES, catalogue, declared_codes, severities
from vocabulary import design_reference, git_ref, git_show

PREFIXES = {"error": "E_", "warning": "W_", "info": "I_"}


def design() -> str:
    branch, path = design_reference()
    return git_show(git_ref(branch), path)


def codes(prefix: str, text: str) -> set[str]:
    """Every code the text carries under one prefix, less each it retires.

    The design records a retired code by name, as a code span the word
    `retires` follows, so the record is read as the retirement it states
    rather than as a declaration.
    """
    named = set(re.findall(rf"\b{prefix}[A-Z][A-Z0-9_]*\b", text))
    retired = set(re.findall(rf"`({prefix}[A-Z][A-Z0-9_]*)` retires\b", text))
    return named - retired


@pytest.mark.parametrize(("severity", "prefix"), sorted(PREFIXES.items()))
def test_a_catalogue_is_the_codes_the_design_declares(
    severity: str, prefix: str
) -> None:
    assert catalogue(severity) == codes(prefix, design())


@pytest.mark.parametrize("severity", sorted(PREFIXES))
def test_every_code_the_design_declares_is_declared_by_a_fixture(
    severity: str,
) -> None:
    unstated = catalogue(severity) - declared_codes(severity)
    assert not unstated, (
        f"no fixture declares {', '.join(sorted(unstated))}, so the corpus "
        f"states nothing about the run that {severity} names"
    )


def test_every_severity_a_diagnostic_may_carry_has_a_catalogue() -> None:
    assert set(severities()) == set(CATALOGUES), (
        "a severity with no catalogue leaves its code closed over nothing"
    )
