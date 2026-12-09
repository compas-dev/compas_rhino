import rhinoscriptsyntax as rs  # type: ignore
import scriptcontext as sc  # type: ignore

from compas_rhino.layers import create_layers_from_path


def ensure_layer(layerpath):
    if not rs.IsLayer(layerpath):
        create_layers_from_path(layerpath)
    return sc.doc.Layers.FindByFullPath(layerpath, True)


def ngon(v):
    if v < 3:
        return
    if v == 3:
        return [0, 1, 2]
    if v == 4:
        return [0, 1, 2, 3]
    return list(range(v))
