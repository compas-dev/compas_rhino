import importlib
from pathlib import Path
from sys import float_info

import pytest


@pytest.fixture
def host_codec(monkeypatch):
    # Rhino 8 loads this subpackage independently of the recovered integration.
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1] / "src" / "compas_rhino"))
    return importlib.import_module("brep_codec")


def test_rejects_legacy_document_before_loading_rhino(host_codec):
    with pytest.raises(ValueError, match="interchange version 1"):
        host_codec.read_brep({"schema": "compas.brep", "version": 1})


def test_rejects_unsupported_units_before_loading_rhino(host_codec):
    with pytest.raises(NotImplementedError, match="millimetres"):
        host_codec.write_brep(object(), units="m")


def test_compound_requires_multiple_solids_before_loading_rhino(host_codec):
    data = {
        "schema": "compas.brep.interchange",
        "version": 1,
        "kind": "compound",
        "units": "mm",
        "tolerances": {"model": 1e-7, "uv": 1e-7},
        "components": [{"kind": "solid"}],
    }
    with pytest.raises(ValueError, match="at least two solid components"):
        host_codec.read_brep(data)


@pytest.mark.parametrize(
    "attributes",
    [
        "[]",
        "{",
        '{"bad": [NaN]}',
        '{"bad": 1e999}',
        '{"bad": ' + "9" * 400 + "}",
        f'{{"bad": {int(float_info.max) + 1}}}',
        f'{{"bad": {-int(float_info.max) - 1}}}',
    ],
)
def test_rejects_invalid_attributes_before_loading_rhino(host_codec, attributes):
    document = {
        "schema": "compas.brep.interchange",
        "version": 1,
        "kind": "face",
        "units": "mm",
        "tolerances": {"model": 1e-7, "uv": 1e-7},
        "components": [
            {
                "kind": "face",
                "vertices": [[0.0, 0.0, 0.0]],
                "element_data": {
                    "vertices": [{"index": 0, "id": "bf6a7101-f42d-4ad1-898f-024e8a972788", "attributes_json": attributes}],
                },
            },
        ],
    }
    with pytest.raises(ValueError, match="attributes_json"):
        host_codec.read_brep(document)


def test_rejects_duplicate_ids_in_separate_components(host_codec):
    component = {
        "kind": "solid",
        "vertices": [[0.0, 0.0, 0.0]],
        "element_data": {"vertices": [{"index": 0, "id": "bf6a7101-f42d-4ad1-898f-024e8a972788"}]},
    }
    document = {
        "schema": "compas.brep.interchange",
        "version": 1,
        "kind": "compound",
        "units": "mm",
        "tolerances": {"model": 1e-7, "uv": 1e-7},
        "components": [component, component],
    }
    with pytest.raises(ValueError, match="unique canonical UUID"):
        host_codec.read_brep(document)
