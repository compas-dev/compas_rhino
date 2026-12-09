"""Rhino implementations of the shared COMPAS NURBS operation contracts."""

from itertools import groupby

from compas.geometry import NurbsCurve
from compas.geometry import NurbsSurface
from compas.geometry import Point
from compas.geometry import Vector
from compas.plugins import plugin


def _curve(curve):
    from compas_rhino.geometry.curves.nurbs import RhinoNurbsCurve

    return RhinoNurbsCurve.from_native(curve.native_curve)


def _surface(surface):
    from compas_rhino.geometry.surfaces.nurbs import RhinoNurbsSurface

    return RhinoNurbsSurface.from_native(surface.native_surface)


@plugin(category="factories", requires=["Rhino"])
def curve_from_native(cls, native_curve):
    from compas_rhino.geometry.curves.curve import RhinoCurve

    return RhinoCurve.from_native(native_curve)


@plugin(category="factories", requires=["Rhino"])
def surface_from_native(cls, native_surface):
    from compas_rhino.geometry.surfaces.surface import RhinoSurface

    return RhinoSurface.from_native(native_surface)


@plugin(category="nurbscurve-factories", pluggable_name="from_arc", requires=["Rhino"])
def nurbscurve_from_arc(arc):
    from compas_rhino.conversions import arc_to_rhino

    return NurbsCurve(arc_to_rhino(arc).ToNurbsCurve())


@plugin(category="nurbscurve-factories", pluggable_name="from_interpolation", requires=["Rhino"])
def nurbscurve_from_interpolation(points, precision=0.001):
    from compas_rhino.geometry.curves.nurbs import RhinoNurbsCurve

    native = RhinoNurbsCurve.from_interpolation(points, precision).native_curve
    return NurbsCurve(native)


@plugin(category="nurbscurve-factories", pluggable_name="from_native", requires=["Rhino"])
def nurbscurve_from_native(native_curve):
    return NurbsCurve(native_curve.ToNurbsCurve())


@plugin(category="nurbscurve-factories", pluggable_name="from_parameters", requires=["Rhino"])
def nurbscurve_from_parameters(points, weights, knots, multiplicities, degree, is_periodic=False):
    from compas_rhino.geometry.curves.nurbs import RhinoNurbsCurve

    native = RhinoNurbsCurve.from_parameters(points, weights, knots, multiplicities, degree, is_periodic).native_curve
    return NurbsCurve(native)


@plugin(category="nurbscurve-factories", pluggable_name="from_points", requires=["Rhino"])
def nurbscurve_from_points(points, degree=3, is_periodic=False):
    from compas_rhino.geometry.curves.nurbs import RhinoNurbsCurve

    native = RhinoNurbsCurve.from_points(points, degree, is_periodic).native_curve
    return NurbsCurve(native)


@plugin(category="nurbscurve-queries", pluggable_name="curve_points", requires=["Rhino"])
def nurbscurve_curve_points(curve):
    return _curve(curve).points


@plugin(category="nurbscurve-queries", pluggable_name="curve_weights", requires=["Rhino"])
def nurbscurve_curve_weights(curve):
    return _curve(curve).weights


@plugin(category="nurbscurve-queries", pluggable_name="curve_knots", requires=["Rhino"])
def nurbscurve_curve_knots(curve):
    return _curve(curve).knots


@plugin(category="nurbscurve-queries", pluggable_name="curve_multiplicities", requires=["Rhino"])
def nurbscurve_curve_multiplicities(curve):
    values = [len(list(group)) for _, group in groupby(curve.native_curve.Knots)]
    values[0] += 1
    values[-1] += 1
    return values


@plugin(category="nurbscurve-queries", pluggable_name="curve_continuity", requires=["Rhino"])
def nurbscurve_curve_continuity(curve):
    return curve.degree - max(curve.multiplicities[1:-1], default=0)


@plugin(category="nurbscurve-queries", pluggable_name="curve_degree", requires=["Rhino"])
def nurbscurve_curve_degree(curve):
    return _curve(curve).degree


@plugin(category="nurbscurve-queries", pluggable_name="curve_is_rational", requires=["Rhino"])
def nurbscurve_curve_is_rational(curve):
    return _curve(curve).is_rational


