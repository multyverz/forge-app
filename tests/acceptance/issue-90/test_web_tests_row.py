"""Acceptance tests for issue #90: the module map stops saying apps/web has no unit tests.

`docs/architecture.md`'s `apps/web` row has to name the vitest runner the web app has now,
and say why `apps/web` is still outside the changed-line coverage gate. Skipped until the
row no longer carries the old claim, so `main` stays green while the task is open.
"""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from _shared import exists, read  # noqa: E402

ISSUE = 90
OLD_CLAIM = "no unit-test runner"
ARCHITECTURE = "docs/architecture.md"
DOCS = ("README.md", "CONTRIBUTING.md")
VITEST_CONFIG = "apps/web/vitest.config.mts"


def web_row() -> str:
    rows = [line for line in read(ARCHITECTURE).splitlines() if line.startswith("| `apps/web` |")]
    assert len(rows) == 1, "docs/architecture.md has exactly one `apps/web` module-map row"
    return rows[0]


def doc_files() -> list[str]:
    """Every Markdown file under docs/, README.md and CONTRIBUTING.md. Task specs under
    docs/tasks/ quote the old claim on purpose, so they are left out."""
    root = Path(__file__).resolve().parents[3]
    found = sorted(
        str(p.relative_to(root))
        for p in (root / "docs").rglob("*.md")
        if not p.relative_to(root).as_posix().startswith("docs/tasks/")
    )
    assert found, "docs/ has Markdown files to check"
    return [*found, *(d for d in DOCS if exists(d))]


implemented = pytest.mark.skipif(
    OLD_CLAIM in web_row(),
    reason=f"issue #{ISSUE} not implemented yet: the apps/web row still says '{OLD_CLAIM}'",
)


@implemented
def test_old_claim_gone_from_the_docs() -> None:
    offenders = [path for path in doc_files() if OLD_CLAIM in read(path)]
    assert offenders == [], f"'{OLD_CLAIM}' still appears in {offenders}"


@implemented
def test_row_names_the_vitest_runner() -> None:
    row = web_row()
    assert "vitest" in row
    assert VITEST_CONFIG in row
    assert "pnpm --filter @forge/web test" in row
    assert "src/app/apps/ledger/_lib/" in row


@implemented
def test_row_gives_the_coverage_exemption_and_its_reason() -> None:
    row = web_row()
    assert "tools/forge/coverage-gate.sh" in row
    assert "packages/*" in row and "apps/api" in row
    assert "core-team" in row or "core team" in row


def test_named_config_exists() -> None:
    assert exists(VITEST_CONFIG)
    assert '"test": "vitest run"' in read("apps/web/package.json")
