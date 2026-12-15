# P5 release checks

## Package and repository skill

WinPython 3.14.7 passed catalog integrity checks. The checker rejected a dangling fixture example ID and a duplicate ID across catalogs. It also caught an omitted access date on the original WindMil source record, which was restored from the source inventory's recorded date.

In the current Codex host, the repository skill entry point and repository instructions were loaded explicitly. From the docs directory, combined platform, version, kind and evidence filters retrieved a verified example and citation for each scenario:

| Task | Exact lookup | Example |
| --- | --- | --- |
| Solve the radial distribution feeder in MATPOWER 8.1 | PQSUM | mp.p5.example.case33bw |
| Run AC OPF in pandapower 3.5.6 | runopp | pp.p4.example.ac_opf |
| Solve economic dispatch in PyPSA 1.4.0 | Network.optimize | pypsa.two_snapshot.dispatch |

Filter-only listing, incompatible version/evidence filters and the existing runpf lookup also passed. This smoke check used explicit repository context in Codex.

## Numerical replay

All five baseline cases passed on Windows x64. Tolerances and example identifiers are recorded in [baselines.json](../../power_systems_library/fixtures/baselines.json). A changed feeder voltage outside the tolerance was rejected in a separate negative check.

| Fixture | Selected observations |
| --- | --- |
| MATPOWER case33bw radial power flow | 33 buses, 32 active branches, 0.913090479 p.u. at bus 18, 0.202677126 MW losses |
| MATPOWER case9 MIPS AC OPF | Objective 5296.686524 and 318.306705 MW of generation |
| pandapower controller time series | 0.5 and 1.5 MW load, 0.998848523 and 0.996837893 p.u. at the receiving bus |
| PyPSA nonlinear power flow | 0.993265716 and 0.986276853 p.u. at the receiving bus |
| PyPSA HiGHS economic dispatch | Optimal solution and weighted cost of 3300 |

The MATPOWER replay used the official MATPOWER 8.1 tag and GNU Octave 11.3.0, including MIPS 1.5.2 for the OPF fixture. Octave printed its known cleanup/shutdown diagnostics and returned exit status 0. The Python replays used the separate P2 and P3 dependency environments. PyPSA printed future warnings about pandas string dtypes and the objective constant default.

## Full audit replay

The full audit command completed from a fresh copy of the source tree on Windows x64. It reused the existing isolated dependency directories after checking every installed version against the committed locks. An independent metadata check confirmed that the 23 pandapower and 50 PyPSA pins satisfy their active dependency requirements.

All 11 examples and all five baseline comparisons passed. That covers four MATPOWER examples in GNU Octave 11.3.0, three pandapower examples, and four PyPSA examples. MATLAB remains pending for the home lab. The [audit setup guide](../audit_reproduction.md) contains the clean-checkout installation and execution commands.

## Reproduction

Run from the repository root. Point the tool to Octave and MATPOWER plus separate Python environments with pandapower 3.5.6 and PyPSA 1.4.0 and highspy installed.

    python power_systems_library/tools/validate_catalogs.py
    python power_systems_library/tools/search_catalogs.py PQSUM --exact --detail --platform MATPOWER --version 8.1 --evidence Official-versioned
    python power_systems_library/tools/run_fixtures.py --octave PATH_TO_OCTAVE_CLI --matpower-root PATH_TO_MATPOWER_8_1 --pandapower-python PATH_TO_PP_PYTHON --pypsa-python PATH_TO_PYPSA_PYTHON

Use --platform to replay one tool's fixtures. For WinPython with dependencies installed in distinct target directories, use --pandapower-path and --pypsa-path; the test run used that configuration. See [P1](p1_matpower_case9.md), [P2](p2_pandapower_two_bus.md), [P3](p3_pypsa_power_flow_dispatch.md), and [P4](p4_core_workflows.md) for earlier examples, package versions and solver checks.
