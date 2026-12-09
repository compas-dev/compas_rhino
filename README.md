# compas_rhino

Rhino integration for the COMPAS framework.

Until COMPAS 2, this package was part of the `compas` distribution. It was
extracted with its Git history before its removal in `7e009ac0dd6`; see
[HISTORY.md](HISTORY.md) for provenance.

## Installation

In Rhino 8, add `# r: compas_rhino` at the top of a Python 3 script. Elsewhere:

```bash
pip install compas_rhino
```

Requires COMPAS 3 and Python 3.9+. IronPython is not supported. See the
[documentation](https://compas.dev/compas_rhino/) and the
[migration notes](docs/migration.md) for what changed since COMPAS 2.

The [Rhino 8 BRep interchange bundle](docs/modules.md#brep-interchange) runs in
Rhino's embedded CPython. It exchanges plain BRep JSON with an external
COMPAS 3 process, including the OCC codec.

## Development

```bash
uv sync --group dev --group docs
uv run pytest
uv run ruff check .
uv run mkdocs serve
```

Host modules such as `Rhino`, `System`, `rhinoscriptsyntax` and `scriptcontext`
come from Rhino. Do not install unrelated packages with these names as substitutes.

## Repository layout

- `src/compas_rhino`: original integration code and assets.
- `tests`: host-independent behavior checks and optional host smoke tests.
- `docs`: standalone MkDocs documentation.
- `archive/compas-docs`: host-specific documentation recovered from COMPAS.
- `provenance`: original blob inventory and original-to-filtered commit maps.

See [CONTRIBUTING.md](CONTRIBUTING.md) for checks and releases.

## License

MIT. The original COMPAS Association copyright notice is preserved in [LICENSE](LICENSE).
