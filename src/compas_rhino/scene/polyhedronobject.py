import scriptcontext as sc  # type: ignore
from compas.scene import GeometryObject

from compas_rhino.conversions import transformation_to_rhino
from compas_rhino.conversions import vertices_and_faces_to_rhino

from .sceneobject import RhinoSceneObject


class RhinoPolyhedronObject(RhinoSceneObject, GeometryObject):
    """Scene object for drawing polyhedron shapes."""

    def draw(self):
        """Draw the polyhedron associated with the scene object.

        Returns
        -------
        list[System.Guid]
            The GUIDs of the objects created in Rhino.

        """
        attr = self.compile_attributes()
        # Polyhedra and polygonal surfaces convert directly; planar regions through their polygonal surface.
        polygonal = self.geometry if hasattr(self.geometry, "to_vertices_and_faces") else self.geometry.to_polygonal_surface()
        vertices, faces = polygonal.to_vertices_and_faces()
        geometry = vertices_and_faces_to_rhino(vertices, faces)
        geometry.Transform(transformation_to_rhino(self.worldtransformation))

        self._guids = [sc.doc.Objects.AddMesh(geometry, attr)]
        return self.guids
