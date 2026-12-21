#!/usr/bin/env python3
"""Build package API catalogs from release docs and tagged Python source.

The source traversal follows the AltDSS builder's AST approach. Use a
separate installed environment for each pinned release to resolve aliases
and compare the actual callable signatures against tagged definitions.
"""
from __future__ import annotations

import argparse
import ast
from collections import Counter
from functools import lru_cache
import hashlib
import importlib
from importlib.metadata import version
import inspect
import json
from pathlib import Path
from urllib.parse import urljoin
from zipfile import ZipFile
import zlib


PINS = {
    "pandapower": ("3.5.6", "e2nIEE/pandapower", "fe517927858f8ffb8ef28db5a15f1a175f57dbbd",
                   "https://pandapower.readthedocs.io/en/v3.5.6/"),
    "pypsa": ("1.4.0", "PyPSA/PyPSA", "6c45594596cbc5612511ee9202a9e269e5001d88",
              "https://docs.pypsa.org/v1.4.0/"),
}
ROLES = {"py:attr", "py:property", "py:function", "py:method", "py:class"}
PANDAPOWER_DOC_SUPPLEMENT = {
    "pandapower.create_empty_network": "elements/empty_network.html",
    "pandapower.create_bus": "elements/bus.html",
    "pandapower.create_ext_grid": "elements/ext_grid.html",
    "pandapower.create_line_from_parameters": "elements/line.html",
    "pandapower.create_load": "elements/load.html",
    "pandapower.create_switch": "elements/switch.html",
    "pandapower.runpp": "powerflow/run.html",
    "pandapower.runopp": "opf/pypower_run.html",
    "pandapower.timeseries.run_timeseries": "timeseries/run_function.html",
    "pandapower.topology.unsupplied_buses": "topology/searches.html#unsupplied-buses",
    "pandapower.topology.create_nxgraph": "topology/create_graph.html",
}
PYPSA_DOC_SUPPLEMENT = {
    "pypsa.Network.set_snapshots": "api/networks/indexing/#pypsa.network.index.NetworkIndexMixin.set_snapshots",
}


def inventory(path, package):
    with path.open("rb") as handle:
        headers = [handle.readline() for _ in range(4)]
        if headers[0].strip() != b"# Sphinx inventory version 2":
            raise ValueError("Unexpected documentation inventory header")
        entries = zlib.decompress(handle.read()).decode("utf-8").splitlines()
    for line in entries:
        name, role, _, uri, _ = line.split(maxsplit=4)
        if role not in ROLES or not name.startswith(package + "."):
            continue
        if any(part.startswith("_") for part in name.split(".")):
            continue
        if uri.endswith("$"):
            uri = uri[:-1] + name
        yield name, role, uri


def nodes(body, prefix):
    """Index top-level definitions and class members without running source."""
    for node in body:
        if isinstance(node, (ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)):
            qualified = prefix + "." + node.name
            yield qualified, node
            if isinstance(node, ast.ClassDef):
                yield from nodes(node.body, qualified)
        elif isinstance(node, ast.AnnAssign) and isinstance(node.target, ast.Name):
            yield prefix + "." + node.target.id, node
        elif isinstance(node, ast.Assign):
            for target in node.targets:
                if isinstance(target, ast.Name):
                    yield prefix + "." + target.id, node


def index_source(archive, package):
    prefix = archive.namelist()[0]
    if not prefix.endswith("/"):
        raise ValueError("Expected one GitHub archive root")
    index = {}
    digests = {}
    for name in sorted(archive.namelist()):
        relative = name.removeprefix(prefix)
        if not relative.startswith(package + "/") or not relative.endswith(".py"):
            continue
        module = relative.removesuffix(".py").removesuffix("/__init__").replace("/", ".")
        raw = archive.read(name)
        digests[relative] = source_digest(raw)
        tree = ast.parse(raw, filename=relative, type_comments=True)
        for key, node in nodes(tree.body, module):
            index.setdefault(key, []).append((relative, node))
    return index, digests


def source_digest(raw):
    return hashlib.sha256(raw.replace(b"\r\n", b"\n")).hexdigest()


@lru_cache(maxsize=None)
def installed_source_digest(path):
    return source_digest(Path(path).read_bytes()) if path else None


def source_signature(node):
    if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
        result = f" -> {ast.unparse(node.returns)}" if node.returns else ""
        return f"{node.name}({ast.unparse(node.args)}){result}"
    if isinstance(node, ast.AnnAssign):
        return f"{ast.unparse(node.target)}: {ast.unparse(node.annotation)}"
    return None


@lru_cache(maxsize=None)
def resolve(name):
    parts = name.split(".")
    for size in range(len(parts) - 1, 0, -1):
        try:
            current = importlib.import_module(".".join(parts[:size]))
        except (ImportError, OSError, RuntimeError, AttributeError):
            continue
        try:
            for item in parts[size:]:
                current = getattr(current, item)
        except (AttributeError, ImportError, OSError, RuntimeError):
            continue
        return current
    return None


