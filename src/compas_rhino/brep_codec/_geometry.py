"""Native NURBS geometry, periodic charts, and pole trims."""

from itertools import groupby
from math import isclose

import Rhino.Geometry as rg


def xyz(value):
    return [value.X, value.Y, value.Z]


def interval(domain):
    return [domain.T0, domain.T1]


def _full_knots(native_knots, periodic=False):
    # Rhino's compact knot vector omits one knot at each end.
    if periodic:
        return [
            native_knots.SuperfluousKnot(True),
            *native_knots,
            native_knots.SuperfluousKnot(False),
        ]
    return [native_knots[0], *native_knots, native_knots[native_knots.Count - 1]]


def _set_knots(native_knots, full_knots):
    if len(full_knots) != native_knots.Count + 2:
        raise ValueError("Wrong number of knots for the Rhino NURBS geometry.")
    for index, knot in enumerate(full_knots[1:-1]):
        native_knots[index] = knot


def curve_data(proxy, dimension):
    # Converting the proxy retains its effective interval and direction.
    curve = proxy.ToNurbsCurve()
    if curve is None or curve.Dimension != dimension or curve.IsPeriodic:
        raise NotImplementedError("Expected a nonperiodic NURBS curve in the Rhino BRep.")
    poles = list(curve.Points)
    return {
        "type": "nurbs",
        "degree": curve.Degree,
        "knots": _full_knots(curve.Knots),
        "points": [xyz(pole.Location)[:dimension] for pole in poles],
        "weights": [pole.Weight for pole in poles],
    }


def make_curve(data, dimension, domain):
    points = data["points"]
    weights = data["weights"]
    rational = any(weight != 1.0 for weight in weights)
    curve = rg.NurbsCurve(dimension, rational, data["degree"] + 1, len(points))
    _set_knots(curve.Knots, data["knots"])
    for index, (point, weight) in enumerate(zip(points, weights)):
        location = rg.Point3d(*(point if dimension == 3 else [*point, 0.0]))
        if rational:
            added = curve.Points.SetPoint(index, location, weight)
        else:
            added = curve.Points.SetPoint(index, location)
        if not added:
            raise ValueError("Rhino rejected a curve control point.")
    if _full_knots(curve.Knots) != data["knots"]:
        raise NotImplementedError("Rhino curves require repeated outer knots.")
    if interval(curve.Domain) != domain:
        raise ValueError("The Rhino curve knot interval differs from its domain.")
    return curve


def _compress_knots(knots):
    groups = [(knot, len(list(group))) for knot, group in groupby(knots)]
    values, multiplicities = zip(*groups)
    return list(values), list(multiplicities)


def _expand_knots(knots, multiplicities):
    return [knot for knot, count in zip(knots, multiplicities) for _ in range(count)]


def nurbs_curve_record(proxy):
    curve = curve_data(proxy, 3)
    knots, multiplicities = _compress_knots(curve["knots"])
    return {
        "type": "nurbs",
        "data": {
            "degree": curve["degree"],
            "knots": knots,
            "multiplicities": multiplicities,
            "points": curve["points"],
            "weights": curve["weights"],
            "is_periodic": False,
        },
    }


def make_nurbs_curve(data, domain):
    if data["is_periodic"]:
        raise NotImplementedError("Periodic 3D Rhino NURBS curves are not supported.")
    full_knots = _expand_knots(data["knots"], data["multiplicities"])
    return make_curve({**data, "knots": full_knots}, 3, domain)


def surface_data(surface):
    if not isinstance(surface, rg.NurbsSurface):
        raise TypeError("Expected a NURBS support surface.")
    periodic_u, periodic_v = (surface.IsPeriodic(axis) for axis in (0, 1))
    points = surface.Points
    poles = [[points.GetControlPoint(u, v) for u in range(points.CountU)] for v in range(points.CountV)]
    knots_u, mults_u = _compress_knots(_full_knots(surface.KnotsU, periodic_u))
    knots_v, mults_v = _compress_knots(_full_knots(surface.KnotsV, periodic_v))
    return {
        "control_points": [[xyz(pole.Location) for pole in row] for row in poles],
        "weights": [[pole.Weight for pole in row] for row in poles],
        "degree_u": surface.Degree(0),
        "degree_v": surface.Degree(1),
        "knots_u": knots_u,
        "knots_v": knots_v,
        "mults_u": mults_u,
        "mults_v": mults_v,
        "is_periodic_u": periodic_u,
        "is_periodic_v": periodic_v,
    }


