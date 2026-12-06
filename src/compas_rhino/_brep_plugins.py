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


@plugin(category="brep-io", requires=["Rhino"], priority=100)
def from_iges(filename):
    from compas_rhino.geometry.brep import RhinoBrep

    return _wrap(RhinoBrep.from_iges(str(filename)))


@plugin(category="brep-io", requires=["Rhino"], priority=100)
def from_step(filename):
    from compas_rhino.geometry.brep import RhinoBrep

    return _wrap(RhinoBrep.from_step(str(filename)))


@plugin(category="brep-io", requires=["Rhino"], priority=100)
def brep_to_step(brep, filepath):
    _adapter(brep).to_step(str(filepath))


@plugin(category="brep-factories", requires=["Rhino"], priority=100)
def from_native(native_brep):
    return Brep(native_brep)


@plugin(category="brep-interchange", pluggable_name="rhino.read", requires=["Rhino"])
def read_brep_interchange(data):
    """Reconstruct BRep interchange data as one native Rhino BRep."""
    import Rhino.Geometry as rg

    from compas_rhino.brep_codec import read_brep

    native = read_brep(data)
    if not isinstance(native, tuple):
        return native
    # A core Brep wraps one native BRep, so join the solids of a compound.
    compound = rg.Brep()
    for solid in native:
        compound.Append(solid)
    return compound


@plugin(category="brep-interchange", pluggable_name="rhino.write", requires=["Rhino"])
def write_brep_interchange(native, *, units):
    """Write a native Rhino BRep as BRep interchange data."""
    from compas_rhino.brep_codec import write_brep

    return write_brep(native, units=units)


@plugin(category="brep-interchange", pluggable_name="writer_backend", requires=["Rhino"])
def brep_interchange_writer_backend(native):
    """Claim native Rhino BReps for the Rhino interchange writer."""
    import Rhino.Geometry as rg

    return "rhino" if isinstance(native, rg.Brep) else None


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


# ==============================================================================
# Classification
# ==============================================================================


def _unsupported(query):
    raise NotImplementedError("Rhino does not provide the Brep query: " + query)


def _components(brep):
    return brep.native_brep.GetConnectedComponents()


@plugin(category="brep-queries", requires=["Rhino"], priority=100)
def brep_orientation(brep):
    import Rhino

    orientation = brep.native_brep.SolidOrientation
    if orientation == Rhino.Geometry.BrepSolidOrientation.Outward:
        return 0
    if orientation == Rhino.Geometry.BrepSolidOrientation.Inward:
        return 1
    _unsupported("orientation of a Brep that is not a closed solid")


@plugin(category="brep-queries", requires=["Rhino"], priority=100)
def brep_type(brep):
    native = brep.native_brep
    if len(_components(brep)) > 1:
        return 0
    if native.IsSolid:
        return 2
    if native.IsSurface:
        return 4
    return 3


@plugin(category="brep-queries", requires=["Rhino"], priority=100)
def brep_is_valid(brep):
    return brep.native_brep.IsValid


@plugin(category="brep-queries", requires=["Rhino"], priority=100)
def brep_is_orientable(brep):
    import Rhino

    orientations = (Rhino.Geometry.BrepSolidOrientation.Inward, Rhino.Geometry.BrepSolidOrientation.Outward)
    return brep.native_brep.SolidOrientation in orientations


@plugin(category="brep-queries", requires=["Rhino"], priority=100)
def brep_is_closed(brep):
    return brep.native_brep.IsSolid


@plugin(category="brep-queries", requires=["Rhino"], priority=100)
def brep_is_infinite(brep):
    return False


@plugin(category="brep-queries", requires=["Rhino"], priority=100)
def brep_is_convex(brep):
    _unsupported("is_convex")


@plugin(category="brep-queries", requires=["Rhino"], priority=100)
def brep_is_manifold(brep):
    return brep.native_brep.IsManifold


@plugin(category="brep-queries", requires=["Rhino"], priority=100)
def brep_is_surface(brep):
    return brep.native_brep.IsSurface


@plugin(category="brep-queries", requires=["Rhino"], priority=100)
def brep_is_compound(brep):
    return brep_type(brep) == 0


