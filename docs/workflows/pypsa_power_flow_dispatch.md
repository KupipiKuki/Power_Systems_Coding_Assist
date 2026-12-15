# PyPSA power flow and dispatch

Install `pypsa==1.4.0` in a Python environment. The dispatch example explicitly selects HiGHS, provided through `highspy`, a dependency of this PyPSA release. Check the solver installation if the optimization cannot start. [PyPSA 1.4.0 release](https://pypi.org/project/pypsa/1.4.0/)

Run the examples separately from the repository root.

    python power_systems_library/examples/pypsa/two_bus_acpf.py
    python power_systems_library/examples/pypsa/two_snapshot_dispatch.py

## Nonlinear AC power flow

The two-bus model has a 110 kV source and receiving bus, a slack generator, and a line with 2 Ω resistance and 8 Ω reactance. The load is 20 MW and 5 MVAr in the light snapshot and 40 MW and 10 MVAr in the peak snapshot. Set the snapshot index before assigning time series. Call `n.pf()` and review `result["converged"]` for every snapshot and subnetwork before reading `n.buses_t.v_mag_pu`. Use `result["error"]` and `result["n_iter"]` when diagnosing a failed solve. The example checks that the demand bus voltage falls as the load rises. [Power flow API](https://docs.pypsa.org/v1.4.0/api/networks/power-flow/#pypsa.Network.pf)

## Linear economic dispatch

Use a separate single-bus model with two fixed-capacity generators. The cheaper generator can supply up to 40 MW at 10 currency units per MWh. The peaker has 50 MW available at 30 per MWh. Demand is 30 MW and 60 MW. Pass `solver_name="highs"` and check that optimization returns `("ok", "optimal")` before using `n.generators_t.p` or the objective. This optimization checks active-power balance and generator limits. Nonlinear AC feasibility requires a separate analysis. [Optimization API](https://docs.pypsa.org/v1.4.0/api/networks/optimize/)

The objective weights represent one hour for light load and three hours for peak load. They multiply operating costs and leave the instantaneous demand in MW. The separate store and generator weighting columns retain their defaults. They serve storage elapsed time and generator contributions to relevant global constraints, respectively. The expected dispatch is 30 MW cheap and 0 MW peaker for light load, then 40 MW cheap and 20 MW peaker at peak. The weighted cost is 30 × 10 + 3 × (40 × 10 + 20 × 30) = 3,300. [Snapshot weighting reference](https://docs.pypsa.org/v1.4.0/api/networks/indexing/#pypsa.Network.snapshot_weightings)

[AC example](../../power_systems_library/examples/pypsa/two_bus_acpf.py) · [Dispatch example](../../power_systems_library/examples/pypsa/two_snapshot_dispatch.py) · [Validation report](../validation/p3_pypsa_power_flow_dispatch.md)
