"""Rhino analytic supports and edges in COMPAS parameter coordinates."""

from math import atan2
from math import cos
from math import pi
from math import sin
from math import tau

import Rhino.Geometry as rg

from . import _TOLERANCE
from ._geometry import xyz

ANALYTIC_SURFACES = frozenset(("sphere", "cylinder", "cone", "torus"))
IDENTITY_CHART = ((0, 1.0, 0.0), (1, 1.0, 0.0))


def _unit(vector):
    direction = rg.Vector3d(vector)
    if not direction.Unitize():
        raise ValueError("Expected a nonzero Rhino geometry direction.")
    return direction


def _dot(first, second):
    return rg.Vector3d.Multiply(first, second)


def _frame(point, xaxis, yaxis):
    return {"point": xyz(point), "xaxis": xyz(xaxis), "yaxis": xyz(yaxis)}


def _plane(frame):
    return rg.Plane(rg.Point3d(*frame["point"]), rg.Vector3d(*frame["xaxis"]), rg.Vector3d(*frame["yaxis"]))


def curve_record(curve):
    """Extract a circular arc with angular parameters and the effective start."""
    found, arc = curve.TryGetArc(_TOLERANCE)
    if not found:
        return None
    xaxis = _unit(curve.PointAtStart - arc.Center)
    yaxis = _unit(rg.Vector3d.CrossProduct(arc.Plane.ZAxis, xaxis))
    sweep = arc.AngleDomain.Length
    frame = _frame(arc.Center, xaxis, yaxis)
    if curve.IsClosed and abs(sweep - tau) <= _TOLERANCE:
        result = {"type": "circle", "data": {"frame": frame, "radius": arc.Radius}}
        sweep = tau
    else:
        result = {"type": "arc", "data": {"frame": frame, "radius": arc.Radius, "start_angle": 0.0, "end_angle": sweep}}
    for fraction in (0.125, 0.5, 0.875, 1.0):
        angle = sweep * fraction
        expected = arc.Center + (xaxis * cos(angle) + yaxis * sin(angle)) * arc.Radius
        if expected.DistanceTo(curve.PointAt(curve.Domain.ParameterAt(fraction))) > _TOLERANCE:
            raise NotImplementedError("Rhino circular curves require affine angular parameterization.")
    return result, [0.0, sweep]


def make_curve(record, domain, dimension):
    """Reconstruct a circle or circular arc over the effective interval."""
    data = record["data"]
    plane = _plane(data["frame"])
    plane.Rotate(domain[0], plane.ZAxis, plane.Origin)
    sweep = domain[1] - domain[0]
    if record["type"] == "circle" and abs(sweep - tau) <= _TOLERANCE:
        curve = rg.ArcCurve(rg.Circle(plane, data["radius"]))
    else:
        curve = rg.ArcCurve(rg.Arc(plane, data["radius"], sweep))
    if dimension == 2 and not curve.ChangeDimension(2):
        raise ValueError("Rhino rejected a two-dimensional circular trim.")
    curve.Domain = rg.Interval(*domain)
    return curve


def _radial(point, origin, axis):
    delta = point - origin
    return delta - axis * _dot(delta, axis)


def _linear_chart(index, native_domain, start, end):
    scale = (end - start) / native_domain.Length
    return index, scale, start - scale * native_domain.T0


def chart_point(chart, point):
    return [point[index] * scale + offset for index, scale, offset in chart]


def chart_bounds(chart, bounds):
    return [sorted(value * scale + offset for value in bounds[index]) for index, scale, offset in chart]


def chart_reversed(chart):
    return (chart[0][0] != 0) ^ (chart[0][1] * chart[1][1] < 0)


def _snap(value, lower, upper):
    if abs(value - lower) <= 1e-12:
        return lower
    if abs(value - upper) <= 1e-12:
        return upper
    return value


