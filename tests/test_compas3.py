"""Behavior tests to run inside the CAD host against COMPAS 3."""

import compas.geometry as g
import pytest
from compas.datastructures import Graph
from compas.datastructures import Mesh
from compas.datastructures import VolMesh
from compas.scene import Scene

pytest.importorskip("Rhino")


def specimens():
    points = [[0, 0, 0], [2, 0, 0], [2, 2, 0], [0, 2, 0]]
    return [
        g.Point(0, 0, 0),
        g.Vector(1, 0, 0),
        g.Frame.worldXY(),
        g.Plane.worldXY(),
        g.Line(points[0], points[1]),
        g.Polyline(points),
        g.Polygon(points),
        g.Pointcloud(points),
        g.Arc(1, 0, 1),
        g.Circle(1),
        g.Ellipse(2, 1),
        g.Bezier(points),
        g.LineCurve(points[0], points[1]),
        g.Hyperbola(2, 1),
        g.Parabola(1),
        g.Box(1),
        g.Sphere(1),
        g.Cone(1, 2),
        g.Cylinder(1, 2),
        g.Capsule(1, 2),
        g.Torus(2, 1),
        g.Polyhedron.from_platonicsolid(6),
        g.PolygonalSurface(points, [[0, 1, 2, 3]]),
        g.PlanarRegion(points),
        g.PlanarSurface(),
        g.SphericalSurface(1),
        g.CylindricalSurface(1),
        g.ConicalSurface(1, 2),
        g.ToroidalSurface(2, 1),
        Mesh.from_vertices_and_faces(points, [[0, 1, 2, 3]]),
        Graph.from_nodes_and_edges(points, [[0, 1], [1, 2]]),
        VolMesh.from_meshgrid(nx=1, ny=1, nz=1),
    ]


@pytest.mark.parametrize("item", specimens(), ids=lambda item: type(item).__name__)
def test_draw_compas3_geometry(item):
    before = item.__data__
    scene = Scene(context="Rhino")
    obj = scene.add(item)
    try:
        drawn = obj.draw()
        assert drawn
        assert item.__data__ == before
    finally:
        scene.clear(clear_scene=False)


def test_nurbs_surface_weighted_rectangular_roundtrip():
    from compas.data import json_dumps
    from compas.data import json_loads

    surface = g.NurbsSurface.from_parameters(
        [[[0, 0, 0], [1, 0, 1], [2, 0, 0]], [[0, 3, 0], [1, 3, 2], [2, 3, 0]]],
        [[1, 2, 1], [1, 2, 1]],
        [0, 1],
        [0, 1],
        [3, 3],
        [2, 2],
        2,
        1,
    )
    restored = json_loads(json_dumps(surface))
    assert type(restored) is g.NurbsSurface
    assert len(restored.control_points) == 2
    assert len(restored.control_points[0]) == 3
    assert restored.weights == surface.weights
    assert restored.mults_u == [3, 3]
    assert restored.mults_v == [2, 2]
    for u, v in [(0, 0), (0.2, 0.7), (1, 1)]:
        assert list(restored.point_at(u, v)) == pytest.approx(list(surface.point_at(u, v)))


def test_brep_roundtrip_copy_transform_and_topology():
    from compas.data import json_dumps
    from compas.data import json_loads

    brep = g.Brep.from_box(g.Box(1))
    with g.brep_json_context(backend="rhino", units="mm"):
        restored = json_loads(json_dumps(brep))
    assert type(restored) is g.Brep
    assert restored.is_valid
    assert restored.volume == pytest.approx(1)
    assert len(restored.vertices) == 8
    assert len(restored.faces) == 6
    clone = restored.copy()
    restored.transform(g.Translation.from_vector([2, 0, 0]))
    assert list(clone.centroid) == pytest.approx([0, 0, 0])
    assert list(restored.centroid) == pytest.approx([2, 0, 0])
    tessellation = restored.to_tessellation()
    assert tessellation.number_of_triangles >= 12
    assert len(tessellation.vertex_normals) == tessellation.number_of_vertices
    assert len(tessellation.polylines) == 12