def make_surface(data):
    points = data["control_points"]
    weights = data["weights"]
    rational = any(weight != 1.0 for row in weights for weight in row)
    surface = rg.NurbsSurface.Create(3, rational, data["degree_u"] + 1, data["degree_v"] + 1, len(points[0]), len(points))
    if surface is None:
        raise ValueError("Rhino could not allocate the NURBS support surface.")
    knots_u = _expand_knots(data["knots_u"], data["mults_u"])
    knots_v = _expand_knots(data["knots_v"], data["mults_v"])
    _set_knots(surface.KnotsU, knots_u)
    _set_knots(surface.KnotsV, knots_v)
    for v, (point_row, weight_row) in enumerate(zip(points, weights)):
        for u, (point, weight) in enumerate(zip(point_row, weight_row)):
            location = rg.Point3d(*point)
            if rational:
                added = surface.Points.SetPoint(u, v, location, weight)
            else:
                added = surface.Points.SetPoint(u, v, location)
            if not added:
                raise ValueError("Rhino rejected a surface control point.")
    periodic = [data["is_periodic_u"], data["is_periodic_v"]]
    if [surface.IsPeriodic(axis) for axis in (0, 1)] != periodic:
        raise ValueError("Rhino support periodicity differs from the JSON record.")
    for native_knots, full_knots, is_periodic in zip((surface.KnotsU, surface.KnotsV), (knots_u, knots_v), periodic):
        if _full_knots(native_knots, is_periodic) != full_knots:
            raise NotImplementedError("Rhino cannot preserve the full surface knot vector.")
    return surface


def _periodic_u_domain(surface):
    u_knots = _expand_knots(surface["knots_u"], surface["mults_u"])
    return u_knots[surface["degree_u"]], u_knots[len(surface["control_points"][0])]


def rotate_periodic_u(surface, new_start):
    """Shift a uniform periodic chart by whole knot spans."""
    degree = surface["degree_u"]
    u_knots = _expand_knots(surface["knots_u"], surface["mults_u"])
    unique_count = len(surface["control_points"][0]) - degree
    start, end = _periodic_u_domain(surface)
    spacing = (end - start) / unique_count
    if spacing <= 0.0 or any(
        not isclose(right - left, spacing, rel_tol=0.0, abs_tol=1e-12)
        for left, right in zip(u_knots, u_knots[1:])  # noqa: RUF007 - Python 3.9.
    ):
        raise NotImplementedError("Rhino recharting requires uniform periodic U knots.")

    displacement = new_start - start
    spans = round(displacement / spacing)
    if not isclose(displacement, spans * spacing, rel_tol=0.0, abs_tol=1e-12):
        raise ValueError("The Rhino periodic chart must start at an existing U knot.")
    shift = spans % unique_count

    def rotate(row):
        if row[-degree:] != row[:degree]:
            raise ValueError("Rhino recharting requires repeated periodic end poles.")
        reordered = row[shift:unique_count] + row[:shift]
        return reordered + reordered[:degree]

    return {
        **surface,
        "knots_u": [knot + displacement for knot in surface["knots_u"]],
        "control_points": [rotate(row) for row in surface["control_points"]],
        "weights": [rotate(row) for row in surface["weights"]],
    }


def surface_for_face(record):
    surface = record["surface"]["data"]
    periodic_u, periodic_v = surface["is_periodic_u"], surface["is_periodic_v"]
    if periodic_v:
        raise NotImplementedError("The Rhino NURBS codec supports periodicity in U only.")
    if not periodic_u:
        return surface, None

    start, end = _periodic_u_domain(surface)
    trim_min, trim_max = record["uv_bounds"][0]
    if start <= trim_min <= trim_max <= end:
        return surface, None

    # Rhino evaluates outside its native UV interval by extrapolation. Cut
    # the same support at a knot that places the intact loop inside one chart.
    period = end - start
    unique_count = len(surface["control_points"][0]) - surface["degree_u"]
    spacing = period / unique_count
    centered_start = (trim_min + trim_max - period) / 2.0
    native_start = start + round((centered_start - start) / spacing) * spacing
    if not native_start <= trim_min <= trim_max <= native_start + period:
        raise NotImplementedError("No uniform periodic U chart contains the entire Rhino loop.")
    return rotate_periodic_u(surface, native_start), start


def singular_vertex(trim):
    """Return the common native vertex of a singular trim."""
    start, end = trim.StartVertex, trim.EndVertex
    if trim.TrimType != rg.BrepTrimType.Singular or trim.Edge is not None or start is None or end is None or start.VertexIndex != end.VertexIndex:
        raise ValueError("Expected a native Rhino singular trim with one pole vertex.")
    return start


def singular_iso(surface, curve):
    """Find the native collapsed side supporting the UV trim."""
    iso = surface.IsIsoparametric(curve)
    sides = {
        rg.IsoStatus.South: 0,
        rg.IsoStatus.East: 1,
        rg.IsoStatus.North: 2,
        rg.IsoStatus.West: 3,
    }
    if iso not in sides or not surface.IsSingular(sides[iso]):
        raise ValueError("Expected a singular UV trim on a collapsed Rhino surface side.")
    return iso
