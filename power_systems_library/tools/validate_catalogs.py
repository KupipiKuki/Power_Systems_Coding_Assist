#!/usr/bin/env python3
"""Check catalog paths, unique record IDs, and source references."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

PACKAGE_ROOT = Path(__file__).resolve().parents[1]


def read_json(path: Path) -> Any:
    with path.open(encoding="utf-8-sig") as stream:
        return json.load(stream)


def records(data: Any) -> list[dict[str, Any]]:
    if isinstance(data, list):
        return [item for item in data if isinstance(item, dict)]
    if isinstance(data, dict) and isinstance(data.get("records"), list):
        return [item for item in data["records"] if isinstance(item, dict)]
    return []


def main() -> int:
    problems: list[str] = []
    try:
        manifest = read_json(PACKAGE_ROOT / "manifest.json")
        source_rows = records(read_json(PACKAGE_ROOT / "references" / "sources.json"))
    except (OSError, json.JSONDecodeError) as exc:
        print(f"FAIL: cannot load package metadata: {exc}")
        return 1

    source_ids = [row.get("id") for row in source_rows]
    if len(source_ids) != len(set(source_ids)):
        problems.append("duplicate source IDs")
    known_sources = set(source_ids)

    for catalog_name, relative_path in manifest.get("catalogs", {}).items():
        try:
            catalog_rows = records(read_json(PACKAGE_ROOT / relative_path))
        except (OSError, json.JSONDecodeError) as exc:
            problems.append(f"{catalog_name}: cannot read {relative_path}: {exc}")
            continue
        ids = [row.get("id") for row in catalog_rows]
        if not catalog_rows:
            problems.append(f"{catalog_name}: catalog has no records")
        if len(ids) != len(set(ids)):
            problems.append(f"{catalog_name}: duplicate record IDs")
        for row in catalog_rows:
            for source_id in row.get("source_ids", []):
                if source_id not in known_sources:
                    problems.append(f"{catalog_name}/{row.get('id')}: unknown source_id {source_id}")

    if problems:
        print("FAIL")
        for problem in problems:
            print(f"- {problem}")
        return 1
    print("PASS: catalog paths resolve, record IDs are unique, and source IDs resolve.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
