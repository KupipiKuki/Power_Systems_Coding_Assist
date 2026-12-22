#!/usr/bin/env python3
"""Search JSON catalogs from the power_systems_library manifest.

With ``--check``, run the catalog integrity checks instead of searching. The
checks are delegated to ``validate_catalogs.py`` so there is a single source of
truth for integrity; this tool exits non-zero when drift is detected.
"""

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


def matches(record: dict[str, Any], args: argparse.Namespace) -> bool:
    platform = record.get("platform")
    if record.get("kind") == "platform":
        platform = record.get("name")
    filters = (
        (args.kind, record.get("kind")),
        (args.platform, platform),
        (args.version, record.get("version_scope")),
        (args.evidence, record.get("evidence_level")),
    )
    for requested, actual in filters:
        if requested and (not isinstance(actual, str) or requested.casefold() != actual.casefold()):
            return False
    needle = args.query.casefold()
    if args.exact:
        fields = ("id", "name", "symbol", "title", "canonical_name")
        return any(isinstance(record.get(key), str) and record[key].casefold() == needle for key in fields)
    return needle in json.dumps(record, ensure_ascii=False, sort_keys=True).casefold()


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("query", nargs="?", default="", help="symbol, platform, or concept to find")
    parser.add_argument("--kind", help="restrict to a record kind")
    parser.add_argument("--platform", help="filter by platform name")
    parser.add_argument("--version", help="filter by exact catalog version scope")
    parser.add_argument("--evidence", help="filter by evidence label")
    parser.add_argument("--exact", action="store_true", help="match canonical identifiers or titles")
    parser.add_argument("--detail", action="store_true", help="show complete matching records")
    parser.add_argument("--json", action="store_true", help="emit structured JSON")
    parser.add_argument("--limit", type=int, default=None,
                        help="cap the number of results (default 10); not allowed with --check")
    parser.add_argument("--check", action="store_true",
                        help="run catalog integrity checks (delegates to validate_catalogs.py) and exit")
    args = parser.parse_args()
    if args.limit is not None and args.limit < 1:
        parser.error("--limit must be positive")
    if args.check:
        # Integrity mode is pure: it takes no query filters, mirroring the
        # reference tool's "--check does not accept query filters" rule.
        rejected = []
        if args.query:
            rejected.append("QUERY")
        for flag, value in (("--kind", args.kind), ("--platform", args.platform),
                            ("--version", args.version), ("--evidence", args.evidence)):
            if value is not None:
                rejected.append(flag)
        for flag, value in (("--exact", args.exact), ("--detail", args.detail), ("--json", args.json)):
            if value:
                rejected.append(flag)
        if args.limit is not None:
            rejected.append("--limit")
        if rejected:
            parser.error("--check does not accept query filters: " + ", ".join(rejected))
        tools_dir = str(Path(__file__).resolve().parent)
        if tools_dir not in sys.path:
            sys.path.insert(0, tools_dir)
        try:
            import validate_catalogs
        except ImportError as exc:
            print(f"--check unavailable: cannot import validate_catalogs: {exc}", file=sys.stderr)
            return 2
        return validate_catalogs.main()
    if args.exact and not args.query:
        parser.error("--exact requires a query")

    limit = args.limit if args.limit is not None else 10

    try:
        manifest = load_json(PACKAGE_ROOT / "manifest.json")
        sources = source_index()
        catalogs = {
            relative_path: records_from(load_json(PACKAGE_ROOT / relative_path))
            for relative_path in manifest.get("catalogs", {}).values()
        }
        examples = {
            row["id"]: row
            for rows in catalogs.values()
            for row in rows
            if row.get("kind") == "example"
        }
        results: list[dict[str, Any]] = []
        for relative_path, rows in catalogs.items():
            for record in rows:
                if not matches(record, args):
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
                result["example_records"] = [
                    examples[example_id]
                    for example_id in record.get("example_ids", [])
                    if example_id in examples
                ]
                results.append(result)
        results = results[: limit]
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
