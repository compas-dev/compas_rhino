"""
This package provides the ``"Rhino"`` scene context for visualising COMPAS objects in Rhino.
It registers ``draw`` and ``clear`` operations for the stable scene objects of
:mod:`compas.scene`. Drawing uses a transient Rhino helper for the type of the item
of each scene object.

"""
# ruff: noqa: F401

from compas.datastructures import Graph
from compas.datastructures import Mesh
from compas.datastructures import VolMesh
from compas.geometry import Box
from compas.geometry import Brep
from compas.geometry import Capsule
from compas.geometry import Circle
from compas.geometry import Cone
from compas.geometry import Curve
from compas.geometry import Cylinder
from compas.geometry import Ellipse
from compas.geometry import Frame
from compas.geometry import Line
from compas.geometry import PlanarRegion
from compas.geometry import Plane
from compas.geometry import Point
from compas.geometry import Pointcloud
from compas.geometry import Polygon
from compas.geometry import PolygonalSurface
from compas.geometry import Polyhedron
from compas.geometry import Polyline
from compas.geometry import Sphere
from compas.geometry import Surface
from compas.geometry import Torus
from compas.geometry import Vector
import inspect

from compas.scene import SceneObject
from compas.scene import register_scene_context_detector
from compas.scene import register_scene_operation

import compas_rhino
import compas_rhino.objects

from .boxobject import RhinoBoxObject
from .brepobject import RhinoBrepObject
from .capsuleobject import RhinoCapsuleObject
from .circleobject import RhinoCircleObject
from .coneobject import RhinoConeObject
from .curveobject import RhinoCurveObject
from .cylinderobject import RhinoCylinderObject
from .ellipseobject import RhinoEllipseObject
from .frameobject import RhinoFrameObject
from .graphobject import RhinoGraphObject
from .lineobject import RhinoLineObject
from .meshobject import RhinoMeshObject
from .planeobject import RhinoPlaneObject
from .pointcloudobject import RhinoPointcloudObject
from .pointobject import RhinoPointObject
from .polygonobject import RhinoPolygonObject
from .polyhedronobject import RhinoPolyhedronObject
from .polylineobject import RhinoPolylineObject
from .sceneobject import RhinoSceneObject
from .sphereobject import RhinoSphereObject
from .surfaceobject import RhinoSurfaceObject
from .torusobject import RhinoTorusObject
from .vectorobject import RhinoVectorObject
from .volmeshobject import RhinoVolMeshObject


HELPER_TYPES = {
    Circle: RhinoCircleObject,
    Ellipse: RhinoEllipseObject,
    Frame: RhinoFrameObject,
    Line: RhinoLineObject,
    Plane: RhinoPlaneObject,
    Pointcloud: RhinoPointcloudObject,
    Point: RhinoPointObject,
    Polygon: RhinoPolygonObject,
    Polyline: RhinoPolylineObject,
    Vector: RhinoVectorObject,
    Box: RhinoBoxObject,
    Capsule: RhinoCapsuleObject,
    Cone: RhinoConeObject,
    Cylinder: RhinoCylinderObject,
    PlanarRegion: RhinoPolyhedronObject,
    PolygonalSurface: RhinoPolyhedronObject,
    Polyhedron: RhinoPolyhedronObject,
    Sphere: RhinoSphereObject,
    Torus: RhinoTorusObject,
    Mesh: RhinoMeshObject,
    Graph: RhinoGraphObject,
    VolMesh: RhinoVolMeshObject,
    Curve: RhinoCurveObject,
    Surface: RhinoSurfaceObject,
    Brep: RhinoBrepObject,
}


def draw(scene, sceneobject, runtime):
    """Draw a scene object in the active Rhino document.

    Scene objects without an item, such as groups, draw nothing.

    Returns
    -------
    list[System.Guid]
        The GUIDs of the created Rhino objects.

    Raises
    ------
    TypeError
        If Rhino cannot draw the type of the item.

    """
    item = sceneobject.item
    if item is None:
        return []
    for item_type in inspect.getmro(type(item)):
        helper_type = HELPER_TYPES.get(item_type)
        if helper_type is not None:
            return helper_type(sceneobject).draw()
    raise TypeError("Rhino cannot draw items of type {}.".format(type(item).__name__))


def clear(scene, sceneobject, runtime, resources):
    """Delete the Rhino objects drawn for a scene object."""
    compas_rhino.objects.delete_objects(resources, purge=True)


def is_running():
    """Return whether code runs against the Rhino document, not in a Grasshopper component."""
    import Rhino
    import scriptcontext

    return isinstance(scriptcontext.doc, Rhino.RhinoDoc)


def register_scene_operations():
    """Register the draw and clear operations and the detector of the ``"Rhino"`` context."""
    register_scene_operation("Rhino", SceneObject, "draw", draw)
    register_scene_operation("Rhino", SceneObject, "clear", clear)
    register_scene_context_detector("Rhino", is_running)

__all__ = [
    "RhinoBoxObject",
    "RhinoBrepObject",
    "RhinoCapsuleObject",
    "RhinoCircleObject",
    "RhinoConeObject",
    "RhinoCurveObject",
    "RhinoCylinderObject",
    "RhinoEllipseObject",
    "RhinoFrameObject",
    "RhinoGraphObject",
    "RhinoLineObject",
    "RhinoMeshObject",
    "RhinoPlaneObject",
    "RhinoPointcloudObject",
    "RhinoPointObject",
    "RhinoPolygonObject",
    "RhinoPolyhedronObject",
    "RhinoPolylineObject",
    "RhinoSceneObject",
    "RhinoSphereObject",
    "RhinoSurfaceObject",
    "RhinoTorusObject",
    "RhinoVectorObject",
    "RhinoVolMeshObject",
]
