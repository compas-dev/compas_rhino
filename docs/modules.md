# Modules

The recovered integration includes:

- `compas_rhino.conversions`: Convert geometry between COMPAS and Rhino.
- `compas_rhino.geometry`: Rhino-backed curves, surfaces, Breps, and geometry operations.
- `compas_rhino.scene`: Draw COMPAS geometry and datastructures in Rhino.
- `compas_rhino.conduits`: Display geometry through Rhino display conduits.
- `compas_rhino.drawing`: Low-level drawing helpers.
- `compas_rhino.objects`: Rhino document object utilities.
- `compas_rhino.layers`: Layer management.
- `compas_rhino.install`: Historical host installation helpers.

Host modules require the corresponding application APIs. Source docstrings and
the archived COMPAS API pages remain available in the repository. Automated API
rendering is deferred until the host imports and docstrings are migrated.

## BRep interchange

The `brep_codec` subpackage reads and writes validated `compas.brep.interchange`
version 1 data using RhinoCommon. It supports millimetres, model and UV
comparison tolerances of `1e-7`, and coincident edge and UV-trim parameter
intervals. Verified cases include straight-edged planar solids and faces with
holes, nested cavity shells, and individually trimmed rational NURBS faces.
The codec can rechart uniform U-periodic surfaces to preserve seam-crossing
trims, reconstruct two opposing trims on a shared seam edge, and retain a
singular UV trim at a pole.

Build the standalone bundle from the repository checkout.

```sh
python scripts/build_brep_codec_bundle.py
```

The command writes `dist/compas-rhino8-brep-codec-1.0.0.zip`. Pass
`--output-dir` to choose a different directory. The bundle version tracks
this distribution independently of the wire schema version. Its manifest
contains the versions and SHA-256 digests of the codec, license, and readme.

Unzip the bundle and place your script beside the `brep_codec` directory.
Run it with Python 3 in Rhino 8's ScriptEditor and import `brep_codec`
directly. The bundled readme includes a file exchange example. Validate
incoming interchange JSON in the external COMPAS 3 process before sending
it to Rhino. The Rhino codec checks supported features and whether
reconstruction succeeds.

A single face or solid returns a native `Rhino.Geometry.Brep`. A compound
returns an ordered tuple of native solid Breps. Each member retains its
shells, including cavities.
