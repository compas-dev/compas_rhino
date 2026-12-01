"""Store interchange element data on individual Rhino BRep elements."""

import json
from sys import float_info
from uuid import UUID

_KINDS = ("vertices", "edges", "faces")
_USER_STRING = "compas.brep.interchange.v1.element-data"


def _require_attributes(text):
    if not isinstance(text, str):
        raise ValueError("Element attributes_json must be JSON object text.")
    try:
        attributes = json.loads(text)
    except (ValueError, RecursionError) as error:
        raise ValueError("Element attributes_json must be a JSON object.") from error
    if not isinstance(attributes, dict):
        raise ValueError("Element attributes_json must be a JSON object.")

    pending = list(attributes.values())
    while pending:
        value = pending.pop()
        if isinstance(value, dict):
            pending.extend(value.values())
        elif isinstance(value, list):
            pending.extend(value)
        elif type(value) in (int, float) and not -float_info.max <= value <= float_info.max:
            raise ValueError("Element attributes_json must contain finite numbers.")


def validate_element_data(components):
    """Check sparse metadata tables before entering RhinoCommon."""
    ids = set()
    for component in components:
        if "element_data" not in component:
            continue
        metadata = component["element_data"]
        if not isinstance(metadata, dict) or metadata.keys() - _KINDS:
            raise ValueError("Expected BRep vertex, edge, or face metadata tables.")
        for kind, records in metadata.items():
            if not isinstance(records, list) or not isinstance(component.get(kind), list):
                raise ValueError(f"Expected a BRep {kind} metadata table.")
            indices = set()
            for record in records:
                if not isinstance(record, dict) or record.keys() - {"index", "id", "attributes_json"}:
                    raise ValueError(f"Expected a BRep {kind} metadata record.")
                index = record.get("index")
                if type(index) is not int or not 0 <= index < len(component[kind]) or index in indices:
                    raise ValueError(f"Expected a unique BRep {kind} metadata index in range.")
                indices.add(index)
                identifier = record.get("id")
                try:
                    valid = isinstance(identifier, str) and str(UUID(identifier)) == identifier
                except ValueError:
                    valid = False
                if not valid or identifier in ids:
                    raise ValueError("Expected a unique canonical UUID for the BRep element.")
                ids.add(identifier)
                if "attributes_json" in record:
                    _require_attributes(record["attributes_json"])


def _tables(brep):
    return zip(_KINDS, (brep.Vertices, brep.Edges, brep.Faces))


def bind_element_data(brep, metadata):
    """Bind metadata once the validated native BRep has been built."""
    for kind, table in _tables(brep):
        for record in metadata.get(kind, ()):
            payload = {key: value for key, value in record.items() if key != "index"}
            text = json.dumps(payload)
            if not table[record["index"]].SetUserString(_USER_STRING, text):
                raise ValueError(f"Rhino rejected metadata for a BRep {kind} element.")


def extract_element_data(brep):
    """Read metadata by current native order after any supported reindexing."""
    metadata = {}
    for kind, table in _tables(brep):
        records = []
        for index, native in enumerate(table):
            text = native.GetUserString(_USER_STRING)
            if text is None:
                continue
            record = json.loads(text)
            if not isinstance(record, dict):
                raise ValueError(f"Invalid Rhino metadata on a BRep {kind} element.")
            records.append({**record, "index": index})
        if records:
            metadata[kind] = records
    return metadata
