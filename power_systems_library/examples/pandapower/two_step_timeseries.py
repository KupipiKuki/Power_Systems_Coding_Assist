"""Run two balanced power flows with a changing load and in-memory output."""

import pandas as pd
import pandapower as pp
from pandapower.control import ConstControl
from pandapower.timeseries import OutputWriter, run_timeseries
from pandapower.timeseries.data_sources.frame_data import DFData


def main():
    net = pp.create_empty_network()
    source = pp.create_bus(net, vn_kv=20)
    demand = pp.create_bus(net, vn_kv=20, index=30)
    pp.create_ext_grid(net, source)
    pp.create_line_from_parameters(net, source, demand, 2.0, 0.4, 0.3, 0.0, 0.25)
    load = pp.create_load(net, demand, p_mw=0.5, q_mvar=0.1)
    profile = DFData(pd.DataFrame({0: [0.5, 1.5]}))
    ConstControl(net, "load", "p_mw", element_index=[load], profile_name=[0], data_source=profile)
    writer = OutputWriter(net, time_steps=[0, 1], output_path=None,
                          log_variables=[("res_bus", "vm_pu"), ("res_load", "p_mw")])
    run_timeseries(net, time_steps=[0, 1], continue_on_divergence=False, verbose=False,
                   numba=False, lightsim2grid=False)
    vm = writer.output["res_bus.vm_pu"].loc[[0, 1], demand]
    power = writer.output["res_load.p_mw"].loc[[0, 1], load]
    if power.tolist() != [0.5, 1.5] or not 0 < vm.loc[1] < vm.loc[0] < 1:
        raise RuntimeError(f"Unexpected time series results: {power.tolist()}, {vm.tolist()}")
    print(f"Load MW: {power.tolist()}; demand voltage pu: {vm.tolist()}")


if __name__ == "__main__":
    main()
