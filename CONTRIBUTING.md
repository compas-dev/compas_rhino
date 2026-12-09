# Contributing

Use Python 3.9 or newer and [uv](https://docs.astral.sh/uv/).

```bash
uv sync --group dev --group docs
uv run pytest
uv run ruff check .
uv run ruff format --check .
uv build && uv run python scripts/verify_distribution.py
uv run mkdocs build --strict
```

Ruff covers tooling, tests and the BRep codec; the rest of the recovered source
is added as it is modernized. `pytest` runs host-independent checks, and tests
that need Rhino skip outside it, so run affected host tests inside Rhino.
`scripts/verify_distribution.py` checks that the wheel and sdist contain every
source file and asset.

Every pull request adds an entry under `## Unreleased` in `CHANGELOG.md`, or
carries the `no changelog` label.

Keep migration changes separate from extraction provenance. Preserve the license,
original authorship, extraction tag and commit maps.

## Releases

1. Run the `prepare release` workflow with `patch`, `minor` or `major`. It opens
   a `release/vX.Y.Z` pull request that bumps the version and the changelog.
2. Merging that pull request runs the checks, publishes to PyPI with trusted
   publishing from the `pypi` environment, creates the GitHub release and
   deploys the versioned docs with mike.
