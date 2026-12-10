# Changelog

## Unreleased

### Added

### Changed

- Rewrite the README with current installation and documentation links, and badges for COMPAS Mission Control, the build, PyPI, Python versions, downloads and the license.

### Removed


## [3.0.0] 2026-12-10

- Remove the legacy installers `compas_rhino.install`, `compas_rhino.uninstall`, `compas_rhino.install_plugin`, `compas_rhino.uninstall_plugin`, `compas_rhino.install_with_pip` and `compas_rhino.print_python_path`, with the installer constants (`INSTALLABLE_PACKAGES`, `SUPPORTED_VERSIONS`, `DEFAULT_VERSION`, `INSTALLED_VERSION`, `INSTALLATION_ARGUMENTS` and the plugin GUIDs) and the private path and bootstrapper helpers. Install `compas_rhino` in Rhino 8 with `# r: compas_rhino` or pip instead.
- Remove `compas_rhino.__all_plugins__`, which COMPAS 3 no longer reads. Plugins are registered through the `compas.plugins` entry points.
- Update the end year of the copyright in `LICENSE` to 2026.
- Rewrite the installation, development and release instructions for the PyPI package and uv, and drop the pre-release development notes.
- Build the docs with MkDocs Material, an API reference from the docstrings, and versions deployed with mike, with the COMPAS logo, favicon and version selector of the COMPAS docs.
- Fix the documented parameter names of `draw_points`, `draw_lines`, `draw_geodesics`, `draw_polylines`, `RhinoBrep.from_cylinder` and `RhinoBrep.from_pipe`.
- Declare `__all__` in `compas_rhino.conversions`, `compas_rhino.geometry`, `compas_rhino.scene`, `compas_rhino.conduits` and the geometry subpackages, listing the names they re-export. Star imports now import only those names.
- Run CI and releases with `compas-actions` v2: lint, tests on Python 3.9 to 3.14, and distribution checks on every pull request; release pull requests from the `prepare release` workflow; publishing to PyPI with trusted publishing, a GitHub release and versioned docs when a release pull request merges.
- Manage the project with uv: dependency groups replace the `dev` and `docs` extras, and `uv.lock` pins the environments. The version is read from `compas_rhino.__version__` and bumped with bump-my-version, starting from `2.15.0`, the version the extracted code reported.
- Serialize core `Brep` objects with native Rhino BReps through the RhinoCommon BRep interchange codec, registered as the `rhino` reader and writer of COMPAS core. The codec writes millimetres, so declare `units="mm"` and read with `brep_json_context(backend="rhino")`. Remove the `brep-serialization` plugins, which core no longer declares.
- Look up the Rhino document when `compas_rhino.objects`, `compas_rhino.layers`, and the scene helpers are called instead of when they are imported, so `Scene()` works inside Grasshopper components, whose proxy document rejects object table access. Purging no longer falls back for Rhino versions without `Purge`.
- Register a detector for the `"Rhino"` context, so `Scene()` selects it in Rhino scripts again, while Grasshopper components get `"Grasshopper"`.
- Draw scenes through `draw` and `clear` operations of the `"Rhino"` context, for the stable scene objects of COMPAS core. The `Rhino*Object` classes become transient drawing helpers, and scene objects no longer take the `layer`, `group`, `disjoint`, or `domain` options.
- Draw analytic surfaces from their tessellation and planar regions from their polygonal surface, using the current core conversions.
- Migrate plugin discovery and scene drawing to the COMPAS 3 development API.
- Add PlanarRegion and PolygonalSurface visualization and host regression tests.
- Add a standalone RhinoCommon codec for COMPAS BRep interchange version 1.
  Its source can run in Rhino 8's embedded Python without importing COMPAS.
- Exchange analytic spheres, cylinders, cones, ring tori, and circular edges
  using native COMPAS geometry data.
- Preserve BRep vertex, edge, and face UUIDs and JSON attributes through RhinoCommon.
- Build versioned, reproducible Rhino 8 interchange ZIPs with a manifest and usage instructions.
- Register mesh Booleans and slicing under the current core extension points, accept NumPy buffers, and remove stale COMPAS 2 plugin registrations from `compas_rhino.geometry`.
- Implement the separate Brep queries of the core Brep contract, Brep copies, bounding boxes, tessellation, and STEP and IGES input and output.
- Register `curve_from_native` and `surface_from_native` through the plugin entry point.

- Extract `compas_rhino` into an independent repository with filtered Git history.
- Restore all package sources and assets from COMPAS `6fb509e1f1a`.
- Add packaging, CI, release scaffolding, development tasks, and documentation.

## Historical changes

The recovered code reports version `2.15.0`. Earlier package changes are retained
in Git history. This repository has not made a standalone release.
