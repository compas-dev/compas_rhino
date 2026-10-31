"""Rhino operations for the shared COMPAS Brep wrapper."""

from compas.geometry import Brep
from compas.plugins import plugin
from compas.tolerance import TOL


def _adapter(brep):
    from compas_rhino.geometry.brep import RhinoBrep

    return RhinoBrep.from_native(brep.native_brep)


def _wrap(result):
    if isinstance(result, list):
        import Rhino

        native = Rhino.Geometry.Brep()
        for item in result:
            native.Append(item.native_brep)
        return Brep(native)
    return Brep(result.native_brep)


@plugin(category="brep-factories", requires=["Rhino"], priority=100)
def from_box(*args, **kwargs):
    from compas_rhino.geometry.brep import RhinoBrep

    return _wrap(RhinoBrep.from_box(*args, **kwargs))


@plugin(category="brep-factories", requires=["Rhino"], priority=100)
def from_brepfaces(*args, **kwargs):
    from compas_rhino.geometry.brep import RhinoBrep

    return _wrap(RhinoBrep.from_brepfaces(*args, **kwargs))


@plugin(category="brep-factories", requires=["Rhino"], priority=100)
def from_breps(*args, **kwargs):
    from compas_rhino.geometry.brep import RhinoBrep

    return _wrap(RhinoBrep.from_breps(*args, **kwargs))


@plugin(category="brep-factories", requires=["Rhino"], priority=100)
def from_cone(*args, **kwargs):
    from compas_rhino.geometry.brep import RhinoBrep

    return _wrap(RhinoBrep.from_cone(*args, **kwargs))


@plugin(category="brep-factories", requires=["Rhino"], priority=100)
def from_cylinder(*args, **kwargs):
    from compas_rhino.geometry.brep import RhinoBrep

    return _wrap(RhinoBrep.from_cylinder(*args, **kwargs))


@plugin(category="brep-factories", requires=["Rhino"], priority=100)
def from_curves(*args, **kwargs):
    from compas_rhino.geometry.brep import RhinoBrep

    return _wrap(RhinoBrep.from_curves(*args, **kwargs))


@plugin(category="brep-factories", requires=["Rhino"], priority=100)
def from_extrusion(*args, **kwargs):
    from compas_rhino.geometry.brep import RhinoBrep

    return _wrap(RhinoBrep.from_extrusion(*args, **kwargs))


@plugin(category="brep-factories", requires=["Rhino"], priority=100)
def from_loft(*args, **kwargs):
    from compas_rhino.geometry.brep import RhinoBrep

    return _wrap(RhinoBrep.from_loft(*args, **kwargs))


@plugin(category="brep-factories", requires=["Rhino"], priority=100)
def from_mesh(*args, **kwargs):
    from compas_rhino.geometry.brep import RhinoBrep

    return _wrap(RhinoBrep.from_mesh(*args, **kwargs))


@plugin(category="brep-factories", requires=["Rhino"], priority=100)
def from_pipe(*args, **kwargs):
    from compas_rhino.geometry.brep import RhinoBrep

    return _wrap(RhinoBrep.from_pipe(*args, **kwargs))


@plugin(category="brep-factories", requires=["Rhino"], priority=100)
def from_plane(*args, **kwargs):
    from compas_rhino.geometry.brep import RhinoBrep

    return _wrap(RhinoBrep.from_plane(*args, **kwargs))


@plugin(category="brep-factories", requires=["Rhino"], priority=100)
def from_polygons(*args, **kwargs):
    from compas_rhino.geometry.brep import RhinoBrep

    return _wrap(RhinoBrep.from_polygons(*args, **kwargs))


@plugin(category="brep-factories", requires=["Rhino"], priority=100)
def from_sphere(*args, **kwargs):
    from compas_rhino.geometry.brep import RhinoBrep

    return _wrap(RhinoBrep.from_sphere(*args, **kwargs))


@plugin(category="brep-factories", requires=["Rhino"], priority=100)
def from_sweep(*args, **kwargs):
    from compas_rhino.geometry.brep import RhinoBrep

    return _wrap(RhinoBrep.from_sweep(*args, **kwargs))


