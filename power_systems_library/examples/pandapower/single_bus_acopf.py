"""Check a two-source least-cost dispatch using pandapower AC OPF."""

from math import isclose

import pandapower as pp


def main():
    net = pp.create_empty_network()
    bus = pp.create_bus(net, vn_kv=20, min_vm_pu=0.95, max_vm_pu=1.05)
    grid = pp.create_ext_grid(net, bus, vm_pu=1.0, controllable=True,
                             min_p_mw=0, max_p_mw=10, min_q_mvar=-5, max_q_mvar=5)
    cheap = pp.create_sgen(net, bus, p_mw=1, controllable=True,
                           min_p_mw=0, max_p_mw=2, min_q_mvar=-1, max_q_mvar=1)
    pp.create_load(net, bus, p_mw=3, q_mvar=0.3, controllable=False)
    pp.create_poly_cost(net, cheap, "sgen", cp1_eur_per_mw=10)
    pp.create_poly_cost(net, grid, "ext_grid", cp1_eur_per_mw=30)
    pp.runopp(net, numba=False)
    if not net.OPF_converged:
        raise RuntimeError("AC OPF did not converge")
    local_p = net.res_sgen.at[cheap, "p_mw"]
    import_p = net.res_ext_grid.at[grid, "p_mw"]
    for value, expected in [(local_p, 2), (import_p, 1), (net.res_cost, 50)]:
        if not isclose(value, expected, abs_tol=1e-3, rel_tol=0):
            raise RuntimeError(f"Expected {expected}, got {value}")
    print(f"AC OPF: local {local_p:.6f} MW; grid {import_p:.6f} MW; cost {net.res_cost:.6f}")


if __name__ == "__main__":
    main()
