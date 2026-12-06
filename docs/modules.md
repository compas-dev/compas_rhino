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
comparison tolerances of `1e-7`, and independent edge and UV-trim
parameter intervals. It exchanges planar faces and solids, spheres,
cylinders, cones, ring tori, nested cavity shells, and individual trimmed
rational NURBS faces. The codec converts analytic UV charts to COMPAS surface
parameters. It can rechart uniform U-periodic NURBS surfaces to preserve
seam-crossing trims, reconstruct opposing trims on a shared seam edge, and
retain singular UV trims at poles.

Imported element UUIDs and JSON attributes are stored on native Rhino
vertices, edges, and faces. Export reads them from those elements using the
current topology order. Native operations that create new elements need
to copy their metadata explicitly when that behavior is desired.

In COMPAS, the codec is registered as the `rhino` BRep interchange backend, so
core Breps with a native Rhino BRep serialize to JSON. Declare the units, and
select the reader when loading:

```python
import compas
from compas.geometry import Box, Brep, brep_json_context

brep = Brep.from_box(Box(10))
with brep_json_context(backend="rhino", units="mm"):
    copy = compas.json_loads(compas.json_dumps(brep))
```

A compound is read as one native Rhino BRep that contains all its solids.

Build the standalone bundle from the repository checkout.

```sh
python scripts/build_brep_codec_bundle.py
```

The command writes `dist/compas-rhino8-brep-codec-1.2.0.zip`. Pass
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
