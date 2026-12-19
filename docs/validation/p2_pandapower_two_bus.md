# P2 validation report

The pilot targets the published pandapower 3.5.6 release. The moving documentation endpoint showed 4.0.0 during source review, so the catalog uses release-specific documentation and source for 3.5.6. See the [release](https://pypi.org/project/pandapower/3.5.6/) and [source inventory](../../power_systems_library/references/sources.json).

## Checks

- Source review covered network creation, element parameters and units, balanced power flow, bus voltage results and unsupplied-bus topology.
- The catalog checker passed on WinPython 3.14.7 with both pilot catalogs registered.
- Five JSON retrieval checks passed for the pandapower platform, exact runpp and unsupplied_buses lookups, a balanced AC power flow concept lookup, and the existing MATPOWER runpf lookup. The API results included source records and example paths.
- The example passed on Windows x64 with WinPython 3.14.7, pandapower 3.5.6, NumPy 2.4.6, SciPy 1.18.1 and pandas 2.3.3. The test confirmed that the core libraries loaded from the temporary dependency directory.
- Balanced Newton–Raphson converged with optional accelerators disabled. Bus 10 measured 1.000000000 p.u. and bus 30 measured 0.997543560 p.u. After taking the line out of service, the topology diagnostic returned only bus 30. The process exited with code 0.

## Reproduce

Use a Python environment with pandapower 3.5.6. Run these from the repository root.

    python power_systems_library/tools/validate_catalogs.py
    python power_systems_library/tools/search_catalogs.py runpp --exact --detail
    python power_systems_library/tools/search_catalogs.py unsupplied_buses --exact --detail
    python power_systems_library/examples/pandapower/two_bus_acpf.py

The checks cover one synthetic balanced network and its deliberately disconnected load bus.

## Development regression baseline

The public regression fixture asserts both voltages and requires exactly bus 30 in the isolated-bus result. The receiving voltage target is independent of the solver output. At 20 kV and 10 MVA, the series impedance is 0.02 + j0.015 p.u. and the load is 0.10 + j0.03 p.u. With no shunt and the sending phasor fixed at 1 p.u., the receiving phasor and load satisfy V + Z·conj(S/V) = 1.

Let u be the squared receiving-voltage magnitude and a + jb = Z·conj(S). Taking magnitudes after multiplying by conj(V) gives u² + (2a − 1)u + a² + b² = 0. The high-voltage root gives 0.9975435599046674 p.u., which agrees with the recorded P2 value. The fixture allows 1e-7 p.u. absolute error. Replay it in a pinned pandapower environment with:

    python power_systems_library/tools/run_fixtures.py --platform pandapower

Development replay on Windows x64 with CPython 3.14.0 and the repository's pandapower 3.5.6 dependency lock passed both the two-bus and time-series baselines. The two-bus run measured 1.0 p.u. at bus 10 and 0.997543560 p.u. at bus 30. Taking the line out of service identified only bus 30.

Use this public fixture for regression. Keep independently authored NCM evaluation cases in separate project families.
