"""Host-independent entry point for COMPAS plugin discovery."""

from compas.plugins import plugin


@plugin(category="factories", requires=["Rhino"])
def register_scene_objects():
    """Register scene objects only when their host is available."""
    from compas_rhino.scene import register_scene_objects as register_host

    register_host()


@plugin(category="drawing-utils", requires=["Rhino"])
def clear(guids=None):
    """Run the host drawing hook."""
    import compas_rhino

    compas_rhino.clear(guids=guids)


@plugin(category="drawing-utils", requires=["Rhino"])
def after_draw(drawn_objects):
    """Run the host drawing hook."""
    import compas_rhino

    compas_rhino.redraw()


@plugin(category="booleans", pluggable_name="_boolean_union_mesh_mesh", requires=["Rhino"])
def boolean_union_mesh_mesh(A, B):
    """Compute a triangle-mesh boolean using the host kernel."""
    from compas_rhino.geometry.booleans import boolean_union_mesh_mesh as operation

    return operation(A, B)


@plugin(category="booleans", pluggable_name="_boolean_difference_mesh_mesh", requires=["Rhino"])
def boolean_difference_mesh_mesh(A, B):
    """Compute a triangle-mesh boolean using the host kernel."""
    from compas_rhino.geometry.booleans import boolean_difference_mesh_mesh as operation

    return operation(A, B)


@plugin(category="booleans", pluggable_name="_boolean_intersection_mesh_mesh", requires=["Rhino"])
def boolean_intersection_mesh_mesh(A, B):
    """Compute a triangle-mesh boolean using the host kernel."""
    from compas_rhino.geometry.booleans import boolean_intersection_mesh_mesh as operation

    return operation(A, B)


@plugin(category="trimesh", pluggable_name="_trimesh_slice", requires=["Rhino"])
def trimesh_slice(mesh, planes):
    """Slice a triangle mesh using Rhino."""
    from compas_rhino.geometry.trimesh_slicing import trimesh_slice as operation

    return operation(mesh, planes)