@plugin(category="nurbscurve-queries", pluggable_name="curve_domain", requires=["Rhino"])
def nurbscurve_curve_domain(curve):
    return _curve(curve).domain


@plugin(category="nurbscurve-queries", pluggable_name="curve_length", requires=["Rhino"])
def nurbscurve_curve_length(curve):
    return curve.native_curve.GetLength()


@plugin(category="nurbscurve-queries", pluggable_name="curve_is_closed", requires=["Rhino"])
def nurbscurve_curve_is_closed(curve):
    return _curve(curve).is_closed


@plugin(category="nurbscurve-queries", pluggable_name="curve_is_periodic", requires=["Rhino"])
def nurbscurve_curve_is_periodic(curve):
    return _curve(curve).is_periodic


@plugin(category="nurbscurve-evaluation", pluggable_name="curve_point_at", requires=["Rhino"])
def nurbscurve_curve_point_at(curve, t, world=True):
    value = curve.native_curve.PointAt(t)
    return Point(value.X, value.Y, value.Z)


@plugin(category="nurbscurve-evaluation", pluggable_name="curve_normal_at", requires=["Rhino"])
def nurbscurve_curve_normal_at(curve, t, world=True):
    normal = curve.native_curve.CurvatureAt(t)
    if not normal.Unitize():
        return None
    return Vector(normal.X, normal.Y, normal.Z)


@plugin(category="nurbscurve-evaluation", pluggable_name="curve_tangent_at", requires=["Rhino"])
def nurbscurve_curve_tangent_at(curve, t, world=True):
    value = curve.native_curve.TangentAt(t)
    return Vector(value.X, value.Y, value.Z)


@plugin(category="nurbscurve-evaluation", pluggable_name="curve_curvature_at", requires=["Rhino"])
def nurbscurve_curve_curvature_at(curve, t):
    value = curve.native_curve.CurvatureAt(t)
    return Vector(value.X, value.Y, value.Z)


@plugin(category="nurbscurve-operations", pluggable_name="curve_transform", requires=["Rhino"])
def nurbscurve_curve_transform(curve, transformation):
    from compas_rhino.conversions import transformation_to_rhino

    curve.native_curve.Transform(transformation_to_rhino(transformation))


@plugin(category="nurbscurve-operations", pluggable_name="curve_reverse", requires=["Rhino"])
def nurbscurve_curve_reverse(curve):
    curve.native_curve.Reverse()


@plugin(category="nurbscurve-operations", pluggable_name="curve_closest_point", requires=["Rhino"])
def nurbscurve_curve_closest_point(curve, point, return_parameter=False):
    return _curve(curve).closest_point(point, return_parameter)


@plugin(category="nurbscurve-operations", pluggable_name="curve_divide_by_count", requires=["Rhino"])
def nurbscurve_curve_divide_by_count(curve, count, return_points=False):
    parameters = list(curve.native_curve.DivideByCount(count, True))
    if return_points:
        return parameters, [curve.point_at(t) for t in parameters]
    return parameters


@plugin(category="nurbscurve-operations", pluggable_name="curve_divide_by_length", requires=["Rhino"])
def nurbscurve_curve_divide_by_length(curve, length, return_points=False):
    parameters = list(curve.native_curve.DivideByLength(length, True))
    if return_points:
        return parameters, [curve.point_at(t) for t in parameters]
    return parameters


@plugin(category="nurbssurface-factories", pluggable_name="from_cylinder", requires=["Rhino"])
def nurbssurface_from_cylinder(cylinder):
    from compas_rhino.geometry.surfaces.nurbs import RhinoNurbsSurface

    native = RhinoNurbsSurface.from_cylinder(cylinder).native_surface
    return NurbsSurface(native)


@plugin(category="nurbssurface-factories", pluggable_name="from_extrusion", requires=["Rhino"])
def nurbssurface_from_extrusion(curve, vector):
    import Rhino

    from compas_rhino.conversions import curve_to_rhino
    from compas_rhino.conversions import vector_to_rhino

    return NurbsSurface(Rhino.Geometry.Surface.CreateExtrusion(curve_to_rhino(curve), vector_to_rhino(vector)).ToNurbsSurface())