@pytest.mark.parametrize("operation, expected", [("union", 1.671875), ("difference", 0.671875), ("intersection", 0.328125)])
def test_mesh_boolean_volume(operation, expected):
    first = g.Box(1).to_tessellation().to_vertices_and_triangles()
    second = g.Box(1, frame=g.Frame([0.5, 0.25, 0.125], [1, 0, 0], [0, 1, 0])).to_tessellation().to_vertices_and_triangles()
    vertices, faces = getattr(g, "boolean_" + operation + "_mesh_mesh")(A=first, B=second)
    assert all(len(face) == 3 for face in faces)
    assert Mesh.from_vertices_and_faces(vertices, faces).volume() == pytest.approx(expected)


@pytest.mark.parametrize(
    "factory, shape",
    [
        ("from_box", g.Box(1)),
        ("from_sphere", g.Sphere(1)),
        ("from_cylinder", g.Cylinder(1, 2)),
        ("from_cone", g.Cone(1, 2)),
        ("from_torus", g.Torus(2, 0.5)),
    ],
)
def test_brep_primitive_roundtrip(factory, shape):
    from compas.data import json_dumps
    from compas.data import json_loads

    original = getattr(g.Brep, factory)(shape)
    with g.brep_json_context(backend="rhino", units="mm"):
        restored = json_loads(json_dumps(original))
    assert restored.is_valid
    assert restored.volume == pytest.approx(original.volume)


def test_parent_transform_changes_are_visible_on_redraw():
    from compas.scene import Scene

    scene = Scene(context="Rhino")
    parent = scene.add_group("parent")
    point = g.Point(0, 0, 0)
    obj = scene.add(point, parent=parent)
    for x in [2, 4]:
        parent.transformation = g.Translation.from_vector([x, 0, 0])
        try:
            drawn = obj.draw()
            import scriptcontext as sc

            location = sc.doc.Objects.Find(drawn[0]).Geometry.Location
            assert [location.X, location.Y, location.Z] == pytest.approx([x, 0, 0])
        finally:
            scene.clear(clear_scene=False)
    assert list(point) == [0, 0, 0]


def test_disconnected_brep_topology():
    import Rhino

    first = g.Brep.from_box(g.Box(1))
    second = g.Brep.from_box(g.Box(1, frame=g.Frame([3, 0, 0], [1, 0, 0], [0, 1, 0])))
    native = Rhino.Geometry.Brep()
    native.Append(first.native_brep)
    native.Append(second.native_brep)
    compound = g.Brep.from_native(native)
    assert len(compound.shells) == 2
    assert len(compound.solids) == 2
    assert all(solid.volume == pytest.approx(1) for solid in compound.solids)


def test_core_brep_shared_topology_and_adjacency():
    brep = g.Brep.from_box(g.Box(1))
    vertex = brep.vertices[0]
    assert len(brep.vertex_edges(vertex)) == 3
    assert len(brep.vertex_neighbors(vertex)) == 3
    assert len(brep.vertex_faces(vertex)) == 3
    assert all(isinstance(face, g.BrepFace) for face in brep.faces)
    brep.transform(g.Translation.from_vector([3, 0, 0]))
    assert brep.vertices[0] is not vertex
    assert len(brep.vertex_neighbors(brep.vertices[0])) == 3


def test_cylinder_conversion_keeps_its_center():
    import Rhino

    from compas_rhino.conversions import cylinder_to_rhino

    for frame in [g.Frame.worldXY(), g.Frame([4, 5, 6], [0, 1, 0], [0, 0, 1])]:
        cylinder = g.Cylinder(2, 6, frame=frame)
        native = cylinder_to_rhino(cylinder).ToBrep(True, True)
        center = Rhino.Geometry.VolumeMassProperties.Compute(native).Centroid
        assert [center.X, center.Y, center.Z] == pytest.approx(list(frame.point))


def test_named_rhino_transform_fields_preserve_all_matrix_entries():
    from compas_rhino.conversions import transformation_matrix_to_rhino
    from compas_rhino.conversions import transformation_to_rhino

    matrix = [[1, 2, 3, 4], [5, 6, 7, 8], [9, 10, 11, 12], [0.1, 0.2, 0.3, 1]]
    for native in [transformation_matrix_to_rhino(matrix), transformation_to_rhino(g.Transformation(matrix))]:
        assert [[native[i, j] for j in range(4)] for i in range(4)] == matrix


