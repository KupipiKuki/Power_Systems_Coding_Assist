# P4 validation report

All six workflow examples and the package checks passed. These are observations for the specified small models.

| Workflow | Runtime and observed result |
| --- | --- |
| MATPOWER DC power flow | MATPOWER 8.1 with GNU Octave 11.3.0. Case9 solved with a total active-power imbalance of −5.68 × 10⁻¹⁴ MW and the branch-end balance assertions passed. |
| MATPOWER AC OPF | Same MATPOWER and Octave versions, with bundled MIPS 1.5.2. Objective 5296.686524 and total generation 318.306705 MW. Voltage, generator and branch limit assertions passed at the script's 0.001 tolerance. |
| pandapower time series | pandapower 3.5.6 on WinPython 3.14.7. The output contained 0.5 and 1.5 MW, with receiving voltages of 0.998848523 and 0.996837893 p.u. |
| pandapower AC OPF | Same pandapower and Python versions, with PYPOWER. Local generation 1.999990 MW, grid supply 1.000010 MW and objective 50.000191. |
| PyPSA storage dispatch | PyPSA 1.4.0 on WinPython 3.14.7 with Linopy 0.10.1 and HiGHS 1.16.1. Optimal result with net storage power −4 and +4 MW, stored energy 4 and 0 MWh, and objective 140. |
| PyPSA capacity expansion | Same PyPSA, Python and solver versions. Optimal result with 6 MW added, candidate dispatch of 2 and 6 MW, and objective 30. |

MATPOWER used the same tagged source archive as P1. Octave emitted handle class cleanup warnings and a shutdown diagnostic. Both example assertions completed and the Octave process exited with status 0. MATLAB remains untested. The Python runs used the same separate temporary dependency environments as P2 and P3. Both PyPSA runs emitted the pandas string dtype future warning and reported optimal termination. All four Python scripts exited with status 0.

The catalog checker passed on WinPython 3.14.7. Exact JSON retrieval checks passed for all 18 P4 API, field and workflow records. The checks confirmed their citations and example paths.

See the [workflow guide](../workflows/p4_core_workflows.md) for setup, runnable examples, and the cross-tool quantity mapping. From the repository root, run python power_systems_library/tools/validate_catalogs.py for the package checks.
