import Rhino  # type: ignore
import scriptcontext as sc  # type: ignore
import System  # type: ignore

import compas_rhino.layers

from .helpers import ensure_layer


class RhinoSceneObject:
    """Transient helper drawing a stable scene object in the active Rhino document.

    Attribute reads that the helper does not define, such as `item`, `color`,
    or `worldtransformation`, resolve on the stable scene object.

    Parameters
    ----------
    sceneobject : :class:`compas.scene.SceneObject`
        The stable scene object to draw.

    Attributes
    ----------
    sceneobject : :class:`compas.scene.SceneObject`
        The stable scene object to draw.
    layer : str
        The name of the layer. Objects are drawn on the current layer when ``None``.
    group : str
        The name of the group.
    guids : list[System.Guid]
        The GUIDs of the Rhino objects created by the last draw.

    """

    layer = None
    group = None

    def __init__(self, sceneobject):
        self.sceneobject = sceneobject
        self._guids = []

    def __getattr__(self, name):
        if name == "sceneobject":
            raise AttributeError(name)
        return getattr(self.sceneobject, name)

    @property
    def guids(self):
        return self._guids

    def get_group(self, name):
        """Find the group with the given name, or create a new one.

        Parameters
        ----------
        name : str
            The name of the group.

        Returns
        -------
        :rhino:`Rhino.DocObjects.Group`

        """
        group = sc.doc.Groups.FindName(name)
        if not group:
            if sc.doc.Groups.Add(name) < 0:
                raise Exception("Failed to add group: {}".format(name))
            group = sc.doc.Groups.FindName(name)
        return group

    def add_to_group(self, name, guids):
        """Add the objects to the group.

        Parameters
        ----------
        name : str
            The name of the group.
        guids : list[System.Guid]
            A list of GUIDs.

        Returns
        -------
        None

        """
        group = self.get_group(name)
        if group:
            sc.doc.Groups.AddToGroup(group.Index, guids)

    def clear_layer(self):
        """Clear the layer of the scene object.

        Returns
        -------
        None

        """
        if self.layer:
            compas_rhino.layers.clear_layer(self.layer)

    def compile_attributes(self, name=None, color=None, arrow=None):
        """Compile Rhino DocObject Attributes.

        Parameters
        ----------
        name : str, optional
            The name of the object.
        color : :class:`compas.colors.Color`, optional
            The color of the object.
        arrow : {'end', 'start'}, optional
            Add an arrow at the start or end of the object.

        Returns
        -------
        :rhino:`Rhino.DocObjects.ObjectAttributes`

        """
        name = name or self.item.name
        color = color or self.color

        attributes = Rhino.DocObjects.ObjectAttributes()

        if name:
            attributes.Name = name

        if color:
            attributes.ObjectColor = System.Drawing.Color.FromArgb(*color.rgb255)
            attributes.ColorSource = Rhino.DocObjects.ObjectColorSource.ColorFromObject

        if self.layer:
            attributes.LayerIndex = ensure_layer(self.layer)

        if arrow:
            if arrow == "end":
                attributes.ObjectDecoration = Rhino.DocObjects.ObjectDecoration.EndArrowhead
            elif arrow == "start":
                attributes.ObjectDecoration = Rhino.DocObjects.ObjectDecoration.StartArrowhead

        return attributes