@plugin(category="brep-factories", requires=["Rhino"], priority=100)
def from_torus(*args, **kwargs):
    from compas_rhino.geometry.brep import RhinoBrep

    return _wrap(RhinoBrep.from_torus(*args, **kwargs))


@plugin(category="brep-factories", requires=["Rhino"], priority=100)
def from_native(native_brep):
    return Brep(native_brep)


@plugin(category="brep-serialization", requires=["Rhino"], priority=100)
def brep_to_data(brep):
    return _adapter(brep).__data__


@plugin(category="brep-serialization", requires=["Rhino"], priority=100)
def brep_rebuild(brep, data):
    from compas_rhino.geometry.brep import RhinoBrep

    brep._native_brep = RhinoBrep.__from_data__(data).native_brep


@plugin(category="brep-queries", requires=["Rhino"], priority=100)
def brep_area(brep):
    return _adapter(brep).area


@plugin(category="brep-queries", requires=["Rhino"], priority=100)
def brep_centroid(brep):
    return _adapter(brep).centroid


@plugin(category="brep-queries", requires=["Rhino"], priority=100)
def brep_frame(brep):
    return _adapter(brep).frame


@plugin(category="brep-queries", requires=["Rhino"], priority=100)
def brep_volume(brep):
    return _adapter(brep).volume


class _Classification(dict):
    def __missing__(self, key):
        raise NotImplementedError("Rhino does not implement Brep classification: " + key)


@plugin(category="brep-queries", requires=["Rhino"], priority=100)
def brep_classification(brep):
    native = brep.native_brep
    orientation = int(native.SolidOrientation)
    values = _Classification(
        is_valid=native.IsValid,
        is_closed=native.IsSolid,
        is_manifold=native.IsManifold,
        is_surface=native.IsSurface,
        is_solid=native.IsSolid,
        is_infinite=False,
    )
    if orientation:
        values["orientation"] = 0 if orientation > 0 else 1
    if native.IsSolid:
        values["type"] = 2
    elif native.IsSurface:
        values["type"] = 4
    return values


@plugin(category="brep-queries", requires=["Rhino"], priority=100)
def brep_topology(brep):
    from compas_rhino.geometry.brep.edge import RhinoBrepEdge
    from compas_rhino.geometry.brep.face import RhinoBrepFace
    from compas_rhino.geometry.brep.loop import RhinoBrepLoop
    from compas_rhino.geometry.brep.trim import RhinoBrepTrim
    from compas_rhino.geometry.brep.vertex import RhinoBrepVertex

    cached = getattr(brep, "_compas_rhino_topology", None)
    if cached is not None and cached[0] is brep.native_brep:
        return {key: list(values) for key, values in cached[1].items()}
    native = brep.native_brep
    vertices = [RhinoBrepVertex(vertex) for vertex in native.Vertices]
    edges = [RhinoBrepEdge(edge) for edge in native.Edges]
    trims = [RhinoBrepTrim(trim) for trim in native.Trims]
    for component in [*edges, *trims]:
        native_component = component.native_edge if isinstance(component, RhinoBrepEdge) else component.native_trim
        component._start_vertex = vertices[native_component.StartVertex.VertexIndex]
        component._end_vertex = vertices[native_component.EndVertex.VertexIndex]

    class TopologyLoop(RhinoBrepLoop):
        @property
        def edges(self):
            return [edges[trim.Edge.EdgeIndex] for trim in self.native_loop.Trims if trim.Edge is not None]

    loops = [TopologyLoop(loop) for loop in native.Loops]
    for loop in loops:
        loop._trims = [trims[trim.TrimIndex] for trim in loop.native_loop.Trims]

    class TopologyFace(RhinoBrepFace):
        @property
        def edges(self):
            return [edges[index] for index in self.native_face.AdjacentEdges()]

    faces = [TopologyFace(face) for face in native.Faces]
    for face in faces:
        face._loops = [loops[loop.LoopIndex] for loop in face.native_face.Loops]
    components = native.GetConnectedComponents()
    topology = dict(
        vertices=vertices,
        edges=edges,
        trims=trims,
        loops=loops,
        faces=faces,
        shells=[Brep(component) for component in components],
        solids=[Brep(component.DuplicateBrep()) for component in components if component.IsSolid],
    )
    brep._compas_rhino_topology = (native, topology)
    return {key: list(values) for key, values in topology.items()}


