from compas_rhino.devtools import DevTools

__version__ = "2.15.0"


PURGE_ON_DELETE = True

unload_modules = DevTools.unload_modules


# =============================================================================
# =============================================================================
# =============================================================================
# General helpers
# =============================================================================
# =============================================================================
# =============================================================================


def clear(guids=None):
    import compas_rhino.objects

    if guids is None:
        guids = compas_rhino.objects.get_objects()
    compas_rhino.objects.delete_objects(guids, purge=True)


def redraw():
    import rhinoscriptsyntax as rs  # type: ignore

    rs.EnableRedraw(True)
    rs.Redraw()