@plugin(category="nurbssurface-factories", pluggable_name="from_frame", requires=["Rhino"])
def nurbssurface_from_frame(frame):
    from compas_rhino.geometry.surfaces.nurbs import RhinoNurbsSurface

    native = RhinoNurbsSurface.from_frame(frame).native_surface
    return NurbsSurface(native)


@plugin(category="nurbssurface-factories", pluggable_name="from_native", requires=["Rhino"])
def nurbssurface_from_native(native_surface):
    return NurbsSurface(native_surface.ToNurbsSurface())


@plugin(category="nurbssurface-factories", pluggable_name="from_parameters", requires=["Rhino"])
def nurbssurface_from_parameters(points, weights, knots_u, knots_v, mults_u, mults_v, degree_u, degree_v, is_periodic_u=False, is_periodic_v=False):
    from compas_rhino.geometry.surfaces.nurbs import RhinoNurbsSurface

    native = RhinoNurbsSurface.from_parameters(points, weights, knots_u, knots_v, mults_u, mults_v, degree_u, degree_v, is_periodic_u, is_periodic_v).native_surface
    return NurbsSurface(native)


@plugin(category="nurbssurface-factories", pluggable_name="from_plane", requires=["Rhino"])
def nurbssurface_from_plane(plane):
    from compas_rhino.geometry.surfaces.nurbs import RhinoNurbsSurface

    native = RhinoNurbsSurface.from_plane(plane).native_surface
    return NurbsSurface(native)


@plugin(category="nurbssurface-factories", pluggable_name="from_points", requires=["Rhino"])
def nurbssurface_from_points(points, degree_u=3, degree_v=3):
    from compas_rhino.geometry.surfaces.nurbs import RhinoNurbsSurface

    native = RhinoNurbsSurface.from_points(points, degree_u, degree_v).native_surface
    return NurbsSurface(native)


@plugin(category="nurbssurface-factories", pluggable_name="from_sphere", requires=["Rhino"])
def nurbssurface_from_sphere(sphere):
    from compas_rhino.geometry.surfaces.nurbs import RhinoNurbsSurface

    native = RhinoNurbsSurface.from_sphere(sphere).native_surface
    return NurbsSurface(native)


@plugin(category="nurbssurface-factories", pluggable_name="from_torus", requires=["Rhino"])
def nurbssurface_from_torus(torus):
    from compas_rhino.geometry.surfaces.nurbs import RhinoNurbsSurface

    native = RhinoNurbsSurface.from_torus(torus).native_surface
    return NurbsSurface(native)


@plugin(category="nurbssurface-queries", pluggable_name="surface_points", requires=["Rhino"])
def nurbssurface_surface_points(surface):
    native = surface.native_surface
    return [[Point(*native.Points.GetControlPoint(u, v).Location) for u in range(native.Points.CountU)] for v in range(native.Points.CountV)]


@plugin(category="nurbssurface-queries", pluggable_name="surface_weights", requires=["Rhino"])
def nurbssurface_surface_weights(surface):
    return _surface(surface).weights


@plugin(category="nurbssurface-queries", pluggable_name="surface_knots_u", requires=["Rhino"])
def nurbssurface_surface_knots_u(surface):
    return _surface(surface).knots_u


@plugin(category="nurbssurface-queries", pluggable_name="surface_knots_v", requires=["Rhino"])
def nurbssurface_surface_knots_v(surface):
    return _surface(surface).knots_v


@plugin(category="nurbssurface-queries", pluggable_name="surface_mults_u", requires=["Rhino"])
def nurbssurface_surface_mults_u(surface):
    return _surface(surface).mults_u


@plugin(category="nurbssurface-queries", pluggable_name="surface_mults_v", requires=["Rhino"])
def nurbssurface_surface_mults_v(surface):
    return _surface(surface).mults_v


@plugin(category="nurbssurface-queries", pluggable_name="surface_degree_u", requires=["Rhino"])
def nurbssurface_surface_degree_u(surface):
    return _surface(surface).degree_u


@plugin(category="nurbssurface-queries", pluggable_name="surface_degree_v", requires=["Rhino"])
def nurbssurface_surface_degree_v(surface):
    return _surface(surface).degree_v


