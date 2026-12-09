"""Filesystem operations used by legacy host installers.

Use pip for Python-package installation. These helpers remain for host plugin
and Grasshopper user-object assets; they do not elevate process privileges.
"""

from pathlib import Path


def create_symlinks(symlinks, raise_on_error=False):
    """Create links and return one success flag per source/destination pair."""
    results = []
    for source, destination in symlinks:
        try:
            Path(destination).symlink_to(source, target_is_directory=Path(source).is_dir())
        except OSError:
            if raise_on_error:
                raise
            results.append(False)
        else:
            results.append(True)
    return results


def remove_symlink(path):
    """Remove a link, file, or empty legacy installation directory."""
    path = Path(path)
    if not path.is_symlink() and path.is_dir():
        path.rmdir()
    else:
        path.unlink(missing_ok=True)


def remove_symlinks(paths, raise_on_error=False):
    """Remove links and return one success flag per path."""
    results = []
    for path in paths:
        try:
            remove_symlink(path)
        except OSError:
            if raise_on_error:
                raise
            results.append(False)
        else:
            results.append(True)
    return results
