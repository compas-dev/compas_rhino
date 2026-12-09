# Installation

`compas_rhino` requires Python 3.9+ and COMPAS 3.

## In Rhino 8

Add a requirements comment at the top of a Python 3 script in the Rhino Script
Editor, or in a Grasshopper Python 3 component:

```python
# r: compas_rhino
```

Rhino installs the package and its dependencies, including `compas`, from PyPI
the first time the script runs. IronPython is not supported.

## Outside Rhino

```bash
pip install compas_rhino
```

The Rhino-specific modules import `Rhino`, `scriptcontext` and
`rhinoscriptsyntax`, which only exist inside Rhino. Do not install unrelated
packages with these names as substitutes.

## Development

```bash
git clone https://github.com/compas-dev/compas_rhino.git
cd compas_rhino
uv sync --group dev --group docs
uv run pytest
uv run mkdocs serve
```

Tests that need Rhino skip outside the application. Run `tests/test_compas3.py`
inside Rhino to check drawing and geometry integration.
