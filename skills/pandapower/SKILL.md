# pandapower Coding Guide

Use for Python network modeling and calculations with pandapower.

Official references:
- Documentation: https://pandapower.readthedocs.io/en/latest/
- Source: https://github.com/e2nIEE/pandapower
- Check installed-version docs and release notes when APIs or behavior may have changed.

Typical workflows:
- Build networks with pandapower.create functions and inspect element tables.
- Run balanced power flow with pp.runpp, OPF with pp.runopp, and time series with the time-series framework.
- Use native diagnostics for missing reference supply, disconnected elements, invalid parameters, and topology issues.
- Use documented converters for supported formats, then validate the converted network.

Guardrails:
- Element tables are DataFrames; element references are table indices, not MATPOWER bus row positions.
- Check units and conventions for each element. Line parameters are commonly per-kilometer with explicit length; transformer parameters use their own rated quantities.
- Model external grids and generator voltage control deliberately.
- Distinguish runpp from OPF: power flow solves the specified operating point; OPF optimizes controls subject to supported constraints.
- Check net.converged after power flow and inspect result tables, warnings, and limit violations.
- Optional solvers and extras vary by feature. Verify requirements for OPF, short circuit, state estimation, and controllers.
- Three-phase/asymmetric calculations use different element support and options from balanced workflows.

Example shape:

    import pandapower as pp
    net = pp.create_empty_network()
    bus_slack = pp.create_bus(net, vn_kv=110, name="Grid")
    bus_load = pp.create_bus(net, vn_kv=110, name="Load bus")
    pp.create_ext_grid(net, bus=bus_slack, vm_pu=1.0)
    pp.create_line_from_parameters(
        net, from_bus=bus_slack, to_bus=bus_load, length_km=1.0,
        r_ohm_per_km=0.1, x_ohm_per_km=0.4,
        c_nf_per_km=10.0, max_i_ka=0.5,
    )
    pp.create_load(net, bus=bus_load, p_mw=10.0, q_mvar=2.0)
    pp.runpp(net)
    if not net.converged:
        raise RuntimeError("pandapower power flow did not converge")

Confirm parameter and option requirements against the installed version before using this as a template.

## I/O contracts

Use `search_catalogs.py QUERY --detail` and read the version-matched `io_contract`
for the requested API or result. Carry its type, axes, units, and separate rules
for omitted, empty, None, and NaN values into generated code. A reject policy
is a caller validation rule unless the record specifies a native exception.
Check solver outcomes before using results. See the
[CPU verification record](../../docs/validation/ncm_io_contract_cpu.md) for
executed probes and outstanding contract checks.

## Public API inventory

Use `search_catalogs.py 'pandapower.create_switch' --exact --detail` to inspect the pinned documentation and implementation, then use the Grid usage notes and scoped I/O contract. The [Python API expansion](../../docs/validation/python_api_expansion.md) records the difference between source and behavioral evidence.
