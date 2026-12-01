import ast
import json
import subprocess
import sys
from hashlib import sha256
from pathlib import Path
from textwrap import dedent
from zipfile import ZIP_STORED
from zipfile import ZipFile

_ROOT = Path(__file__).resolve().parents[1]
_CODEC_SOURCE = _ROOT / "src" / "compas_rhino" / "brep_codec"
_BUNDLE_NAME = "compas-rhino8-brep-codec-1.2.0.zip"
_CODEC_FILES = {f"brep_codec/{name}" for name in ("__init__.py", "_analytic.py", "_codec.py", "_element_data.py", "_geometry.py", "_planar.py")}


def _build(output_dir: Path) -> Path:
    command = [sys.executable, str(_ROOT / "scripts" / "build_brep_codec_bundle.py"), "--output-dir", str(output_dir)]
    result = subprocess.run(command, check=True, capture_output=True, text=True, cwd=output_dir.parent)
    assert Path(result.stdout.strip()) == output_dir / _BUNDLE_NAME
    return output_dir / _BUNDLE_NAME


def test_bundle_is_reproducible_and_contains_exact_codec_sources(tmp_path):
    first = _build(tmp_path / "first")
    second = _build(tmp_path / "second")
    assert first.read_bytes() == second.read_bytes()

    with ZipFile(first) as bundle:
        payload = _CODEC_FILES | {"README.md", "LICENSE"}
        assert bundle.namelist() == sorted(payload | {"manifest.json"})
        assert all(entry.date_time == (1980, 1, 1, 0, 0, 0) and entry.compress_type == ZIP_STORED for entry in bundle.infolist())
        assert json.loads(bundle.read("manifest.json")) == {
            "bundle_version": "1.2.0",
            "schema": "compas.brep.interchange",
            "schema_version": 1,
            "files": {name: sha256(bundle.read(name)).hexdigest() for name in payload},
        }
        assert bundle.read("LICENSE") == (_ROOT / "LICENSE").read_bytes()
        assert bundle.read("README.md") == (_ROOT / "scripts" / "brep_codec_bundle_readme.md").read_bytes()
        for name in _CODEC_FILES:
            source = bundle.read(name)
            assert source == (_CODEC_SOURCE / Path(name).name).read_bytes()
            ast.parse(source, filename=name, feature_version=(3, 9))


def test_extracted_codec_imports_without_compas_or_rhino(tmp_path):
    archive = _build(tmp_path / "dist")
    extracted = tmp_path / "extracted"
    with ZipFile(archive) as bundle:
        bundle.extractall(extracted)
    script = dedent("""
        import sys
        from pathlib import Path

        folder = Path(sys.argv[1])
        sys.path.insert(0, str(folder))
        import brep_codec

        assert Path(brep_codec.__file__).parent == folder / "brep_codec"
        assert callable(brep_codec.read_brep)
        assert callable(brep_codec.write_brep)
        assert "compas" not in sys.modules
        assert "Rhino" not in sys.modules
        """)
    subprocess.run([sys.executable, "-I", "-S", "-c", script, str(extracted)], check=True)
