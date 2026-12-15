# MATPOWER radial distribution power flow

Use the MATPOWER 8.1 bundled `case33bw` model. It represents the 12.66 kV Baran–Wu balanced distribution feeder with 33 buses. Keep the case's open tie branches out of service. The case function already converts the embedded kW and kVAr loads to MW and MVAr and line impedances in ohms to per unit on the case base. [Case source and Baran–Wu attribution](https://github.com/MATPOWER/matpower/blob/8.1/data/case33bw.m)

After adding MATPOWER to your MATLAB or Octave path, run from the repository root.

    run('power_systems_library/examples/matpower/case33bw_distribution_acpf.m')

The example checks that all 33 buses are reachable from the reference bus through the 32 in-service branches. It uses the radial power summation algorithm, `PQSUM`. Check the solver's success flag before reading voltages, and use `BUS_I` to identify the minimum-voltage bus. Total active losses are the sum of the two end injections on in-service branches. The script checks this total against generation less demand. [Solver options](https://matpower.org/doc/ref-manual/legacy/functions/mpoption.html)

The validated run gave 0.913090479 p.u. at bus 18 and 0.202677126 MW of losses. If you change switch status or topology, recheck connectivity and radiality before calling `PQSUM`. This is a balanced equivalent and does not represent phase imbalance or switching-device behavior.

[Example](../../power_systems_library/examples/matpower/case33bw_distribution_acpf.m) · [Validation report](../validation/p5_release_checks.md)
