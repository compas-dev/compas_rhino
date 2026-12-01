"""RhinoCommon codec for COMPAS BRep interchange version 1."""

from typing import TYPE_CHECKING
from typing import Union

from ._element_data import validate_element_data

if TYPE_CHECKING:
    from Rhino.Geometry import Brep

__all__ = ["read_brep", "write_brep"]

_SCHEMA = "compas.brep.interchange"
_VERSION = 1
_UNITS = "mm"
_TOLERANCE = 1e-7


def read_brep(data: dict) -> "Union[Brep, tuple[Brep, ...]]":
    """Reconstruct validated BRep interchange data in RhinoCommon.

    Parameters
    ----------
    data
        A COMPAS BRep interchange version 1 document. Validate it against
        the shared contract before calling this host codec.

    Returns
    -------
    Brep or tuple[Brep, ...]
        A native Rhino BRep, or an ordered tuple of native solids for a
        compound. Interchange IDs and attributes are attached to their
        respective native elements.

    Raises
    ------
    ValueError
        The schema identifier or version is invalid, or native reconstruction
        fails validation.
    NotImplementedError
        The document uses units, tolerances, or geometry this codec cannot
        represent.

    """
    if not isinstance(data, dict) or data.get("schema") != _SCHEMA or type(data.get("version")) is not int or data["version"] != _VERSION:
        raise ValueError("Expected COMPAS BRep interchange version 1.")
    _require_units(data.get("units"))
    if data.get("tolerances") != {"model": _TOLERANCE, "uv": _TOLERANCE}:
        raise NotImplementedError("The Rhino BRep codec uses model and UV tolerances of 1e-7.")
    kind = data.get("kind")
    components = data.get("components")
    if not isinstance(components, list) or not all(isinstance(component, dict) for component in components):
        raise ValueError("Expected BRep component records.")
    count = len(components)
    if kind == "compound":
        if count < 2 or any(component.get("kind") != "solid" for component in components):
            raise ValueError("A compound requires at least two solid components.")
    elif kind not in ("face", "solid") or count != 1 or components[0].get("kind") != kind:
        raise ValueError("Expected a single BRep component matching the document kind.")

    validate_element_data(components)

    from ._codec import read_component

    if kind == "compound":
        return tuple(read_component(component) for component in components)
    return read_component(components[0])


def write_brep(native: "Union[Brep, tuple[Brep, ...]]", *, units: str) -> dict:
    """Extract a native Rhino BRep as plain JSON-compatible data.

    Parameters
    ----------
    native
        A native Rhino BRep or an ordered tuple of at least two closed solids.
    units
        The source coordinate units. The codec accepts `"mm"`.

    Returns
    -------
    dict
        A COMPAS BRep interchange version 1 document. Element metadata
        follows the current native vertices, edges, and faces.

    Raises
    ------
    TypeError
        `native` is neither a Rhino BRep nor a tuple of Rhino BReps.
    NotImplementedError
        The native geometry or units are outside the supported subset.
    ValueError
        The native BRep is invalid.

    """
    _require_units(units)

    import Rhino.Geometry as rg

    from ._codec import write_component

    if isinstance(native, tuple):
        if not all(isinstance(brep, rg.Brep) for brep in native):
            raise TypeError("Every Rhino compound member must be a native BRep.")
        if len(native) < 2 or not all(brep.IsSolid for brep in native):
            raise ValueError("A compound requires at least two Rhino BRep solids.")
        kind = "compound"
        components = [write_component(brep) for brep in native]
    else:
        if not isinstance(native, rg.Brep):
            raise TypeError("Expected a native Rhino BRep or a tuple of Rhino BRep solids.")
        components = [write_component(native)]
        kind = components[0]["kind"]
    validate_element_data(components)
    return {
        "schema": _SCHEMA,
        "version": _VERSION,
        "kind": kind,
        "units": units,
        "tolerances": {"model": _TOLERANCE, "uv": _TOLERANCE},
        "components": components,
    }


def _require_units(units):
    if units != _UNITS:
        raise NotImplementedError("The Rhino BRep codec exchanges millimetres.")
