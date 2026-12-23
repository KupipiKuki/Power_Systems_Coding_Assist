# Core workflows for MATPOWER, pandapower, and PyPSA

Use the same package versions as the pilots. Each example uses a bundled or synthetic model and checks a small set of observable results. Inspect the solver status before reading results. See the [catalog](../../power_systems_library/references/core_p4.json) for versioned source references and the [validation report](../validation/p4_core_workflows_report.md) for observed results.

## MATPOWER 8.1

Set up MATPOWER in MATLAB or Octave and make the bundled `case9` available on the path. From the repository root, use `run('power_systems_library/examples/matpower/<file>.m')`.

| Example | Model and checks |
| --- | --- |
| [case9_dcpf.m](../../power_systems_library/examples/matpower/case9_dcpf.m) | Use `rundcpf` for the lossless DC approximation. Check success, finite voltage angles, total MW balance, and equal and opposite branch end injections. Read angles by external bus ID. |
| [case9_acopf.m](../../power_systems_library/examples/matpower/case9_acopf.m) | Use `runopf` with the AC model and bundled MIPS solver. Check success and a finite objective. Check voltage and generator bounds and apparent-power ratings at both ends of rated branches. |

The DC solve holds the approximation's assumptions and gives no reactive-power or voltage-magnitude solution. The AC OPF uses the case's generator cost curves and limits. Solver success and the example's checks cover the tested operating point.

## pandapower 3.5.6

Install `pandapower==3.5.6` in its own Python environment. Run each linked file with Python.

| Example | Model and checks |
| --- | --- |
| [two_step_timeseries.py](../../power_systems_library/examples/pandapower/two_step_timeseries.py) | Set a load profile with `DFData` and `ConstControl`. Run two balanced power flows and collect results in memory with `OutputWriter`. Check the MW profile and the voltage drop using labels for step and element. |
| [single_bus_acopf.py](../../power_systems_library/examples/pandapower/single_bus_acopf.py) | Model a fixed 3 MW load, a cheaper controllable static generator capped at 2 MW, and a higher-cost external grid. Set active and reactive bounds and costs before calling `runopp`. Check `OPF_converged`, the two dispatch results, and the cost. |

The time series example stops on divergence and keeps separate results for both time steps. For a failed OPF, review bounds, reference supply, connectivity and cost definitions before revising solver options. A one-bus result does not exercise branch constraints.

## PyPSA 1.4.0

Install `pypsa==1.4.0` in a separate Python environment with HiGHS available through `highspy`. Run each linked file with Python. Both use two snapshots with default one-hour weights and require `("ok", "optimal")` before reading the solution.

| Example | Model and checks |
| --- | --- |
| [two_snapshot_storage.py](../../power_systems_library/examples/pypsa/two_snapshot_storage.py) | A lossless 4 MW, 4 MWh storage unit starts empty and charges from cheap generation. Check 4 MW charging, 4 MW discharging, the state of charge, and peak backup output and cost. |
| [two_snapshot_capacity_expansion.py](../../power_systems_library/examples/pypsa/two_snapshot_capacity_expansion.py) | Let the candidate generator choose a continuous capacity up to 10 MW, with time-varying availability and positive capital cost. Check that 6 MW is built and dispatched at 2 and 6 MW, with objective 30. |

Storage chronology uses the store snapshot weights. Operating costs use objective weights. In the investment example, capital cost is stated per MW for the modeled horizon. These single-bus linear models check optimization behavior. Use a separate nonlinear calculation for AC voltage and reactive-power behavior.

## Cross-tool quantity mapping

| Quantity | MATPOWER | pandapower | PyPSA |
| --- | --- | --- | --- |
| Bus identity | External `BUS_I` | Bus table index | Named bus label |
| Voltage magnitude and angle | `VM` in p.u., `VA` in degrees | `res_bus.vm_pu` and `va_degree` | `buses_t.v_mag_pu` and `v_ang` in radians |
| Active power sign | `PD` is positive demand, `PG` positive generation | Load is positive demand. `res_bus.p_mw` is positive for net consumption. | Load `p_set` is positive demand. Bus `p` is positive for net injection. |
| Line impedance | `BR_R` and `BR_X` in p.u. on the case base | Ω/km with explicit length in km | `r` and `x` in Ω for a line without a standard type |
| Typical line limit | `RATE_A` in MVA | `max_i_ka` in kA plus OPF loading settings | `s_nom` in MVA and the relevant per-unit limit |

Set a common base and sign convention before comparing results. A current rating converted to MVA depends on voltage. Align reference buses, topology, formulations, limits and cost time basis explicitly.

[MATPOWER case format](https://matpower.org/doc/ref-manual/legacy/functions/caseformat.html) · [pandapower units and conventions](https://pandapower.readthedocs.io/en/v3.5.6/about/units.html) · [PyPSA bus attributes](https://docs.pypsa.org/v1.4.0/user-guide/components/buses/) · [PyPSA line attributes](https://docs.pypsa.org/v1.4.0/user-guide/components/lines/)
