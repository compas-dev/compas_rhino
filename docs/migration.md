# COMPAS 3 migration

This checkout targets Python 3.9+ and the COMPAS `remove-future` development
API. The migration was tested live in Rhino 8.36. Core and bindings now advertise `3.0.0.dev0`, so local editable installs can use
normal dependency resolution. Install the core and binding checkouts together:

```sh
python -m pip install -e ../compas.remove-future-fix -e .
```

Grasshopper also needs the sibling Rhino checkout in the same install command.
Brep's non-Rhino provider is `compas_brep[occ]>=0.5.0.dev0`; it is pip-installable
and discovered through package metadata.

## Changes

- Lightweight `compas.plugins` package entry points replace package scanning.
- `compas_rhino` registers `draw` and `clear` operations for the `"Rhino"`
  context instead of Rhino-specific scene-object classes. Scene objects keep
  their core types, and `Rhino*Object` classes are transient drawing helpers.
- Scene objects no longer accept Rhino-specific options such as `layer`,
  `group`, or `disjoint`. Objects are drawn on the current layer.
- `Pointcloud`, `PlanarRegion`, and `PolygonalSurface` can be drawn.
- Analytic surfaces draw through sampled meshes; native Rhino NURBS surfaces
  remain native in Rhino and Grasshopper.
- Unbounded Hyperbola/Parabola visualization samples parameter range `[-1, 1]`.
- `Scene()` selects the `"Rhino"` context in Rhino scripts and the
  `"Grasshopper"` context inside Grasshopper components, as in COMPAS 2. Pass
  `Scene(context="Rhino")` or `scene.draw(context="Rhino")` to choose it
  explicitly.
- `scene.draw()` no longer redraws the views; call `compas_rhino.redraw()` when
  the views do not update by themselves.

## Validation

`tests/test_compas3.py` exercises all 32 concrete geometry/datastructure drawing
fixtures in the actual host. Running it outside the host skips those tests and
does not validate drawing. Run `pytest tests/test_compas3.py` inside the host's
Python runtime with the core and binding checkouts installed.

`invoke lint`, `invoke build`, `invoke docs`, and the remaining helper tests run
outside the host. Install the `dev` and `docs` extras for tooling. Legacy installer
filesystem tests operate only on temporary directories; no host installation
was changed by the migration checks.

## Remaining limitations

NURBS and Brep factories now return the shared core classes. NURBS data uses
V rows containing U control points, with full mathematical endpoint knots.
Brep tests cover primitive round trips, copy, transformation, topology, and
meshing. Optional kernel operations are not universally implemented: classification
fields unavailable in Rhino raise `NotImplementedError`; three/four-curve NURBS
fills, STEP NURBS import/export, and several Brep healing operations remain gaps.
Legacy backend adapter classes remain available internally and for existing
callers; new code should construct `compas.geometry.NurbsCurve`, `NurbsSurface`,
and `Brep`.

The native Rhino mesh-boolean kernel produced open output for boxes overlapping
with coplanar faces in the tested host. Non-coplanar offset-box volume tests pass.
This limitation is reproducible using RhinoCommon directly.
