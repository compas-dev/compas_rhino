# Deferred migration work

## Release and installation

- Validate clean host installations and upgrades through Rhino 8's package
  manager, and the packaged assets.
- Validate additional host versions with Python 3.9+.

## Remaining API and documentation work

- Expand the operation-level backend tests beyond the cases in
  `tests/test_compas3.py`; see [migration notes](docs/migration.md) for gaps.
- Migrate the archived Sphinx guides to the docs, and add docstrings to the undocumented API.
- Expand Ruff coverage to restored sources as they are modernized.
- Complete optional NURBS fills/STEP operations and Brep healing/classification.
- Define compound solids with nested cavity shells; current topology exposes
  connected native shells and independently closed components.
- Audit historical installer defaults and the dependency on GH assets.
