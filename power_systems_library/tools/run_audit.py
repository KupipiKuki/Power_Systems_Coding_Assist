#!/usr/bin/env python3
"""Verify the locked environment, run every catalog example, and replay baselines."""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
from pathlib import Path

from run_fixtures import ROOT, add_runtime_arguments, check_measurements, run_example
from validate_catalogs import main as validate_catalogs

LOCKS = ROOT / "validation"
PYTHON_VERSION = "3.14.7"
OCTAVE_VERSION = "11.3.0"
PLATFORMS = ("matpower", "pandapower", "pypsa")


def check_process(command: list[str], env: dict[str, str] | None = None) -> str:
    result = subprocess.run(command, env=env, capture_output=True, encoding="utf-8",
                            errors="replace", timeout=120, cwd=ROOT.parent)
    if result.returncode:
        raise ValueError(result.stdout + result.stderr)
    return result.stdout


def check_runtime(platform: str, args: argparse.Namespace) -> None:
    if platform == "matpower":
        if not args.octave or not args.matpower_root:
            raise ValueError("MATPOWER audit requires --octave and --matpower-root")
        version = check_process([args.octave, "--quiet", "--no-init-file", "--no-site-file",
                                 "--eval", "disp(OCTAVE_VERSION);"]).strip()
        if version != OCTAVE_VERSION:
            raise ValueError(f"expected GNU Octave {OCTAVE_VERSION}, got {version}")
        print(f"PASS runtime: GNU Octave {version}", flush=True)
        return

    python = getattr(args, f"{platform}_python")
    dependency_path = getattr(args, f"{platform}_path")
    env = dict(os.environ, PYTHONUTF8="1")
    if dependency_path:
        env["PYTHONPATH"] = str(dependency_path.resolve())
    else:
        env.pop("PYTHONPATH", None)
    script = """
from importlib.metadata import distribution
from pathlib import Path
import platform
import sys

expected_python, lock, dependency_path = sys.argv[1:]
actual = platform.python_version()
if sys.platform != "win32" or platform.machine().upper() not in {"AMD64", "X86_64"}:
    raise SystemExit("This audit lock targets Windows x64.")
if actual != expected_python:
    raise SystemExit(f"Expected Python {expected_python}, got {actual}.")
count = 0
for line in Path(lock).read_text(encoding="utf-8").splitlines():
    if not line or line.startswith("#"):
        continue
    name, expected = line.split("==", 1)
    package = distribution(name)
    if package.version != expected:
        raise SystemExit(f"{name}: expected {expected}, got {package.version}")
    if dependency_path and not package.locate_file("").resolve().is_relative_to(Path(dependency_path)):
        raise SystemExit(f"{name} was loaded outside the isolated dependency directory.")
    count += 1
if count == 0:
    raise SystemExit("The validation lock is empty.")
print(f"Python {actual}, {count} pinned distributions")
"""
    lock = LOCKS / f"{platform}-windows-py314.lock.txt"
    output = check_process([python, "-B", "-s", "-c", script, PYTHON_VERSION, str(lock),
                            str(dependency_path.resolve()) if dependency_path else ""], env)
    print(f"PASS runtime: {platform} ({output.strip()})", flush=True)


def read(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8-sig"))


def audit_inventory(manifest: dict) -> tuple[list[dict], dict[str, dict]]:
    examples = []
    for path in manifest["catalogs"].values():
        for record in read(ROOT / path)["records"]:
            if record["kind"] == "example":
                examples.append({
                    "id": record["id"], "file": record["file"],
                    "platform": record["platform"].casefold(), "version": record["version_scope"],
                })
    registered = [row["file"] for row in examples]
    shipped = {path.relative_to(ROOT).as_posix() for path in (ROOT / "examples").rglob("*")
               if path.is_file() and path.suffix in {".py", ".m"}}
    if len(set(registered)) != len(registered) or set(registered) != shipped or not shipped:
        raise ValueError("Each shipped .py or .m example must have exactly one catalog record.")
    fixtures = {row["example_id"]: row for row in read(ROOT / manifest["fixtures"])["fixtures"]}
    return examples, fixtures


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    add_runtime_arguments(parser)
    args = parser.parse_args()
    if validate_catalogs():
        return 1

    try:
        examples, fixtures = audit_inventory(read(ROOT / "manifest.json"))
        selected = [row for row in examples if not args.platform or row["platform"] == args.platform]
        if not selected:
            raise ValueError("No examples found for requested platform.")
        for platform in PLATFORMS:
            if any(row["platform"] == platform for row in selected):
                check_runtime(platform, args)
    except (OSError, ValueError, KeyError, subprocess.TimeoutExpired) as exc:
        print(f"FAIL audit setup: {exc}", file=sys.stderr)
        return 1

    passed = 0
    baselines_passed = 0
    for row in selected:
        try:
            result = run_example(row, args)
            baseline = fixtures.get(row["id"])
            measurements = check_measurements(baseline, result.stdout) if baseline else None
            print(f"PASS {row['id']}" + (f" (baseline {measurements})" if baseline else ""), flush=True)
            if result.stdout.strip():
                print(result.stdout.rstrip(), flush=True)
            if result.stderr.strip():
                print(result.stderr.rstrip(), file=sys.stderr, flush=True)
            passed += 1
            baselines_passed += int(baseline is not None)
        except (OSError, ValueError, subprocess.TimeoutExpired) as exc:
            print(f"FAIL {row['id']}: {exc}", file=sys.stderr, flush=True)

    planned_baselines = sum(row["id"] in fixtures for row in selected)
    print(f"Audit: {passed}/{len(selected)} examples and {baselines_passed}/{planned_baselines} baselines passed.")
    return int(passed != len(selected))


if __name__ == "__main__":
    raise SystemExit(main())
