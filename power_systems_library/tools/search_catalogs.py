#!/usr/bin/env python3
"""Search JSON catalogs from the power_systems_library manifest."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

PACKAGE_ROOT = Path(__file__).resolve().parents[1]


def load_json(path: Path) -> Any:
    with path.open(encoding="utf-8-sig") as stream:
        return json.load(stream)


def records_from(data: Any) -> list[dict[str, Any]]:
    if isinstance(data, list):
        return [row for row in data if isinstance(row, dict)]
    if isinstance(data, dict) and isinstance(data.get("records"), list):
        return [row for row in data["records"] if isinstance(row, dict)]
    return []


def source_index() -> dict[str, dict[str, Any]]:
    data = load_json(PACKAGE_ROOT / "references" / "sources.json")
    return {row["id"]: row for row in records_from(data) if isinstance(row.get("id"), str)}


def matches(record: dict[str, Any], query: str, exact: bool, kind: str | None) -> bool:
    if kind and record.get("kind") != kind:
        return False
    needle = query.casefold()
    if exact:
        fields = ("id", "name", "symbol", "title", "canonical_name")
        return any(isinstance(record.get(key), str) and record[key].casefold() == needle for key in fields)
    return needle in json.dumps(record, ensure_ascii=False, sort_keys=True).casefold()


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("query", help="symbol, platform, or concept to find")
    parser.add_argument("--kind", help="restrict to a record kind")
    parser.add_argument("--exact", action="store_true", help="match canonical identifiers or titles")
    parser.add_argument("--detail", action="store_true", help="show complete matching records")
    parser.add_argument("--json", action="store_true", help="emit structured JSON")
    parser.add_argument("--limit", type=int, default=10)
    args = parser.parse_args()
    if args.limit < 1:
        parser.error("--limit must be positive")

    try:
        manifest = load_json(PACKAGE_ROOT / "manifest.json")
        sources = source_index()
        results: list[dict[str, Any]] = []
        for _, relative_path in manifest.get("catalogs", {}).items():
            for record in records_from(load_json(PACKAGE_ROOT / relative_path)):
                if not matches(record, args.query, args.exact, args.kind):
                    continue
                result = dict(record) if args.detail else {
                    key: record[key]
                    for key in ("id", "kind", "name", "symbol", "title", "summary", "status", "evidence_level", "source_ids")
                    if key in record
                }
                result["catalog"] = relative_path
                result["sources"] = [
                    {key: sources[source_id].get(key) for key in ("id", "title", "url", "version_scope", "accessed", "evidence_level")}
                    for source_id in record.get("source_ids", [])
                    if source_id in sources
                ]
                results.append(result)
        results = results[: args.limit]
    except (OSError, json.JSONDecodeError, KeyError, TypeError) as exc:
        print(f"library read error: {exc}", file=sys.stderr)
        return 2

    if args.json:
        print(json.dumps(results, indent=2, ensure_ascii=False))
    elif not results:
        print("No matching records.")
    else:
        for row in results:
            label = row.get("name") or row.get("symbol") or row.get("title") or row.get("id", "record")
            print(f"[{row.get('kind', 'record')}] {label}")
            print(f"  Catalog: {row['catalog']}")
            if row.get("summary"):
                print(f"  {row['summary']}")
            for source in row["sources"]:
                print(f"  Source: {source.get('title')} — {source.get('url')}")
                print(f"    Scope: {source.get('version_scope')}; accessed {source.get('accessed')}")
            if args.detail:
                print(json.dumps(row, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
