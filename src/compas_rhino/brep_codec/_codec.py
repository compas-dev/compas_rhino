"""Read and write shared topology using RhinoCommon."""

from collections import Counter
from math import dist

import Rhino.Geometry as rg

from . import _TOLERANCE
from ._geometry import curve_data
from ._geometry import interval
from ._geometry import make_curve
from ._geometry import make_surface
from ._geometry import rotate_periodic_u
from ._geometry import singular_iso
from ._geometry import singular_vertex
from ._geometry import surface_data
from ._geometry import surface_for_face
from ._geometry import xyz
from ._planar import check_loop_nesting
from ._planar import face_components
from ._planar import make_planar_surface
from ._planar import plane_data
from ._planar import shell_records

_WIRE_U_START = "compas.brep.interchange.v1.wire-u-start"
_LOOP_TYPES = {"outer": rg.BrepLoopType.Outer, "inner": rg.BrepLoopType.Inner}
_LOOP_ROLES = {loop_type: role for role, loop_type in _LOOP_TYPES.items()}


def _check_valid(brep):
    valid, log = brep.IsValidWithLog()
    if not valid:
        raise ValueError("Invalid native Rhino BRep: " + log)


def _check_face_kinds(kind, geometry_types):
    if geometry_types != {"plane"} and (kind != "face" or geometry_types != {"nurbs"}):
        raise NotImplementedError("The Rhino codec supports planar BReps and individual open NURBS faces.")


def _line_data(curve, dimension):
    if not curve.IsLinear(_TOLERANCE):
        raise NotImplementedError("The Rhino planar codec requires straight edges and trims.")
    return {"type": "line", "points": [xyz(curve.PointAtStart)[:dimension], xyz(curve.PointAtEnd)[:dimension]]}


def _write_edge(edge, planar):
    if planar:
        curve = _line_data(edge, 3)
        domain = [0.0, dist(*curve["points"])]
    else:
        curve = curve_data(edge, 3)
        domain = interval(edge.Domain)
    return {"vertices": [edge.StartVertex.VertexIndex, edge.EndVertex.VertexIndex], "curve": curve, "domain": domain}


def _write_trim(trim, planar, edges):
    if trim.Edge is None:
        if planar:
            raise NotImplementedError("The Rhino planar codec requires nonsingular trims.")
        topology = {"edge": None, "vertex": singular_vertex(trim).VertexIndex}
    else:
        topology = {"edge": trim.Edge.EdgeIndex, "reversed": trim.IsReversed()}
    if planar:
        curve = _line_data(trim, 2)
        domain = list(edges[topology["edge"]]["domain"])
    else:
        curve = curve_data(trim, 2)
        domain = interval(trim.Domain)
    return {**topology, "curve": curve, "domain": domain}


def _trim_extents(trims):
    boxes = [trim.GetBoundingBox(True) for trim in trims]
    if not boxes or any(not box.IsValid for box in boxes):
        raise ValueError("Rhino could not bound the effective trims in parameter space.")
    return [
        [min(box.Min.X for box in boxes), max(box.Max.X for box in boxes)],
        [min(box.Min.Y for box in boxes), max(box.Max.Y for box in boxes)],
    ]


def write_component(brep):
    _check_valid(brep)
    kind = "solid" if brep.IsSolid else "face"
    if kind == "face" and brep.Faces.Count != 1:
        raise NotImplementedError("An open Rhino BRep must contain one face.")
    native_surfaces = [face.UnderlyingSurface() for face in brep.Faces]
    try:
        surfaces = [plane_data(surface) for surface in native_surfaces]
    except NotImplementedError:
        if kind != "face" or not isinstance(native_surfaces[0], rg.NurbsSurface):
            raise
        surface = surface_data(native_surfaces[0])
        wire_start = brep.GetUserString(_WIRE_U_START)
        if wire_start is not None:
            surface = rotate_periodic_u(surface, float(wire_start))
        surfaces = [surface]

    planar = surfaces[0]["type"] == "plane"
    edges = [_write_edge(edge, planar) for edge in brep.Edges]
    faces = []
    for face, surface in zip(brep.Faces, surfaces):
        if not planar and (face.Loops.Count != 1 or face.Loops[0].LoopType != rg.BrepLoopType.Outer):
            raise NotImplementedError("The Rhino NURBS codec requires one outer loop.")
        loops = []
        for loop in face.Loops:
            role = _LOOP_ROLES.get(loop.LoopType)
            if role is None:
                raise NotImplementedError(f"Unsupported Rhino loop type {loop.LoopType}.")
            loops.append({"role": role, "trims": [_write_trim(trim, planar, edges) for trim in loop.Trims]})
        if planar:
            check_loop_nesting(face)
        faces.append(
            {
                "surface": surface,
                "uv_bounds": _trim_extents(trim for loop in face.Loops for trim in loop.Trims),
                "reversed": face.OrientationIsReversed,
                "loops": loops,
            }
        )
    component = {
        "kind": kind,
        "vertices": [xyz(vertex.Location) for vertex in brep.Vertices],
        "edges": edges,
        "faces": faces,
    }
    if kind == "solid":
        component["shells"] = shell_records(brep, face_components(brep))
    return component


