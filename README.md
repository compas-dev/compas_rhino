# compas_rhino

[![Made with COMPAS](https://compas.dev/badge.svg)](https://compas.dev/mission-control/#compas_rhino)
[![build](https://github.com/compas-dev/compas_rhino/actions/workflows/build.yml/badge.svg?branch=main)](https://github.com/compas-dev/compas_rhino/actions/workflows/build.yml)
[![PyPI](https://img.shields.io/pypi/v/compas_rhino.svg)](https://pypi.org/project/compas_rhino/)
[![Python versions](https://img.shields.io/pypi/pyversions/compas_rhino.svg)](https://pypi.org/project/compas_rhino/)
[![pip downloads](https://img.shields.io/pypi/dm/compas_rhino)](https://pypi.org/project/compas_rhino/)
[![License](https://img.shields.io/github/license/compas-dev/compas_rhino.svg)](LICENSE)

Rhino integration for the [COMPAS](https://compas.dev/) framework. It converts between COMPAS and RhinoCommon geometry, draws COMPAS scenes in the Rhino document, and implements COMPAS plugins such as Brep operations, mesh Booleans and the RhinoCommon BRep interchange codec.

Until COMPAS 2, this package was part of the `compas` distribution. It now has
its own repository, with its Git history preserved; see [HISTORY.md](HISTORY.md).

## Installation

In a Rhino 8 Python 3 script, add this line at the top:

```python
# r: compas_rhino
```

Outside Rhino:

```bash
pip install compas_rhino
```

Requires COMPAS 3 and Python 3.9 or newer. IronPython is not supported.

See [Installation](https://compas.dev/compas_rhino/latest/installation/) for details and
[Migration](https://compas.dev/compas_rhino/latest/migration/) for what changed since COMPAS 2.

## Documentation

- [Documentation](https://compas.dev/compas_rhino/)
- [Changelog](CHANGELOG.md)
- [COMPAS core](https://compas.dev/compas/)

## Questions and feedback

Ask questions on the [forum](https://forum.compas-framework.org/) and report
bugs on the [issue tracker](https://github.com/compas-dev/compas_rhino/issues).

## Development

```bash
uv sync --group docs
uv run pytest
uv run ruff check .
uv run mkdocs serve
```

Host modules such as `Rhino`, `System`, `rhinoscriptsyntax` and `scriptcontext` come from Rhino; do not install unrelated packages with
these names as substitutes. See [CONTRIBUTING.md](CONTRIBUTING.md) for the
checks and the release process.

## License

MIT; see [LICENSE](LICENSE).
