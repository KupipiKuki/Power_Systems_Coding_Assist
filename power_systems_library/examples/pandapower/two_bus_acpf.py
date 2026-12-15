"""Balanced AC power flow and island diagnostic for pandapower 3.5.6."""

from math import isclose, isfinite

import pandapower as pp
from pandapower.topology import unsupplied_buses


def main():
    net = pp.create_empty_network(f_hz=60, sn_mva=10)
    source = pp.create_bus(net, vn_kv=20, index=10)
    demand = pp.create_bus(net, vn_kv=20, index=30)
    pp.create_ext_grid(net, bus=source, vm_pu=1.0)
    line = pp.create_line_from_parameters(
        net, source, demand, length_km=2, r_ohm_per_km=0.4,
        x_ohm_per_km=0.3, c_nf_per_km=0, max_i_ka=0.25,
    )
    pp.create_load(net, bus=demand, p_mw=1, q_mvar=0.3)
    if unsupplied_buses(net):
        raise RuntimeError("The intact example has unsupplied buses.")

    pp.runpp(net, algorithm="nr", numba=False, lightsim2grid=False)
    if not net.converged:
        raise RuntimeError("The balanced AC power flow did not converge.")
    source_vm = net.res_bus.at[source, "vm_pu"]
    demand_vm = net.res_bus.at[demand, "vm_pu"]
    if not (isclose(source_vm, 1.0, abs_tol=1e-8)
            and isfinite(demand_vm) and 0 < demand_vm < source_vm):
        raise RuntimeError("Unexpected voltage results for the two-bus model.")
    print(f"pandapower {pp.__version__}: converged={net.converged}")
    print(f"bus {source}: {source_vm:.9f} pu; bus {demand}: {demand_vm:.9f} pu")

    # Diagnose a deliberate island without reading the previous solution.
    net.line.at[line, "in_service"] = False
    unsupplied = unsupplied_buses(net)
    if unsupplied != {demand}:
        raise RuntimeError(f"Expected only bus {demand} to be unsupplied: {unsupplied}")
    print(f"Out-of-service line: unsupplied bus IDs {sorted(unsupplied)}")


if __name__ == "__main__":
    main()