def runtime_target(qualified, obj):
    if obj is None and qualified.startswith("pypsa.Network."):
        # The optimize accessor is installed on Network instances.
        if qualified == "pypsa.Network.optimize":
            obj = importlib.import_module("pypsa").Network().optimize
    if isinstance(obj, property):
        obj = obj.fget
    if obj is None:
        return None, None, None
    target = obj
    if not hasattr(target, "__qualname__") and callable(target):
        target = type(obj).__call__
    target = inspect.unwrap(target)
    path = getattr(target, "__module__", None)
    qualname = getattr(target, "__qualname__", None)
    location = None
    if path and qualname:
        try:
            location = inspect.getsourcefile(target)
        except TypeError:
            pass
        return obj, f"{path}.{qualname}", location
    return obj, None, None


def select_source(index, runtime_name, name, anchor, role):
    for reason, key in (("installed_export", runtime_name), ("documented_name", name),
                        ("documentation_anchor", anchor)):
        definitions = index.get(key, [])
        if not definitions:
            continue
        if role in {"py:function", "py:method"}:
            definitions = [item for item in definitions if isinstance(item[1], (ast.FunctionDef, ast.AsyncFunctionDef))]
        elif role == "py:class":
            definitions = [item for item in definitions if isinstance(item[1], ast.ClassDef)]
        if definitions:
            return reason, key, definitions[-1]
    return "unresolved", None, None


def runtime_signature(obj):
    try:
        return str(inspect.signature(obj)) if callable(obj) else None
    except (ValueError, TypeError):
        return None


def build(package, inventory_path, source_path):
    pinned, repo, commit, docs = PINS[package]
    if version(package) != pinned:
        raise ValueError(f"{package} must be installed at {pinned}")
    with ZipFile(source_path) as archive:
        if not archive.namelist()[0].endswith("-" + commit + "/"):
            raise ValueError("Source archive must match the pinned release commit")
        index, digests = index_source(archive, package)
    records = []
    seen = set()
    entries = list(inventory(inventory_path, package))
    supplement = PANDAPOWER_DOC_SUPPLEMENT if package == "pandapower" else PYPSA_DOC_SUPPLEMENT
    documented = {name for name, _, _ in entries}
    entries.extend((name, "py:function", uri) for name, uri in supplement.items() if name not in documented)
    for name, role, uri in sorted(entries):
        if name in seen:
            continue
        seen.add(name)
        docs_url = urljoin(docs, uri)
        if not docs_url.startswith(docs):
            raise ValueError(f"Inventory target outside the pinned docs: {docs_url}")
        obj, runtime_name, installed_path = runtime_target(name, resolve(name))
        anchor = uri.partition("#")[2]
        match, qualified, definition = select_source(index, runtime_name, name, anchor, role)
        source = None
        signature = runtime_signature(obj)
        if definition:
            relative, node = definition
            source = {
                "qualified_name": qualified, "path": relative, "line": node.lineno,
                "url": f"https://github.com/{repo}/blob/{commit}/{relative}#L{node.lineno}",
                "signature": source_signature(node),
                "matches_installed_source": (
                    match == "installed_export" and installed_source_digest(installed_path) == digests[relative]
                ),
            }
        symbol_type = role.removeprefix("py:")
        record = {
            "id": "python-api:" + name, "kind": "api_surface", "platform": package,
            "version_scope": pinned, "symbol": name, "symbol_type": symbol_type,
            "summary": f"{symbol_type.capitalize()} in the versioned {package} API inventory.",
            "evidence_level": "Official-versioned", "source_ids": [package + "-upstream-doc-inventory"],
            "documentation": docs_url, "source_match": match, "implementation": source,
            "installed_signature": signature, "behavior_verification": "not_covered_by_inventory",
        }
        if runtime_name and match == "installed_export" and anchor in index and anchor != runtime_name:
            record["documentation_anchor_conflict"] = anchor
        records.append(record)
    if not records:
        raise ValueError("No documented public symbols found")
    return {
        "schema_version": "python-api-surface/1",
        "package_version": pinned, "source_commit": commit,
        "documentation_inventory_sha256": hashlib.sha256(inventory_path.read_bytes()).hexdigest(),
        "source_archive_sha256": hashlib.sha256(source_path.read_bytes()).hexdigest(),
        "coverage": dict(Counter(row["source_match"] for row in records)),
        "records": records,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--package", choices=PINS, required=True)
    parser.add_argument("--inventory", type=Path, required=True)
    parser.add_argument("--source-archive", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    result = build(args.package, args.inventory, args.source_archive)
    args.out.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8", newline="\n")
    print(args.package, len(result["records"]), result["coverage"])


if __name__ == "__main__":
    main()
