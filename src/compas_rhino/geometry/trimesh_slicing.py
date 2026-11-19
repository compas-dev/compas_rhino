import Rhino  # type: ignore



def trimesh_slice(mesh, planes):
    """Slice a mesh by a list of planes.

    Parameters
    ----------
    mesh : tuple[sequence[[float, float, float] | :class:`compas.geometry.Point`], sequence[[int, int, int]]]
        The mesh to slice.
    planes : sequence[[point, vector] | :class:`compas.geometry.Plane`]
        The slicing planes.

    Returns
    -------
    list[list[[float, float, float]]]
        The points defining the slice polylines.

    Examples
    --------
    >>> from compas.geometry import Sphere, Plane, Point, Vector
    >>> sphere = Sphere.from_point_and_radius([1, 1, 1], 1)
    >>> sphere = sphere.to_tessellation(nu=30, nv=30).to_vertices_and_triangles()
    >>> P1 = Plane(Point(0, 0, 0), Vector(0, -1, 0))
    >>> P2 = Plane(Point(0, 0, 0), Vector(0.87, -0.5, 0))
    >>> planes = [P1, P2]
    >>> points = trimesh_slice(sphere, planes)

    """
    # (0) see if input is already Rhino.Geometry.Mesh
    M = Rhino.Geometry.Mesh()
    if not isinstance(mesh, Rhino.Geometry.Mesh):
        for x, y, z in mesh[0]:
            M.Vertices.Add(float(x), float(y), float(z))
        for face in mesh[1]:
            M.Faces.AddFace(*(int(index) for index in face))
    else:
        M = mesh
    # (1) parse to Rhino.Geometry.Plane
    P = []
    for plane in planes:
        (px, py, pz), (nx, ny, nz) = plane
        point = Rhino.Geometry.Point3d(float(px), float(py), float(pz))
        normal = Rhino.Geometry.Vector3d(float(nx), float(ny), float(nz))
        P.append(Rhino.Geometry.Plane(point, normal))
    # (2) Slice
    polylines = Rhino.Geometry.Intersect.Intersection.MeshPlane(M, P)
    # (3) Return points in a list of arrays
    polyline_pts = []
    for polyline in polylines:
        pts = []
        for i in range(polyline.Count):
            pts.append([polyline.X[i], polyline.Y[i], polyline.Z[i]])
        polyline_pts.append(pts)

    return polyline_pts