def surface_record(surface):
    """Read an analytic revolution support and its native-to-COMPAS UV map."""
    if not isinstance(surface, rg.RevSurface):
        raise NotImplementedError("Expected a Rhino analytic surface of revolution.")
    u_index = int(surface.IsTransposed)
    v_index = 1 - u_index
    native_u = surface.Domain(u_index)
    native_v = surface.Domain(v_index)
    axis = _unit(surface.Axis.Direction)

    def native_point(u, v):
        return surface.PointAt(v, u) if u_index else surface.PointAt(u, v)

    def point_v(fraction):
        return native_point(native_u.T0, native_v.ParameterAt(fraction))

    first, middle, last = point_v(0.0), point_v(0.5), point_v(1.0)
    u_direction = 1.0
    sphere_found, sphere = surface.TryGetSphere(_TOLERANCE)
    cylinder_found, cylinder = surface.TryGetCylinder(_TOLERANCE)
    cone_found, cone = surface.TryGetCone(_TOLERANCE)
    torus_found, torus = surface.TryGetTorus(_TOLERANCE)
    if sphere_found:
        kind, origin = "sphere", sphere.Center
        data = {"radius": sphere.Radius}

        def value(point):
            return _snap(0.5 - atan2(_dot(point - origin, axis), _radial(point, origin, axis).Length) / pi, 0.0, 1.0)

        v_start, v_end = value(first), value(last)
    elif cylinder_found:
        kind, origin = "cylinder", cylinder.Center
        data = {"radius": cylinder.Radius}
        v_start, v_end = (_dot(point - origin, axis) for point in (first, last))
    elif cone_found:
        kind, origin = "cone", cone.BasePoint
        data = {"radius": cone.Radius, "height": abs(cone.Height)}
        toward_apex = _unit(cone.ApexPoint - cone.BasePoint)
        if _dot(toward_apex, axis) < 0:
            u_direction = -1.0
        axis = toward_apex
        v_start, v_end = (_snap(_dot(point - origin, axis) / data["height"], 0.0, 1.0) for point in (first, last))
    elif torus_found:
        kind, origin = "torus", torus.Plane.Origin
        data = {"radius_axis": torus.MajorRadius, "radius_pipe": torus.MinorRadius}
        if data["radius_axis"] <= data["radius_pipe"]:
            raise NotImplementedError("The Rhino analytic codec supports ring tori.")

        def angle(point):
            return atan2(_dot(point - origin, axis), _radial(point, origin, axis).Length - torus.MajorRadius)

        angle_start = angle(first)
        angle_probe = angle(point_v(0.125))
        direction = 1.0 if (angle_probe - angle_start + pi) % tau - pi > 0 else -1.0
        found, arc = surface.Curve.TryGetArc(_TOLERANCE)
        if not found:
            raise NotImplementedError("The Rhino torus needs an angular profile.")
        v_start = _snap(angle_start / tau, -0.5, 0.0)
        v_end = v_start + direction * arc.AngleDomain.Length / tau
    else:
        raise NotImplementedError("Unsupported Rhino surface of revolution.")

    xaxis = _unit(_radial(middle, origin, axis))
    yaxis = _unit(rg.Vector3d.CrossProduct(axis, xaxis))
    data["frame"] = _frame(origin, xaxis, yaxis)
    record = {"type": kind, "data": data}
    chart = (
        _linear_chart(u_index, native_u, 0.0, u_direction * surface.Angle.Length / tau),
        _linear_chart(v_index, native_v, v_start, v_end),
    )
    for u_fraction, v_fraction in ((0.0, 0.0), (0.0, 1.0), (0.125, 0.125), (0.25, 0.5), (0.875, 0.75)):
        u = native_u.ParameterAt(u_fraction)
        v = native_v.ParameterAt(v_fraction)
        wire = chart_point(chart, (v, u) if u_index else (u, v))
        if _point_at(record, *wire).DistanceTo(native_point(u, v)) > _TOLERANCE:
            raise NotImplementedError("Rhino could not map the analytic chart to COMPAS parameters.")
    return record, chart


def _profile_at(kind, data, v):
    if kind == "sphere":
        return data["radius"] * sin(pi * v), data["radius"] * cos(pi * v)
    if kind == "cylinder":
        return data["radius"], v
    if kind == "cone":
        return data["radius"] * (1.0 - v), data["height"] * v
    return data["radius_axis"] + data["radius_pipe"] * cos(tau * v), data["radius_pipe"] * sin(tau * v)


def _point_at(record, u, v):
    data = record["data"]
    frame = _plane(data["frame"])
    radius, height = _profile_at(record["type"], data, v)
    return frame.Origin + (frame.XAxis * cos(tau * u) + frame.YAxis * sin(tau * u)) * radius + frame.ZAxis * height


def surface_for_face(record):
    """Construct an exact Rhino surface of revolution in COMPAS UV coordinates."""
    support = record["surface"]
    kind = support["type"]
    data = support["data"]
    plane = _plane(data["frame"])
    u_bounds, v_bounds = record["uv_bounds"]
    u_start, u_end = _period_bounds(u_bounds)
    xaxis = plane.XAxis * cos(tau * u_start) + plane.YAxis * sin(tau * u_start)
    v_start, v_end = v_bounds
    if kind == "sphere":
        profile_plane = rg.Plane(plane.Origin, plane.ZAxis, xaxis)
        profile = rg.ArcCurve(rg.Arc(profile_plane, data["radius"], pi))
        v_start, v_end = 0.0, 1.0
    elif kind == "torus":
        v_start, v_end = _period_bounds(v_bounds)
        center = plane.Origin + xaxis * data["radius_axis"]
        profile_x = xaxis * cos(tau * v_start) + plane.ZAxis * sin(tau * v_start)
        profile_y = plane.ZAxis * cos(tau * v_start) - xaxis * sin(tau * v_start)
        profile = rg.ArcCurve(rg.Circle(rg.Plane(center, profile_x, profile_y), data["radius_pipe"]))
    else:
        if kind == "cone":
            v_end = 1.0
        radius, height = _profile_at(kind, data, v_start)
        start = plane.Origin + xaxis * radius + plane.ZAxis * height
        radius, height = _profile_at(kind, data, v_end)
        end = plane.Origin + xaxis * radius + plane.ZAxis * height
        profile = rg.LineCurve(start, end)
    profile.Domain = rg.Interval(v_start, v_end)
    axis = rg.Line(plane.Origin, plane.Origin + plane.ZAxis)
    surface = rg.RevSurface.Create(profile, axis)
    if surface is None or not surface.SetDomain(0, rg.Interval(u_start, u_end)):
        raise ValueError("Rhino rejected the analytic support chart.")
    return surface


def _period_bounds(bounds):
    first, last = bounds
    if last - first > 1.0 + 1e-12:
        raise NotImplementedError("An analytic Rhino face may span at most one period on a periodic axis.")
    start = 0.0 if 0.0 <= first and last <= 1.0 else first
    return start, start + 1.0
