#!/usr/bin/env python3
"""Check catalog paths, unique record IDs, and source references."""

from __future__ import annotations

import json
import math
import re
from pathlib import Path
from typing import Any

PACKAGE_ROOT = Path(__file__).resolve().parents[1]


def read_json(path: Path) -> Any:
    with path.open(encoding="utf-8-sig") as stream:
        return json.load(stream)


def records(data: Any) -> list[dict[str, Any]]:
    rows = data.get("records") if isinstance(data, dict) else data
    if not isinstance(rows, list) or any(not isinstance(item, dict) for item in rows):
        raise ValueError("expected an array of record objects")
    return rows


def validate_record(row: dict[str, Any], schema: dict[str, Any], label: str, problems: list[str]) -> None:
    required = schema.get("required", [])
    missing = [field for field in required if field not in row]
    if missing:
        problems.append(f"{label}: missing required fields {', '.join(missing)}")
    if schema.get("additionalProperties") is False:
        for field in row.keys() - schema.get("properties", {}).keys():
            problems.append(f"{label}: unexpected field {field}")
    for rule in schema.get("allOf", []):
        condition = rule["if"]["properties"]["kind"]["const"]
        if row.get("kind") == condition:
            validate_record(row, rule["then"], label, problems)
    for field, definition in schema.get("properties", {}).items():
        if field not in row:
            continue
        value = row[field]
        if definition.get("const") is not None and value != definition["const"]:
            problems.append(f"{label}: {field} must equal {definition['const']}")
        if "enum" in definition and value not in definition["enum"]:
            problems.append(f"{label}: invalid {field} {value!r}")
        if definition.get("type") == "string" and not isinstance(value, str):
            problems.append(f"{label}: {field} must be a string")
        if isinstance(value, str):
            if len(value) < definition.get("minLength", 0):
                problems.append(f"{label}: {field} is too short")
            if "pattern" in definition and not re.search(definition["pattern"], value):
                problems.append(f"{label}: {field} does not match its pattern")
        if definition.get("type") == "array" and not isinstance(value, list):
            problems.append(f"{label}: {field} must be an array")
        if definition.get("type") == "array" and isinstance(value, list) and definition.get("minItems", 0) > len(value):
            problems.append(f"{label}: {field} must contain at least {definition['minItems']} item(s)")
        if isinstance(value, list) and definition.get("items", {}).get("type") == "string":
            if any(not isinstance(item, str) for item in value):
                problems.append(f"{label}: {field} must contain only strings")


def string_ids(row: dict[str, Any], field: str) -> list[str]:
    values = row.get(field)
    return [value for value in values if isinstance(value, str)] if isinstance(values, list) else []


def validate_fixture_measurements(fixture: dict[str, Any]) -> None:
    patterns = fixture["patterns"]
    expected = fixture["expected"]
    if not isinstance(patterns, list) or not patterns or not isinstance(expected, dict) or not expected:
        raise ValueError("expected non-empty patterns and measurements")
    captured = set()
    for pattern in patterns:
        if not isinstance(pattern, str):
            raise ValueError("measurement patterns must be strings")
        compiled = re.compile(pattern)
        names = set(compiled.groupindex)
        if not names or len(names) != compiled.groups or captured & names:
            raise ValueError("patterns must use unique named capture groups")
        captured.update(names)
    if captured != set(expected):
        raise ValueError("named captures must match the expected measurements")
    for key, measurement in expected.items():
        if not isinstance(measurement, dict):
            raise ValueError(f"{key}: expected a measurement object")
        value, tolerance = measurement["value"], measurement["abs_tol"]
        if (type(value) not in (int, float) or type(tolerance) not in (int, float)
                or not math.isfinite(value) or not math.isfinite(tolerance) or tolerance < 0):
            raise ValueError(f"{key}: expected a finite value and nonnegative finite tolerance")


