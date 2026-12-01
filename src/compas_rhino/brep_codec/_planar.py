"""Affine planar supports and oriented shell membership."""

from contextlib import ExitStack
from itertools import combinations

import Rhino.Geometry as rg
from System import Array
from System import Int32

from . import _TOLERANCE
from ._geometry import xyz


def plane_data(surface):
    if not surface.IsPlanar(_TOLERANCE):
        raise NotImplementedError("The Rhino planar codec only supports planar surfaces.")
    du, dv = surface.Domain(0), surface.Domain(1)
    corner = surface.PointAt(du.T0, dv.T0)
    u = (surface.PointAt(du.T1, dv.T0) - corner) / du.Length
    v = (surface.PointAt(du.T0, dv.T1) - corner) / dv.Length
    if not _orthonormal(u, v):
        raise NotImplementedError("The Rhino planar codec requires orthonormal UV axes.")

    origin = corner - u * du.T0 - v * dv.T0
    for fraction_u, fraction_v in ((0.25, 0.25), (0.5, 0.5), (0.75, 0.75), (1.0, 1.0)):
        parameter_u, parameter_v = (
            du.ParameterAt(fraction_u),
            dv.ParameterAt(fraction_v),
        )
        expected = origin + u * parameter_u + v * parameter_v
        if expected.DistanceTo(surface.PointAt(parameter_u, parameter_v)) > _TOLERANCE:
            raise NotImplementedError("The Rhino planar codec requires affine planar parameterization.")
    return {
        "type": "plane",
        "data": {"frame": {"point": xyz(origin), "xaxis": xyz(u), "yaxis": xyz(v)}, "xsize": 1, "ysize": 1},
    }


def make_planar_surface(record):
    coordinates = record["surface"]["data"]["frame"]
    xaxis = rg.Vector3d(*coordinates["xaxis"])
    yaxis = rg.Vector3d(*coordinates["yaxis"])
    if not _orthonormal(xaxis, yaxis):
        raise ValueError("Planar UV axes must be orthonormal.")
    plane = rg.Plane(rg.Point3d(*coordinates["point"]), xaxis, yaxis)
    domain_u, domain_v = record["uv_bounds"]
    return rg.PlaneSurface(plane, rg.Interval(*domain_u), rg.Interval(*domain_v))


def _orthonormal(xaxis, yaxis):
    return abs(xaxis.SquareLength - 1.0) <= 1e-9 and abs(yaxis.SquareLength - 1.0) <= 1e-9 and abs(rg.Vector3d.Multiply(xaxis, yaxis)) <= 1e-9


def check_loop_nesting(face):
    if face.Loops.Count < 2:
        return
    with ExitStack() as cleanup:
        outer = []
        inner = []
        for loop in face.Loops:
            curve = loop.To2dCurve()
            if curve is None:
                raise ValueError("Rhino could not extract a planar UV loop.")
            cleanup.callback(curve.Dispose)
            if loop.LoopType == rg.BrepLoopType.Outer:
                outer.append(curve)
            elif loop.LoopType == rg.BrepLoopType.Inner:
                inner.append(curve)
        if len(outer) != 1 or len(inner) + 1 != face.Loops.Count:
            raise ValueError("Expected one outer planar loop and optional inner loops.")
        relate = rg.Curve.PlanarClosedCurveRelationship
        plane = rg.Plane.WorldXY
        for hole in inner:
            if relate(outer[0], hole, plane, _TOLERANCE) != rg.RegionContainment.BInsideA:
                raise ValueError("A planar inner loop must lie strictly inside the outer loop.")
        for first, second in combinations(inner, 2):
            if relate(first, second, plane, _TOLERANCE) != rg.RegionContainment.Disjoint:
                raise ValueError("Planar inner loops must bound disjoint regions.")


def face_components(brep):
    remaining = set(range(brep.Faces.Count))
    components = []
    while remaining:
        first = min(remaining)
        remaining.remove(first)
        pending = [first]
        component = []
        while pending:
            index = pending.pop()
            component.append(index)
            neighbors = remaining.intersection(brep.Faces[index].AdjacentFaces())
            remaining.difference_update(neighbors)
            pending.extend(neighbors)
        components.append(sorted(component))
    return components


def shell_records(brep, components):
    if len(components) == 1:
        if brep.SolidOrientation != rg.BrepSolidOrientation.Outward:
            raise ValueError("Expected an outward Rhino solid shell.")
        return [{"role": "outer", "faces": components[0]}]
    return _nested_shell_records(brep, components)


def _nested_shell_records(brep, components):
    with ExitStack() as cleanup:
        outer = []
        inner = []
        records = []
        for indices in components:
            shell = brep.DuplicateSubBrep(Array[Int32](indices))
            if shell is None:
                raise ValueError("Rhino could not extract a connected solid shell.")
            cleanup.callback(shell.Dispose)
            if shell.SolidOrientation == rg.BrepSolidOrientation.Outward:
                outer.append(shell)
                role = "outer"
            elif shell.SolidOrientation == rg.BrepSolidOrientation.Inward:
                inner.append(shell)
                role = "inner"
                shell.Flip()
            else:
                raise ValueError("Expected oriented Rhino solid shells.")
            records.append({"role": role, "faces": indices})
        if len(outer) != 1:
            raise ValueError("Expected one outward outer shell and oriented cavity shells.")
        for cavity in inner:
            if not _contains_shell(outer[0], cavity) or _boundaries_intersect(outer[0], cavity):
                raise ValueError("A cavity shell must lie strictly inside the outer shell.")
        for first, second in combinations(inner, 2):
            if _contains_shell(first, second) or _contains_shell(second, first) or _boundaries_intersect(first, second):
                raise ValueError("Cavity shells must enclose disjoint volumes.")

        return sorted(records, key=lambda record: record["role"] != "outer")


def _contains_shell(container, shell):
    # A point classifies the entire connected boundary once intersection is ruled out.
    return container.IsPointInside(shell.Vertices[0].Location, _TOLERANCE, True)


def _boundaries_intersect(first, second):
    succeeded, curves, points = rg.Intersect.Intersection.BrepBrep(first, second, _TOLERANCE)
    if curves:
        for curve in curves:
            curve.Dispose()
    if not succeeded:
        raise ValueError("Rhino could not establish whether shell boundaries intersect.")
    return bool(curves or points)
