# pandapower two-bus AC power flow

Use the published pandapower 3.5.6 release. Install it in your Python environment with `python -m pip install "pandapower==3.5.6"`, then run from the repository root.

    python power_systems_library/examples/pandapower/two_bus_acpf.py

The synthetic model uses a 60 Hz network with a 10 MVA base. Connect the external grid to bus 10 and set its voltage to 1.0 per unit. Both buses have a nominal voltage of 20 kV. The line is 2 km long with resistance and reactance in ohms per kilometer, capacitance in nanofarads per kilometer, and a current rating in kA. Bus 30 consumes 1 MW and 0.3 MVAr.

Run balanced Newton–Raphson power flow and check `net.converged` before reading results. The script disables the optional accelerators for reproducibility. A solver exception also stops the script. Use the returned bus IDs as labels in `net.res_bus.at[bus_id, "vm_pu"]`. The deliberately nonconsecutive IDs distinguish labels from row positions. Expect a finite receiving voltage below the source voltage for this model.

## Diagnosing an island

Before interpreting a solve, use `pandapower.topology.unsupplied_buses(net)` to check supply connectivity for this external-grid model. The intact network returns an empty set. Taking its only line out of service leaves bus 30 unsupplied. For an unexpected island, check the affected bus and line service flags, their endpoints, and the switch states. Restore the intended connection and rerun the check and solve before interpreting fresh results.

The example changes the line state after its first solve and uses only the topology diagnostic on that modified network. The printed voltages describe the intact network.

[Runnable example](../../power_systems_library/examples/pandapower/two_bus_acpf.py) · [Validation report](../validation/p2_pandapower_two_bus.md)
