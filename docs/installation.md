# Installation

This package requires Python 3.9+ and COMPAS `>=3.0.0.dev0,<4`.
Rhino features must run inside the application with its Python APIs available.
See [migration notes](migration.md) for tested host versions and API limitations.

## Current development checkout

Core and bindings advertise `3.0.0.dev0`. Resolve the local projects together:

```bash
python -m pip install -e ../compas.remove-future-fix -e ".[dev,docs]"
```

Use the Python executable belonging to the intended environment. For coordinated
profiles and candidate wheel qualification, see the sibling framework repository's
`docs/development.md`. Release installs require publishing the candidate versions.

```bash
invoke test
invoke lint
invoke build
invoke docs
```

Host tests skip outside the application. Run `tests/test_compas3.py` inside the
host to validate drawing and geometry integration. Historical installers and
packaged host assets still require clean-install validation; see `TODO.md`.
Do not substitute similarly named packages for the application's APIs.
