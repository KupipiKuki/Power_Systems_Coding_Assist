# P3 validation report

The pilot uses [PyPSA 1.4.0](https://pypi.org/project/pypsa/1.4.0/). Source review covered nonlinear convergence and result indexing, optimizer termination, snapshot weights, and generator cost and dispatch. The [catalog](../../power_systems_library/references/pypsa_p3.json) resolves its source IDs against the package inventory.

## Results

| Check | Observed result |
| --- | --- |
| Catalog integrity | Passed with MATPOWER, pandapower and PyPSA catalogs registered. |
| Retrieval | Seven queries passed for PyPSA, Network.pf, Network.optimize, snapshot_weightings.objective, a two-snapshot dispatch concept, MATPOWER runpf, and pandapower runpp. Exact API results included signatures, citations and example paths. |
| Nonlinear AC power flow | Both snapshots converged on the one AC subnetwork. Source voltage was 1.0 p.u. in both. Demand voltage was 0.993265716 p.u. at light load and 0.986276853 p.u. at peak. |
| Linear dispatch | HiGHS returned ok/optimal. Cheap/peaker output was 30/0 MW at light load and 40/20 MW at peak. Operating cost with objective weights of one and three hours was 3,300. |

The scripts exited with code 0 on Windows x64 using WinPython 3.14.7, PyPSA 1.4.0, Linopy 0.10.1, HiGHS 1.16.1 through highspy, NumPy 2.5.5, pandas 3.1.2 and SciPy 1.18.1. The test checked that these libraries were imported from the temporary dependency directory. PyPSA emitted future warnings about string dtypes and the upcoming objective-constant default. The first dispatch attempt hit a pandas dtype error with partial-column assignment of float weights. Assigning the complete indexed objective column resolved it.

## Reproduce

Use a Python environment with pypsa==1.4.0 and HiGHS available through highspy. Run from the repository root.

    python power_systems_library/tools/validate_catalogs.py
    python power_systems_library/tools/search_catalogs.py Network.pf --exact --detail
    python power_systems_library/tools/search_catalogs.py Network.optimize --exact --detail
    python power_systems_library/examples/pypsa/two_bus_acpf.py
    python power_systems_library/examples/pypsa/two_snapshot_dispatch.py

These observations cover the two synthetic models and the declared environment. The dispatch example contains one bus and checks economic dispatch, without testing AC feasibility or transmission constraints.