@plugin(category="nurbssurface-queries", pluggable_name="surface_domain_u", requires=["Rhino"])
def nurbssurface_surface_domain_u(surface):
    domain = surface.native_surface.Domain(0)
    return domain.T0, domain.T1


@plugin(category="nurbssurface-queries", pluggable_name="surface_domain_v", requires=["Rhino"])
def nurbssurface_surface_domain_v(surface):
    domain = surface.native_surface.Domain(1)
    return domain.T0, domain.T1


@plugin(category="nurbssurface-queries", pluggable_name="surface_is_periodic_u", requires=["Rhino"])
def nurbssurface_surface_is_periodic_u(surface):
    return _surface(surface).is_periodic_u


@plugin(category="nurbssurface-queries", pluggable_name="surface_is_periodic_v", requires=["Rhino"])
def nurbssurface_surface_is_periodic_v(surface):
    return _surface(surface).is_periodic_v


@plugin(category="nurbssurface-evaluation", pluggable_name="surface_isocurve_u", requires=["Rhino"])
def nurbssurface_surface_isocurve_u(surface, u):
    return NurbsCurve(surface.native_surface.IsoCurve(1, u).ToNurbsCurve())


@plugin(category="nurbssurface-evaluation", pluggable_name="surface_isocurve_v", requires=["Rhino"])
def nurbssurface_surface_isocurve_v(surface, v):
    return NurbsCurve(surface.native_surface.IsoCurve(0, v).ToNurbsCurve())


@plugin(category="nurbssurface-evaluation", pluggable_name="surface_boundary", requires=["Rhino"])
def nurbssurface_surface_boundary(surface):
    u0, u1 = surface.domain_u
    v0, v1 = surface.domain_v
    return [surface.isocurve_u(u0), surface.isocurve_v(v1), surface.isocurve_u(u1), surface.isocurve_v(v0)]


@plugin(category="nurbssurface-evaluation", pluggable_name="surface_point_at", requires=["Rhino"])
def nurbssurface_surface_point_at(surface, u, v):
    value = surface.native_surface.PointAt(u, v)
    return Point(value.X, value.Y, value.Z)


@plugin(category="nurbssurface-evaluation", pluggable_name="surface_normal_at", requires=["Rhino"])
def nurbssurface_surface_normal_at(surface, u, v):
    value = surface.native_surface.NormalAt(u, v)
    return Vector(value.X, value.Y, value.Z)


@plugin(category="nurbssurface-evaluation", pluggable_name="surface_frame_at", requires=["Rhino"])
def nurbssurface_surface_frame_at(surface, u, v):
    return _surface(surface).frame_at(u, v)


@plugin(category="nurbssurface-evaluation", pluggable_name="surface_closest_point", requires=["Rhino"])
def nurbssurface_surface_closest_point(surface, point, return_parameters=False):
    return _surface(surface).closest_point(point, return_parameters)


@plugin(category="nurbssurface-operations", pluggable_name="surface_transform", requires=["Rhino"])
def nurbssurface_surface_transform(surface, transformation):
    from compas_rhino.conversions import transformation_to_rhino

    surface.native_surface.Transform(transformation_to_rhino(transformation))


@plugin(category="nurbssurface-operations", pluggable_name="surface_to_brep", requires=["Rhino"])
def nurbssurface_surface_to_brep(surface):
    from compas.geometry import Brep

    return Brep(surface.native_surface.ToBrep())


@plugin(category="nurbssurface-factories", pluggable_name="from_fill", requires=["Rhino"])
def nurbssurface_from_fill(curve1, curve2, curve3=None, curve4=None, style="stretch"):
    """Create the ruled surface supported by Rhino's two-curve fill operation."""
    if curve3 is not None or curve4 is not None or style != "stretch":
        raise NotImplementedError("Rhino fill currently supports two curves and style='stretch'.")
    import Rhino

    from compas_rhino.conversions import curve_to_rhino

    native = Rhino.Geometry.NurbsSurface.CreateRuledSurface(curve_to_rhino(curve1), curve_to_rhino(curve2))
    return NurbsSurface(native)