@plugin(category="brep-queries", requires=["Rhino"], priority=100)
def brep_is_compoundsolid(brep):
    _unsupported("is_compoundsolid")


@plugin(category="brep-queries", requires=["Rhino"], priority=100)
def brep_is_shell(brep):
    return brep_type(brep) == 3


@plugin(category="brep-queries", requires=["Rhino"], priority=100)
def brep_is_solid(brep):
    return brep.native_brep.IsSolid


@plugin(category="brep-queries", requires=["Rhino"], priority=100)
def brep_aabb(brep):
    from compas.geometry import Box
    from compas.geometry import bounding_box

    corners = brep.native_brep.GetBoundingBox(True).GetCorners()
    return Box.from_bounding_box(bounding_box([[point.X, point.Y, point.Z] for point in corners]))


@plugin(category="brep-queries", requires=["Rhino"], priority=100)
def brep_obb(brep):
    _unsupported("obb")


# ==============================================================================
# Topology
# ==============================================================================


def _topology(brep):
    """Build the topology once per native Brep, so that all queries share their components."""
    from compas_rhino.geometry.brep.edge import RhinoBrepEdge
    from compas_rhino.geometry.brep.face import RhinoBrepFace
    from compas_rhino.geometry.brep.loop import RhinoBrepLoop
    from compas_rhino.geometry.brep.trim import RhinoBrepTrim
    from compas_rhino.geometry.brep.vertex import RhinoBrepVertex

    cached = getattr(brep, "_compas_rhino_topology", None)
    if cached is not None and cached[0] is brep.native_brep:
        return cached[1]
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
    return topology


@plugin(category="brep-queries", requires=["Rhino"], priority=100)
def brep_vertices(brep):
    return list(_topology(brep)["vertices"])


@plugin(category="brep-queries", requires=["Rhino"], priority=100)
def brep_edges(brep):
    return list(_topology(brep)["edges"])


@plugin(category="brep-queries", requires=["Rhino"], priority=100)
def brep_trims(brep):
    return list(_topology(brep)["trims"])


@plugin(category="brep-queries", requires=["Rhino"], priority=100)
def brep_loops(brep):
    return list(_topology(brep)["loops"])


@plugin(category="brep-queries", requires=["Rhino"], priority=100)
def brep_faces(brep):
    return list(_topology(brep)["faces"])


@plugin(category="brep-queries", requires=["Rhino"], priority=100)
def brep_shells(brep):
    return list(_topology(brep)["shells"])


@plugin(category="brep-queries", requires=["Rhino"], priority=100)
def brep_solids(brep):
    return list(_topology(brep)["solids"])


# ==============================================================================
# Operations
# ==============================================================================


@plugin(category="brep-operations", requires=["Rhino"], priority=100)
def brep_copy(brep):
    return Brep(brep.native_brep.DuplicateBrep())


@plugin(category="brep-operations", requires=["Rhino"], priority=100)
def brep_to_tessellation(brep, *, linear_deflection, angular_deflection):
    from math import radians

    import Rhino
    from compas.geometry import Tessellation

    parameters = Rhino.Geometry.MeshingParameters.Default
    parameters.Tolerance = linear_deflection
    parameters.RefineAngle = radians(angular_deflection)
    vertices = []
    normals = []
    triangles = []
    for native in Rhino.Geometry.Mesh.CreateFromBrep(brep.native_brep, parameters) or []:
        native.Faces.ConvertQuadsToTriangles()
        native.Normals.ComputeNormals()
        offset = len(vertices)
        vertices += [[vertex.X, vertex.Y, vertex.Z] for vertex in native.Vertices]
        normals += [[normal.X, normal.Y, normal.Z] for normal in native.Normals]
        triangles += [[offset + face.A, offset + face.B, offset + face.C] for face in native.Faces]
    polylines = []
    for edge in brep.native_brep.Edges:
        points = [edge.PointAt(t) for t in edge.DivideByCount(32, True)]
        polylines.append([[point.X, point.Y, point.Z] for point in points])
    return Tessellation(vertices=vertices, triangles=triangles, vertex_normals=normals, polylines=polylines)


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
