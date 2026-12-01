# Changelog

## Unreleased

- Add a standalone RhinoCommon codec for COMPAS BRep interchange version 1.
  Its source can run in Rhino 8's embedded Python without importing COMPAS.
- Exchange analytic spheres, cylinders, cones, ring tori, and circular edges
  using native COMPAS geometry data.
- Preserve BRep vertex, edge, and face UUIDs and JSON attributes through RhinoCommon.
- Build versioned, reproducible Rhino 8 interchange ZIPs with a manifest and usage instructions.
- Extract `compas_rhino` into an independent repository with filtered Git history.
- Restore all package sources and assets from COMPAS `6fb509e1f1a`.
- Add packaging, CI, release scaffolding, development tasks, and documentation.

## Historical changes

The recovered code reports version `2.15.0`. Earlier package changes are retained
in Git history. This repository has not made a standalone release.