def test_mesh_boolean_accepts_numpy_buffers():
    import numpy as np

    first = g.Box(1).to_tessellation()
    second = g.Box(1, frame=g.Frame([0.5, 0.25, 0.125], [1, 0, 0], [0, 1, 0])).to_tessellation()
    A = (np.array(first.vertices, dtype=np.float32), np.array(first.triangles, dtype=np.int64))
    B = (np.array(second.vertices, dtype=np.float32), np.array(second.triangles, dtype=np.int64))
    vertices, faces = g.boolean_union_mesh_mesh(A, B)
    assert Mesh.from_vertices_and_faces(vertices, faces).volume() == pytest.approx(1.671875)


def test_trimesh_slice():
    sphere = g.Sphere(1).to_tessellation(nu=32, nv=16).to_vertices_and_triangles()
    polylines = g.trimesh_slice(sphere, [g.Plane([0, 0, 0], [0, 0, 1]), g.Plane([0, 0, 0.5], [0, 0, 1])])
    assert len(polylines) == 2
    radii = [max((x * x + y * y) ** 0.5 for x, y, _ in polyline) for polyline in polylines]
    assert radii == pytest.approx([1, 0.75**0.5], rel=0.02)


def test_brep_classification_and_bounds():
    box = g.Brep.from_box(g.Box(2))
    assert box.type == g.BrepType.SOLID
    assert box.orientation == g.BrepOrientation.FORWARD
    assert box.is_valid and box.is_closed and box.is_solid and box.is_manifold and box.is_orientable
    assert not box.is_surface and not box.is_infinite and not box.is_compound and not box.is_shell
    aabb = box.aabb
    assert [aabb.xsize, aabb.ysize, aabb.zsize] == pytest.approx([2, 2, 2])
    with pytest.raises(NotImplementedError):
        box.is_convex
    face = g.Brep.from_plane(g.Plane.worldXY())
    assert face.type == g.BrepType.FACE and face.is_surface
    with pytest.raises(NotImplementedError):
        face.orientation


def test_brep_copy_is_independent():
    brep = g.Brep.from_box(g.Box(1))
    copy = brep.copy()
    copy.transform(g.Translation.from_vector([5, 0, 0]))
    assert list(brep.centroid) == pytest.approx([0, 0, 0])
    assert list(copy.centroid) == pytest.approx([5, 0, 0])


def test_brep_tessellation_resolution_uses_degrees():
    sphere = g.Brep.from_sphere(g.Sphere(1))
    coarse = sphere.to_tessellation(linear_deflection=0.1, angular_deflection=30)
    fine = sphere.to_tessellation(linear_deflection=0.001, angular_deflection=5)
    assert fine.number_of_triangles > coarse.number_of_triangles


def test_brep_step_roundtrip(tmp_path):
    path = tmp_path / "box.step"
    g.Brep.from_box(g.Box(1)).to_step(path)
    restored = g.Brep.from_step(path)
    assert restored.volume == pytest.approx(1)


def test_curve_and_surface_from_native():
    import Rhino

    curve = g.Curve.from_native(Rhino.Geometry.LineCurve(Rhino.Geometry.Point3d(0, 0, 0), Rhino.Geometry.Point3d(2, 0, 0)))
    assert list(curve.point_at(curve.domain[1])) == pytest.approx([2, 0, 0])
    plane = Rhino.Geometry.PlaneSurface(Rhino.Geometry.Plane.WorldXY, Rhino.Geometry.Interval(0, 1), Rhino.Geometry.Interval(0, 1))
    surface = g.Surface.from_native(plane)
    assert list(surface.point_at(1, 1)) == pytest.approx([1, 1, 0])


def test_scene_detects_the_rhino_context_in_rhino_scripts():
    import Rhino
    import scriptcontext

    assert isinstance(scriptcontext.doc, Rhino.RhinoDoc)
    assert Scene().context == "Rhino"
