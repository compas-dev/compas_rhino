"""Read and write shared topology using RhinoCommon."""

from collections import defaultdict
from math import dist

import Rhino.Geometry as rg

from . import _TOLERANCE
from ._analytic import ANALYTIC_SURFACES
from ._analytic import IDENTITY_CHART
from ._analytic import chart_bounds
from ._analytic import chart_point
from ._analytic import chart_reversed
from ._analytic import curve_record as circular_curve_record
from ._analytic import make_curve as make_circular_curve
from ._analytic import surface_for_face as analytic_surface_for_face
from ._analytic import surface_record as analytic_surface_record
from ._element_data import bind_element_data
from ._element_data import extract_element_data
from ._geometry import curve_data
from ._geometry import interval
from ._geometry import make_curve
from ._geometry import make_nurbs_curve
from ._geometry import make_surface
from ._geometry import nurbs_curve_record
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
    if geometry_types <= {"plane", *ANALYTIC_SURFACES} or (kind == "face" and geometry_types == {"nurbs"}):
        return
    raise NotImplementedError("The Rhino codec supports planar and analytic BReps and individual open NURBS faces.")


def _write_edge(edge, nurbs_face):
    if not nurbs_face and edge.IsLinear(_TOLERANCE):
        start, end = xyz(edge.PointAtStart), xyz(edge.PointAtEnd)
        curve = {"type": "line", "data": {"start": start, "end": end}}
        domain = [0.0, dist(start, end)]
    else:
        circular = None if nurbs_face else circular_curve_record(edge)
        if circular:
            curve, domain = circular
        else:
            curve, domain = nurbs_curve_record(edge), interval(edge.Domain)
    return {"vertices": [edge.StartVertex.VertexIndex, edge.EndVertex.VertexIndex], "curve": curve, "domain": domain}


