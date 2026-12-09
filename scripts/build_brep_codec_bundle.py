"""Build the standalone Rhino 8 BRep interchange codec ZIP."""

import argparse
import json
from hashlib import sha256
from pathlib import Path
from stat import S_IFREG
from tempfile import TemporaryDirectory
from zipfile import ZipFile
from zipfile import ZipInfo

_ROOT = Path(__file__).resolve().parents[1]
_BUNDLE_VERSION = "1.2.0"
_BUNDLE_NAME = f"compas-rhino8-brep-codec-{_BUNDLE_VERSION}.zip"
_CODEC_FILES = ("__init__.py", "_analytic.py", "_codec.py", "_element_data.py", "_geometry.py", "_planar.py")
_ZIP_EPOCH = (1980, 1, 1, 0, 0, 0)


def build_bundle(output_dir: Path) -> Path:
    """Write a deterministic ZIP from the existing Rhino codec sources."""
    codec = _ROOT / "src" / "compas_rhino" / "brep_codec"
    files = {f"brep_codec/{name}": (codec / name).read_bytes() for name in _CODEC_FILES}
    files["LICENSE"] = (_ROOT / "LICENSE").read_bytes()
    files["README.md"] = (_ROOT / "scripts" / "brep_codec_bundle_readme.md").read_bytes()
    manifest = {
        "bundle_version": _BUNDLE_VERSION,
        "schema": "compas.brep.interchange",
        "schema_version": 1,
        "files": {name: sha256(contents).hexdigest() for name, contents in files.items()},
    }
    files["manifest.json"] = (json.dumps(manifest, indent=2, sort_keys=True) + "\n").encode("utf-8")

    output_dir.mkdir(parents=True, exist_ok=True)
    destination = output_dir / _BUNDLE_NAME
    with TemporaryDirectory(dir=output_dir) as directory:
        temporary_zip = Path(directory) / _BUNDLE_NAME
        with ZipFile(temporary_zip, "w") as bundle:
            for name, contents in sorted(files.items()):
                # Store bytes without a compressor so the archive has no zlib version dependency.
                entry = ZipInfo(name, date_time=_ZIP_EPOCH)
                entry.create_system = 3  # ZIP host code for Unix file modes.
                entry.external_attr = (S_IFREG | 0o644) << 16
                bundle.writestr(entry, contents)
        temporary_zip.replace(destination)
    return destination


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, default=_ROOT / "dist", help="Directory for the bundle (default: repository dist/)")
    args = parser.parse_args()
    print(build_bundle(args.output_dir))


if __name__ == "__main__":
    main()
