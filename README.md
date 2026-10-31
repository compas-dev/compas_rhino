# compas_rhino

Rhino integration for the COMPAS framework.

This standalone repository preserves the package from COMPAS immediately before
its removal in `7e009ac0dd6`. The extraction baseline is preserved in Git history; the working sources now
include the COMPAS 3 migration. See [HISTORY.md](HISTORY.md) for provenance and history mapping.

## Status and compatibility

This checkout targets the COMPAS 3 development API and Python 3.9+.
Live scene regression tests have been run in Rhino 8.36.
See [the migration notes](docs/migration.md) for tested coverage and remaining
limitations. Core and bindings advertise `3.0.0.dev0`; resolve their local
editable checkouts together with `python -m pip install -e ../compas.remove-future-fix -e .`.
Grasshopper also needs `-e ../compas_rhino`. Use the coordinated development
profiles in the sibling `compas_framework` repository when working across packages.

Use an explicit scene context (`"Rhino"`).
IronPython is unsupported. Existing legacy installers are retained for historical
host assets; use pip for Python package installation.

The [Rhino 8 BRep interchange bundle](docs/modules.md#brep-interchange) runs in
Rhino's embedded CPython. It exchanges plain BRep JSON with an external
COMPAS 3 process, including the OCC codec.

## Development installation

```bash
python -m pip install -e ".[dev,docs]"
invoke test
invoke lint
invoke build
invoke docs
```

Use a clean, disposable environment. COMPAS 2.x also bundles these integration
modules; install the standalone integrations after COMPAS and recreate the
environment when switching versions rather than uninstalling overlapping packages. For development against a local COMPAS checkout, install
that checkout editable first, provided its API matches the dependency constraint.
See the migration notes for host-specific limitations and validation commands.

Host modules such as `Rhino`, `Grasshopper`, `System`, `rhinoscriptsyntax`,
`scriptcontext`, `bpy`, and `mathutils` come from the host application. Do not
install unrelated packages with these names as substitutes.

## Repository layout

- `src/compas_rhino`: original integration code and assets.
- `tests`: host-independent behavior checks and optional host smoke tests.
- `docs`: standalone MkDocs documentation.
- `archive/compas-docs`: host-specific documentation recovered from COMPAS.
- `provenance`: original blob inventory and original-to-filtered commit maps.

See [CONTRIBUTING.md](CONTRIBUTING.md) for checks and release setup.

## License

MIT. The original COMPAS Association copyright notice is preserved in [LICENSE](LICENSE).