def _write_trim(trim, surface_type, chart, reverse, edges):
    if trim.Edge is None:
        topology = {"edge": None, "vertex": singular_vertex(trim).VertexIndex}
    else:
        topology = {"edge": trim.Edge.EdgeIndex, "reversed": trim.IsReversed() ^ reverse}

    if surface_type != "nurbs" and trim.IsLinear(_TOLERANCE):
        first, last = (chart_point(chart, xyz(point)) for point in (trim.PointAtStart, trim.PointAtEnd))
        if reverse:
            first, last = last, first
        curve = {"type": "line", "points": [first, last]}
        domain = [0.0, dist(first, last)] if trim.Edge is None else edges[topology["edge"]]["domain"]
    else:
        circular = circular_curve_record(trim) if surface_type == "plane" else None
        if circular:
            curve, domain = circular
        else:
            curve = curve_data(trim, 2)
            curve["points"] = [chart_point(chart, point) for point in curve["points"]]
            domain = interval(trim.Domain)
            if reverse:
                curve["points"].reverse()
                curve["weights"].reverse()
                end_sum = sum(domain)
                curve["knots"] = [end_sum - knot for knot in reversed(curve["knots"])]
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
    surfaces = [_surface_record(face, brep) for face in brep.Faces]
    geometry_types = {surface["type"] for surface, _ in surfaces}
    _check_face_kinds(kind, geometry_types)
    edges = [_write_edge(edge, geometry_types == {"nurbs"}) for edge in brep.Edges]
    faces = []
    for face, (surface, chart) in zip(brep.Faces, surfaces):
        surface_type = surface["type"]
        if surface_type == "nurbs" and any(loop.LoopType != rg.BrepLoopType.Outer for loop in face.Loops):
            raise NotImplementedError("The Rhino NURBS codec requires one outer loop.")
        reverse = chart_reversed(chart)
        loops = []
        for loop in face.Loops:
            role = _LOOP_ROLES.get(loop.LoopType)
            if role is None:
                raise NotImplementedError(f"Unsupported Rhino loop type {loop.LoopType}.")
            trims = list(loop.Trims)
            if reverse:
                trims.reverse()
            loops.append({"role": role, "trims": [_write_trim(trim, surface_type, chart, reverse, edges) for trim in trims]})
        if surface_type == "plane":
            check_loop_nesting(face)
        faces.append(
            {
                "surface": surface,
                "uv_bounds": chart_bounds(chart, _trim_extents(trim for loop in face.Loops for trim in loop.Trims)),
                "reversed": face.OrientationIsReversed ^ reverse,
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
    metadata = extract_element_data(brep)
    if metadata:
        component["element_data"] = metadata
    return component


def _surface_record(face, brep):
    native = face.UnderlyingSurface()
    if isinstance(native, rg.RevSurface):
        return analytic_surface_record(native)
    try:
        return plane_data(native), IDENTITY_CHART
    except NotImplementedError:
        if not isinstance(native, rg.NurbsSurface):
            raise
        data = surface_data(native)
        wire_start = brep.GetUserString(_WIRE_U_START)
        if wire_start is not None:
            data = rotate_periodic_u(data, float(wire_start))
        return {"type": "nurbs", "data": data}, IDENTITY_CHART


def _make_wire_curve(record, dimension):
    geometry = record["curve"]
    domain = record["domain"]
    kind = geometry["type"]
    if kind == "nurbs":
        return make_nurbs_curve(geometry["data"], domain) if dimension == 3 else make_curve(geometry, dimension, domain)
    if kind in ("circle", "arc"):
        return make_circular_curve(geometry, domain, dimension)
    if kind != "line":
        raise NotImplementedError(f"Unsupported Rhino curve type {kind!r}.")
    if dimension == 3:
        data = geometry["data"]
        line = rg.LineCurve(rg.Point3d(*data["start"]), rg.Point3d(*data["end"]))
    else:
        first, last = (rg.Point2d(*point) for point in geometry["points"])
        line = rg.LineCurve(first, last)
    line.Domain = rg.Interval(*domain)
    return line


def _check_trim_correspondence(surface, curve, edge, reversed_use):
    for fraction in (0.0, 0.125, 0.25, 0.375, 0.5, 0.625, 0.75, 0.875, 1.0):
        uv = curve.PointAt(curve.Domain.ParameterAt(fraction))
        edge_fraction = 1.0 - fraction if reversed_use else fraction
        expected = edge.PointAt(edge.Domain.ParameterAt(edge_fraction)) if isinstance(edge, rg.BrepEdge) else edge.Location
        if surface.PointAt(uv.X, uv.Y).DistanceTo(expected) > _TOLERANCE:
            raise ValueError("A Rhino UV trim does not lift to its recorded edge or pole.")


def _read_faces(brep, faces):
    edge_uses = defaultdict(list)
    for index, face in enumerate(faces):
        for loop in face["loops"]:
            for trim in loop["trims"]:
                if trim["edge"] is not None:
                    edge_uses[trim["edge"]].append(index)

    for face_index, record in enumerate(faces):
        kind = record["surface"]["type"]
        if kind == "plane":
            surface = make_planar_surface(record)
        elif kind in ANALYTIC_SURFACES:
            surface = analytic_surface_for_face(record)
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
                trim_curve = _make_wire_curve(trim_record, 2)
                curve_index = brep.AddTrimCurve(trim_curve)
                index = trim_record["edge"]
                if index is None:
                    vertex = brep.Vertices[trim_record["vertex"]]
                    _check_trim_correspondence(surface, trim_curve, vertex, False)
                    trim = brep.Trims.AddSingularTrim(vertex, loop, singular_iso(surface, trim_curve), curve_index)
                else:
                    edge = brep.Edges[index]
                    reversed_use = trim_record["reversed"]
                    _check_trim_correspondence(surface, trim_curve, edge, reversed_use)
                    trim = brep.Trims.Add(edge, reversed_use, loop, curve_index)
                    owners = edge_uses[index]
                    if len(owners) == 1:
                        trim.TrimType = rg.BrepTrimType.Boundary
                    elif owners == [face_index, face_index]:
                        trim.TrimType = rg.BrepTrimType.Seam
                    else:
                        trim.TrimType = rg.BrepTrimType.Mated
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
    brep = rg.Brep()
    for point in component["vertices"]:
        brep.Vertices.Add(rg.Point3d(*point), _TOLERANCE)
    for record in component["edges"]:
        start, end = (brep.Vertices[index] for index in record["vertices"])
        curve = _make_wire_curve(record, 3)
        if start.Location.DistanceTo(curve.PointAtStart) > _TOLERANCE or end.Location.DistanceTo(curve.PointAtEnd) > _TOLERANCE:
            raise ValueError("An edge does not meet its recorded Rhino vertices.")
        curve_index = brep.AddEdgeCurve(curve)
        brep.Edges.Add(start, end, curve_index, _TOLERANCE)

    _read_faces(brep, faces)
    # Derive native isoparametric flags and cached trim boxes from the geometry.
    brep.SetTolerancesBoxesAndFlags(False, False, False, False, True, False, False, True)
    _check_reconstruction(brep, component)
    if "element_data" in component:
        bind_element_data(brep, component["element_data"])
    return brep
