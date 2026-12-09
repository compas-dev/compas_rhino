# compas_rhino

Rhino integration for the [COMPAS framework](https://compas.dev/compas/).

`compas_rhino` converts geometry between COMPAS and Rhino, provides Rhino-backed
curves, surfaces and Breps for the core geometry API, and draws COMPAS scenes in
Rhino. It requires COMPAS 3 and Python 3.9+, and runs in Rhino 8's CPython.

- [Installation](installation.md)
- [Module guide](modules.md), including the Rhino 8 BRep interchange bundle
- [COMPAS 3 migration](migration.md): what changed since the version bundled with COMPAS 2
- [API Reference](api/compas_rhino.conversions.md)

Until COMPAS 2.x, this package was part of the `compas` distribution. See
[History](history.md) for how it was extracted.
