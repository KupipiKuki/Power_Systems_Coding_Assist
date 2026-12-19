#!/usr/bin/env python3
"""Run selected published examples and compare their output to recorded baselines."""

from __future__ import annotations

import argparse
import json
import math
import os
import re
import subprocess
import sys
from pathlib import Path

from validate_catalogs import validate_fixture_measurements

ROOT = Path(__file__).resolve().parents[1]


def octave_string(value: Path | str) -> str:
    return "'" + str(value).replace("\\", "/").replace("'", "''") + "'"


def invocation(row: dict, args: argparse.Namespace) -> tuple[list[str], dict[str, str]]:
    script = ROOT / row["file"]
    env = dict(os.environ, PYTHONUTF8="1")
    platform = row["platform"]
    if platform == "matpower":
        if not args.octave or not args.matpower_root:
            raise ValueError("MATPOWER fixtures require --octave and --matpower-root")
        statement = (
            f"addpath({octave_string(args.matpower_root.resolve())}); "
            "install_matpower(1, 0, 0); "
            f"assert(strcmp(mpver(), {octave_string(row['version'])})); "
            f"run({octave_string(script)});"
        )
        return [args.octave, "--quiet", "--no-init-file", "--no-site-file", "--eval", statement], env
    python = getattr(args, f"{platform}_python")
    dependency_path = getattr(args, f"{platform}_path")
    if dependency_path:
        env["PYTHONPATH"] = str(dependency_path.resolve())
    statement = (
        "from importlib.metadata import version; from pathlib import Path; import runpy, sys; "
        "package, expected, script = sys.argv[1:]; "
        "assert version(package) == expected, (package, version(package), expected); "
        "runpy.run_path(str(Path(script)), run_name='__main__')"
    )
    return [python, "-B", "-s", "-c", statement, platform, row["version"], str(script)], env


def run_example(row: dict, args: argparse.Namespace) -> subprocess.CompletedProcess:
    command, env = invocation(row, args)
    result = subprocess.run(command, env=env, capture_output=True, encoding="utf-8",
                            errors="replace", timeout=120, cwd=ROOT.parent)
    if result.returncode:
        raise ValueError(f"example exited {result.returncode}\n{result.stdout}{result.stderr}")
    return result


def check_measurements(row: dict, stdout: str) -> dict[str, float]:
    validate_fixture_measurements(row)
    actual = {}
    for pattern in row["patterns"]:
        matches = list(re.finditer(pattern, stdout, re.MULTILINE))
        if len(matches) != 1:
            raise ValueError(f"expected one measurement line for {pattern}, found {len(matches)}")
        actual.update({name: float(value) for name, value in matches[0].groupdict().items()})
    if actual.keys() != row["expected"].keys():
        raise ValueError("measurement names differ from the baseline")
    for name, expected in row["expected"].items():
        value, tol = expected["value"], expected["abs_tol"]
        if not math.isfinite(value) or not math.isfinite(tol) or tol < 0:
            raise ValueError(f"{name}: invalid baseline value or tolerance")
        if not math.isclose(actual[name], value, abs_tol=tol, rel_tol=0):
            raise ValueError(f"{name}: expected {value} ± {tol}; got {actual[name]}")
    return actual


def check_fixture(row: dict, args: argparse.Namespace) -> None:
    result = run_example(row, args)
    actual = check_measurements(row, result.stdout)
    print(f"PASS {row['id']}: {actual}", flush=True)
    if result.stderr:
        print(result.stderr.rstrip(), file=sys.stderr, flush=True)


def add_runtime_arguments(parser: argparse.ArgumentParser) -> None:
    parser.add_argument("--platform", choices=["matpower", "pandapower", "pypsa"])
    parser.add_argument("--octave", help="Octave CLI path")
    parser.add_argument("--matpower-root", type=Path, help="extracted MATPOWER release folder")
    for platform in ("pandapower", "pypsa"):
        parser.add_argument(f"--{platform}-python", default=sys.executable)
        parser.add_argument(f"--{platform}-path", type=Path, help="optional isolated dependency directory")


def main() -> int:
    manifest = json.loads((ROOT / "manifest.json").read_text(encoding="utf-8-sig"))
    rows = json.loads((ROOT / manifest["fixtures"]).read_text(encoding="utf-8-sig"))["fixtures"]
    parser = argparse.ArgumentParser(description=__doc__)
    add_runtime_arguments(parser)
    args = parser.parse_args()
    failed = False
    for row in rows:
        if args.platform and row["platform"] != args.platform:
            continue
        try:
            check_fixture(row, args)
        except (OSError, ValueError, subprocess.TimeoutExpired) as exc:
            print(f"FAIL {row['id']}: {exc}", file=sys.stderr, flush=True)
            failed = True
    return int(failed)


if __name__ == "__main__":
    raise SystemExit(main())