@plugin(category="brep-operations", requires=["Rhino"], priority=100)
def brep_tessellate(brep, linear_deflection=None, angular_deflection=None, **kwargs):
    import Rhino
    from compas.datastructures import Mesh
    from compas.geometry import Polyline

    from compas_rhino.conversions import mesh_to_compas

    parameters = Rhino.Geometry.MeshingParameters.Default
    if linear_deflection is not None:
        parameters.Tolerance = linear_deflection
    if angular_deflection is not None:
        parameters.RefineAngle = angular_deflection
    result = Mesh()
    for native in Rhino.Geometry.Mesh.CreateFromBrep(brep.native_brep, parameters):
        native.Faces.ConvertQuadsToTriangles()
        result.join(mesh_to_compas(native))
    edges = []
    for edge in brep.native_brep.Edges:
        parameters = edge.DivideByCount(32, True)
        edges.append(Polyline([[edge.PointAt(t).X, edge.PointAt(t).Y, edge.PointAt(t).Z] for t in parameters]))
    return result, edges


@plugin(category="brep-operations", requires=["Rhino"], priority=100)
def brep_contains(brep, object):
    return _adapter(brep).contains(object)


@plugin(category="brep-operations", requires=["Rhino"], priority=100)
def brep_flip(brep):
    brep.native_brep.Flip()
    brep._compas_rhino_topology = None
    return brep


@plugin(category="brep-operations", requires=["Rhino"], priority=100)
def brep_cap_planar_holes(brep, tolerance=None):
    return Brep(brep.native_brep.CapPlanarHoles(TOL.absolute if tolerance is None else tolerance))


@plugin(category="brep-operations", requires=["Rhino"], priority=100)
def brep_split(brep, cutter):
    return [Brep(native) for native in brep.native_brep.Split(cutter.native_brep, TOL.absolute)]


@plugin(category="brep-operations", requires=["Rhino"], priority=100)
def brep_trimmed(brep, plane):
    return _wrap(_adapter(brep).trimmed(plane))


@plugin(category="brep-operations", requires=["Rhino"], priority=100)
def from_boolean_difference(brep_a, brep_b):
    from compas_rhino.geometry.brep import RhinoBrep

    a = brep_a if isinstance(brep_a, list) else [brep_a]
    b = brep_b if isinstance(brep_b, list) else [brep_b]
    return _wrap(RhinoBrep.from_boolean_difference([_adapter(item) for item in a], [_adapter(item) for item in b]))


@plugin(category="brep-operations", requires=["Rhino"], priority=100)
def from_boolean_intersection(brep_a, brep_b):
    from compas_rhino.geometry.brep import RhinoBrep

    a = brep_a if isinstance(brep_a, list) else [brep_a]
    b = brep_b if isinstance(brep_b, list) else [brep_b]
    return _wrap(RhinoBrep.from_boolean_intersection([_adapter(item) for item in a], [_adapter(item) for item in b]))


@plugin(category="brep-operations", requires=["Rhino"], priority=100)
def from_boolean_union(brep_a, brep_b):
    from compas_rhino.geometry.brep import RhinoBrep

    a = brep_a if isinstance(brep_a, list) else [brep_a]
    b = brep_b if isinstance(brep_b, list) else [brep_b]
    return _wrap(RhinoBrep.from_boolean_union([_adapter(item) for item in a], [_adapter(item) for item in b]))


@plugin(category="brep-operations", requires=["Rhino"], priority=100)
def brep_transform(brep, transformation):
    from compas_rhino.conversions import transformation_to_rhino

    brep.native_brep.Transform(transformation_to_rhino(transformation))
    brep._compas_rhino_topology = None