def main() -> int:
    problems: list[str] = []
    try:
        manifest = read_json(PACKAGE_ROOT / "manifest.json")
        manifest_schema = read_json(PACKAGE_ROOT / "schemas" / "catalogs" / "manifest.schema.json")
        sources_path = manifest.get("sources", "references/sources.json")
        source_rows = records(read_json(PACKAGE_ROOT / sources_path))
    except (OSError, ValueError) as exc:
        print(f"FAIL: cannot load package metadata: {exc}")
        return 1

    # Enforce the manifest's own schema (core constraints via the shared validator).
    validate_record(manifest, manifest_schema, "manifest", problems)

    # Validate each source record against its declared schema.
    sources_record_schema = None
    sources_schema_path = manifest.get("sources_schema")
    if sources_schema_path:
        try:
            sources_schema = read_json(PACKAGE_ROOT / sources_schema_path)
            records_prop = sources_schema.get("properties", {}).get("records")
            sources_record_schema = records_prop["items"] if records_prop else sources_schema
        except (OSError, json.JSONDecodeError) as exc:
            problems.append(f"sources: cannot read schema {sources_schema_path}: {exc}")

    source_ids = []
    for row in source_rows:
        fields = ("id", "title", "publisher", "url", "version_scope", "accessed", "evidence_level")
        if any(not isinstance(row.get(field), str) or not row[field].strip() for field in fields):
            problems.append(f"invalid source record: {row.get('id')}")
        else:
            source_ids.append(row["id"])
        if sources_record_schema is not None:
            validate_record(row, sources_record_schema, f"sources/{row.get('id')}", problems)
    if len(source_ids) != len(set(source_ids)):
        problems.append("duplicate source IDs")
    known_sources = set(source_ids)

    examples: dict[str, dict[str, Any]] = {}
    seen_ids: set[str] = set()
    catalog_rows_by_name: dict[str, list[dict[str, Any]]] = {}
    schemas = manifest.get("schemas", {})
    schema_cache: dict[str, dict[str, Any]] = {}
    record_schemas = manifest.get("record_schemas", {})
    record_schema_cache: dict[str, dict[str, Any]] = {}
    for kind, rs_path in record_schemas.items():
        try:
            record_schema_cache[kind] = read_json(PACKAGE_ROOT / rs_path)
        except (OSError, json.JSONDecodeError) as exc:
            problems.append(f"record schema {kind}: cannot read {rs_path}: {exc}")
    for catalog_name, relative_path in manifest.get("catalogs", {}).items():
        try:
            catalog_rows = records(read_json(PACKAGE_ROOT / relative_path))
        except (OSError, ValueError) as exc:
            problems.append(f"{catalog_name}: cannot read {relative_path}: {exc}")
            continue
        schema_path = schemas.get(catalog_name)
        if schema_path:
            try:
                schema_cache[catalog_name] = read_json(PACKAGE_ROOT / schema_path)
            except (OSError, json.JSONDecodeError) as exc:
                problems.append(f"{catalog_name}: cannot read schema {schema_path}: {exc}")
        ids = [row.get("id") for row in catalog_rows if isinstance(row.get("id"), str)]
        catalog_rows_by_name[catalog_name] = catalog_rows
        if not catalog_rows:
            problems.append(f"{catalog_name}: catalog has no records")
        if len(ids) != len(set(ids)):
            problems.append(f"{catalog_name}: duplicate record IDs")
        for repeated_id in sorted(seen_ids.intersection(ids)):
            problems.append(f"{catalog_name}: duplicate record ID across catalogs: {repeated_id}")
        seen_ids.update(ids)
        for row in catalog_rows:
            label = f"{catalog_name}/{row.get('id')}"
            schema = schema_cache.get(catalog_name)
            items_schema = None
            if schema:
                records_schema = schema.get("properties", {}).get("records")
                items_schema = records_schema["items"] if records_schema else schema
                validate_record(row, items_schema, label, problems)
            else:
                problems.append(f"{catalog_name}: no declared record schema")
            kind = row.get("kind")
            # R5-1: only string kinds can match a record schema; hash-guard the lookup so an
            # unhashable kind (list/dict) reports a problem instead of crashing with TypeError.
            kind_schema = record_schema_cache.get(kind) if isinstance(kind, str) else None
            if kind_schema is not None:
                validate_record(row, kind_schema, label, problems)
            # R4-2/R5-1: a missing/misspelled/mistyped kind must never silently bypass
            # validation. Report when no kind layer was dispatched AND the catalog base does
            # not itself constrain kind, so such a gap is loud instead of silent.
            if items_schema is not None:
                cat_kind = (items_schema.get("properties", {}) or {}).get("kind") or {}
                catalog_constrains_kind = ("const" in cat_kind) or ("enum" in cat_kind)
                catalog_requires_kind = "kind" in (items_schema.get("required") or [])
                if kind is None:
                    if not catalog_requires_kind:
                        problems.append(f"{label}: kind is missing and not required by the catalog schema")
                elif kind_schema is None and not catalog_constrains_kind:
                    problems.append(f"{label}: kind {kind!r} has no record schema and is not constrained by the catalog schema")
            if row.get("kind") == "example":
                if isinstance(row.get("id"), str):
                    examples[row["id"]] = row
            for source_id in string_ids(row, "source_ids"):
                if source_id not in known_sources:
                    problems.append(f"{catalog_name}/{row.get('id')}: unknown source_id {source_id}")
            if row.get("kind") == "example" and isinstance(row.get("file"), str):
                example_file = (PACKAGE_ROOT / row["file"]).resolve()
                if not example_file.is_relative_to(PACKAGE_ROOT) or not example_file.is_file():
                    problems.append(f"{label}: example file not found: {row['file']}")

    for catalog_name, catalog_rows in catalog_rows_by_name.items():
        for row in catalog_rows:
            for example_id in string_ids(row, "example_ids"):
                if example_id not in examples:
                    problems.append(f"{catalog_name}/{row.get('id')}: unknown example_id {example_id}")

    if "fixtures" in manifest:
        try:
            fixtures_doc = read_json(PACKAGE_ROOT / manifest["fixtures"])
            fixtures = records(fixtures_doc["fixtures"])
            # Validate the fixtures file against its declared schema.
            fixtures_schema_path = manifest.get("fixtures_schema")
            if fixtures_schema_path:
                try:
                    fixtures_schema = read_json(PACKAGE_ROOT / fixtures_schema_path)
                    validate_record(fixtures_doc, fixtures_schema, "fixtures", problems)
                    fx_items = fixtures_schema.get("properties", {}).get("fixtures", {}).get("items")
                    if fx_items:
                        for fx in fixtures:
                            validate_record(fx, fx_items, f"fixtures/{fx.get('id')}", problems)
                except (OSError, json.JSONDecodeError) as exc:
                    problems.append(f"fixtures: cannot read schema {fixtures_schema_path}: {exc}")
            fixture_ids: set[str] = set()
            fixture_examples: set[str] = set()
            for fixture in fixtures:
                fixture_id = fixture["id"]
                if fixture_id in fixture_ids:
                    problems.append(f"duplicate fixture ID: {fixture_id}")
                fixture_ids.add(fixture_id)
                example_id = fixture["example_id"]
                if example_id in fixture_examples:
                    problems.append(f"{fixture_id}: duplicate baseline for example {example_id}")
                fixture_examples.add(example_id)
                try:
                    validate_fixture_measurements(fixture)
                except (KeyError, TypeError, ValueError, re.error) as exc:
                    problems.append(f"{fixture_id}: invalid baseline measurements: {exc}")
                example = examples.get(example_id)
                if (not example or fixture["file"] != example.get("file")
                        or fixture["version"] != example.get("version_scope")
                        or fixture["platform"] != example.get("platform", "").casefold()):
                    problems.append(f"{fixture_id}: fixture does not match its catalog example")
        except (OSError, ValueError, KeyError, TypeError) as exc:
            problems.append(f"cannot validate fixture index: {exc}")

    if problems:
        print("FAIL")
        for problem in problems:
            print(f"- {problem}")
        return 1
    print("PASS: catalog paths resolve, record IDs are unique, and source IDs resolve.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
