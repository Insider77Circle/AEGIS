#!/usr/bin/env python3
"""Validate Arena scenario examples against scenario.schema.json.

Stdlib only. Implements the subset of JSON Schema (draft 2020-12)
that scenario.schema.json actually uses: type, const, enum, required,
properties, additionalProperties:false, items, minItems, uniqueItems,
pattern, minLength, minimum, and local $ref into $defs.
Usage: python3 validate_scenarios.py [scenario.json ...]
Defaults to scenarios/*.json beside this script.
"""
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SCHEMA = json.loads((HERE / "scenario.schema.json").read_text())

TYPE_CHECKS = {
    "object": lambda v: isinstance(v, dict),
    "array": lambda v: isinstance(v, list),
    "string": lambda v: isinstance(v, str),
    "integer": lambda v: isinstance(v, int) and not isinstance(v, bool),
    "boolean": lambda v: isinstance(v, bool),
}


def resolve(ref):
    assert ref.startswith("#/$defs/"), f"unsupported $ref: {ref}"
    return SCHEMA["$defs"][ref.split("/")[-1]]


def validate(value, schema, path="$"):
    errors = []
    if "$ref" in schema:
        return validate(value, resolve(schema["$ref"]), path)
    t = schema.get("type")
    if t and not TYPE_CHECKS[t](value):
        return [f"{path}: expected type {t}, got {type(value).__name__}"]
    if "const" in schema and value != schema["const"]:
        errors.append(f"{path}: expected const {schema['const']!r}, got {value!r}")
    if "enum" in schema and value not in schema["enum"]:
        errors.append(f"{path}: {value!r} not in enum {schema['enum']}")
    if isinstance(value, str):
        if "minLength" in schema and len(value) < schema["minLength"]:
            errors.append(f"{path}: shorter than minLength {schema['minLength']}")
        if "pattern" in schema and not re.search(schema["pattern"], value):
            errors.append(f"{path}: {value!r} does not match {schema['pattern']}")
    if isinstance(value, (int, float)) and not isinstance(value, bool):
        if "minimum" in schema and value < schema["minimum"]:
            errors.append(f"{path}: {value} below minimum {schema['minimum']}")
    if isinstance(value, list):
        if "minItems" in schema and len(value) < schema["minItems"]:
            errors.append(f"{path}: fewer than minItems {schema['minItems']}")
        if schema.get("uniqueItems"):
            seen = [json.dumps(i, sort_keys=True) for i in value]
            if len(seen) != len(set(seen)):
                errors.append(f"{path}: items are not unique")
        if "items" in schema:
            for i, item in enumerate(value):
                errors += validate(item, schema["items"], f"{path}[{i}]")
    if isinstance(value, dict):
        for key in schema.get("required", []):
            if key not in value:
                errors.append(f"{path}: missing required property {key!r}")
        props = schema.get("properties", {})
        for key, sub in props.items():
            if key in value:
                errors += validate(value[key], sub, f"{path}.{key}")
        if schema.get("additionalProperties") is False:
            for key in value:
                if key not in props:
                    errors.append(f"{path}: additional property {key!r} not allowed")
    return errors


def main():
    files = [Path(p) for p in sys.argv[1:]] or sorted((HERE / "scenarios").glob("*.json"))
    if not files:
        print("no scenario files found")
        return 1
    ok = True
    for f in files:
        try:
            doc = json.loads(f.read_text())
        except json.JSONDecodeError as e:
            print(f"FAIL {f.name}: JSON parse error: {e}")
            ok = False
            continue
        errs = validate(doc, SCHEMA)
        if errs:
            ok = False
            print(f"FAIL {f.name}:")
            for e in errs:
                print(f"  - {e}")
        else:
            print(f"PASS {f.name} (scenario_id={doc.get('scenario_id')}, class={doc.get('class')})")
    print(f"RESULT: {'ALL PASS' if ok else 'FAILURES PRESENT'} ({len(files)} files)")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
