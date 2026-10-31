"""Point-cloud drawing in compas_rhino."""

import Rhino
import scriptcontext as sc
from compas.scene import GeometryObject

from compas_rhino.conversions import point_to_rhino
from compas_rhino.conversions import transformation_to_rhino

from .sceneobject import RhinoSceneObject


class RhinoPointcloudObject(RhinoSceneObject, GeometryObject):
    """Draw a COMPAS point cloud as a native Rhino point cloud."""

    def draw(self):
        """Draw the points and return the created host objects."""
        cloud = Rhino.Geometry.PointCloud([point_to_rhino(p) for p in self.geometry.points])
        cloud.Transform(transformation_to_rhino(self.worldtransformation))
        self._guids = [sc.doc.Objects.AddPointCloud(cloud, self.compile_attributes())]
        return self.guids
