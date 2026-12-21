# PyPSA Coding Guide

Use for Python power-system modeling and optimization with PyPSA.

Official references:
- Documentation: https://docs.pypsa.org/stable/
- Source: https://github.com/PyPSA/PyPSA
- PyPSA 1.x changed parts of the optimization API; verify examples against the installed version and consult release notes.

Typical workflows:
- Build a pypsa.Network with buses, carriers, generators, loads, lines, transformers, links, stores, and storage units as needed.
- Use n.pf() for nonlinear AC power flow, n.lpf() for linearized power flow, and the supported optimization interface for dispatch or planning.
- Configure snapshots and component time series deliberately; confirm time weighting matches the modeled horizon.
- Use n.optimize(...) for supported optimization workflows, adding documented constraints and solver options.
- Inspect consistency checks, optimization termination, objective, and component results.

Guardrails:
- PyPSA uses component tables and named indices; do not transfer pandapower or MATPOWER indexing assumptions.
- Set carriers and nominal parameters explicitly. Distinguish fixed capacities from extendable capacities and provide bounds where required.
- Check sign conventions for generators, loads, links, stores, and storage units against component documentation.
- Distinguish nonlinear AC power flow, linearized power flow, and optimization formulations. A feasible linear optimization solution is not automatically AC feasible.
- Verify solver installation and supported features; optimization may require an external solver.
- For multi-period models, check snapshot weighting, time-dependent attributes, storage chronology, and state-of-charge boundaries.
- Confirm consistency and solver status before interpreting prices, dispatch, or expansion results.

Example shape:

    import pypsa
    n = pypsa.Network()
    n.add("Bus", "bus0", v_nom=110)
    n.add("Generator", "grid", bus="bus0", p_nom=100, marginal_cost=50)
    n.add("Load", "demand", bus="bus0", p_set=40)
    n.pf()

This is a minimal network shape. Use the official quickstart for the relevant workflow and confirm API behavior for the installed version.

## I/O contracts

Use `search_catalogs.py QUERY --detail` and read the version-matched `io_contract`
for the requested API or result. Carry its type, axes, units, and separate rules
for omitted, empty, None, and NaN values into generated code. A reject policy
is a caller validation rule unless the record specifies a native exception.
Check solver outcomes before using results. See the
[CPU verification record](../../docs/validation/ncm_io_contract_cpu.md) for
executed probes and outstanding contract checks.

## Public API inventory

Use `search_catalogs.py 'pypsa.Network.add' --exact --detail` for the pinned documentation and implementation. Use the Grid usage notes and scoped I/O contracts for network construction, power flow, and dispatch. See the [Python API expansion](../../docs/validation/python_api_expansion.md) for verification coverage.
