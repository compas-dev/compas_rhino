# Rhino 8 BRep interchange codec

Bundle 1.2.0 reads and writes `compas.brep.interchange` version 1 using
RhinoCommon in Rhino 8's embedded CPython. The codec uses only the Python
standard library and RhinoCommon. `manifest.json` records the bundle and
wire schema versions and gives the SHA-256 digest of each other archive file.

## Exchange a BRep

Validate input JSON in the external COMPAS 3 process before passing it to
Rhino. `Brep.to_interchange_data` validates its export. When reading JSON
from a file or other producer, call `validate_brep_interchange_data` from
`compas.geometry.brep.interchange`. The Rhino codec checks the wire version,
supported features, and native reconstruction.

Unzip the bundle. Put the following script and the validated `incoming.json`
next to the `brep_codec` folder. Open the script in Rhino 8's ScriptEditor
and run it using Python 3.

```python
#! python 3
import json
import sys
from pathlib import Path

folder = Path(__file__).resolve().parent
sys.path.insert(0, str(folder))
from brep_codec import read_brep, write_brep

source = json.loads((folder / "incoming.json").read_text(encoding="utf-8"))
native = read_brep(source)
result = write_brep(native, units="mm")
(folder / "outgoing.json").write_text(json.dumps(result, allow_nan=False), encoding="utf-8")
```

This script exchanges geometry in memory. A single face or solid is a
native `Rhino.Geometry.Brep`. A compound is an ordered tuple of native
solid Breps. Each member retains its shells, including cavities. When
importing the Rhino export in OCC, pass the JSON data to the external
COMPAS 3 process and call `Brep.from_interchange_data(data, backend="occ")`.

The codec accepts millimetres and model and UV tolerances of `1e-7`.
Solid geometry includes planes, spherical surfaces, cylinders, cones,
and ring tori. Circular caps use native circle data for their edge and
UV curves. Freeform geometry includes individually trimmed rational NURBS
faces, with recharting for uniform U-periodic supports. The same
representation preserves shared seam edges, singular trims at poles,
cavity shells, and ordered disjoint solid compounds.

Surface and edge records carry the corresponding COMPAS geometry data
as plain JSON values. The codec converts between COMPAS UV coordinates
and RhinoCommon parameters, preserving each trim's lift onto its edge or
pole. Edge and UV-curve intervals are independent.

Imported element UUIDs and JSON attributes are stored on native Rhino
vertices, edges, and faces. Export reads them from those elements using the
current topology order. Native operations that create new elements need
to copy their metadata explicitly when that behavior is desired.