def _make_wire_curve(record, dimension, planar):
    geometry = record["curve"]
    domain = record["domain"]
    if not planar:
        if geometry["type"] != "nurbs":
            raise NotImplementedError("The Rhino NURBS codec requires NURBS edge and trim curves.")
        return make_curve(geometry, dimension, domain)
    if geometry["type"] != "line":
        raise NotImplementedError("The Rhino planar codec requires straight edges and trims.")
    points = geometry["points"]
    if domain[0] != 0 or abs(domain[1] - dist(*points)) > _TOLERANCE:
        raise NotImplementedError("The Rhino planar codec requires length intervals beginning at zero.")
    point_type = rg.Point3d if dimension == 3 else rg.Point2d
    line = rg.LineCurve(point_type(*points[0]), point_type(*points[1]))
    line.Domain = rg.Interval(*domain)
    return line


def _check_trim_correspondence(surface, curve, edge, reversed_use):
    for fraction in (0.0, 0.125, 0.25, 0.375, 0.5, 0.625, 0.75, 0.875, 1.0):
        uv = curve.PointAt(curve.Domain.ParameterAt(fraction))
        edge_fraction = 1.0 - fraction if reversed_use else fraction
        expected = edge.PointAt(edge.Domain.ParameterAt(edge_fraction)) if isinstance(edge, rg.BrepEdge) else edge.Location
        if surface.PointAt(uv.X, uv.Y).DistanceTo(expected) > _TOLERANCE:
            raise ValueError("A Rhino UV trim does not lift to its recorded edge or pole.")


def _read_faces(brep, faces, planar, edges):
    edge_uses = Counter(trim["edge"] for face in faces for loop in face["loops"] for trim in loop["trims"] if trim["edge"] is not None)
    for record in faces:
        if planar:
            surface = make_planar_surface(record)
        else:
            if len(record["loops"]) != 1 or record["loops"][0]["role"] != "outer":
                raise NotImplementedError("The Rhino NURBS codec requires one outer loop.")
            support, wire_start = surface_for_face(record)
            surface = make_surface(support)
            if wire_start is not None and not brep.SetUserString(_WIRE_U_START, repr(wire_start)):
                raise ValueError("Rhino rejected the original periodic U chart origin.")
        face = brep.Faces.Add(brep.AddSurface(surface))
        face.OrientationIsReversed = record["reversed"]

        for loop_record in record["loops"]:
            loop = brep.Loops.Add(_LOOP_TYPES[loop_record["role"]], face)
            for trim_record in loop_record["trims"]:
                trim_curve = _make_wire_curve(trim_record, 2, planar)
                curve_index = brep.AddTrimCurve(trim_curve)
                index = trim_record["edge"]
                if index is None:
                    if planar:
                        raise NotImplementedError("The Rhino planar codec requires nonsingular trims.")
                    vertex = brep.Vertices[trim_record["vertex"]]
                    _check_trim_correspondence(surface, trim_curve, vertex, False)
                    trim = brep.Trims.AddSingularTrim(vertex, loop, singular_iso(surface, trim_curve), curve_index)
                else:
                    edge = brep.Edges[index]
                    if trim_record["domain"] != edges[index]["domain"]:
                        raise NotImplementedError("The Rhino codec requires matching effective edge and UV trim intervals.")
                    reversed_use = trim_record["reversed"]
                    _check_trim_correspondence(surface, trim_curve, edge, reversed_use)
                    trim = brep.Trims.Add(edge, reversed_use, loop, curve_index)
                    trim.TrimType = rg.BrepTrimType.Boundary
                    if edge_uses[index] == 2:
                        trim.TrimType = rg.BrepTrimType.Mated if planar else rg.BrepTrimType.Seam
                trim.SetTolerances(_TOLERANCE, _TOLERANCE)


def _check_reconstruction(brep, component):
    _check_valid(brep)
    solid = component["kind"] == "solid"
    if brep.IsSolid != solid:
        raise ValueError("Reconstructed Rhino BRep has a different solid classification.")
    for face, record in zip(brep.Faces, component["faces"]):
        actual = _trim_extents(trim for loop in face.Loops for trim in loop.Trims)
        if any(abs(value - bound) > _TOLERANCE for extent, interval in zip(actual, record["uv_bounds"]) for value, bound in zip(extent, interval)):
            raise ValueError("Face uv_bounds do not match the trim extents.")
        if record["surface"]["type"] == "plane":
            check_loop_nesting(face)
    if solid:
        actual = shell_records(brep, face_components(brep))
        expected = component["shells"]
        if sorted((shell["role"], sorted(shell["faces"])) for shell in actual) != sorted((shell["role"], sorted(shell["faces"])) for shell in expected):
            raise ValueError("Reconstructed Rhino shell membership or orientation changed.")


def read_component(component):
    faces = component["faces"]
    geometry_types = {face["surface"]["type"] for face in faces}
    _check_face_kinds(component["kind"], geometry_types)
    planar = geometry_types == {"plane"}
    brep = rg.Brep()
    for point in component["vertices"]:
        brep.Vertices.Add(rg.Point3d(*point), _TOLERANCE)
    for record in component["edges"]:
        start, end = (brep.Vertices[index] for index in record["vertices"])
        curve = _make_wire_curve(record, 3, planar)
        if start.Location.DistanceTo(curve.PointAtStart) > _TOLERANCE or end.Location.DistanceTo(curve.PointAtEnd) > _TOLERANCE:
            raise ValueError("An edge does not meet its recorded Rhino vertices.")
        curve_index = brep.AddEdgeCurve(curve)
        brep.Edges.Add(start, end, curve_index, _TOLERANCE)

    _read_faces(brep, faces, planar, component["edges"])
    # Derive native isoparametric flags and cached trim boxes from the geometry.
    brep.SetTolerancesBoxesAndFlags(False, False, False, False, True, False, False, True)
    _check_reconstruction(brep, component)
    return brep
