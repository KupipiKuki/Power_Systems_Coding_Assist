# MATPOWER case9 AC power flow

This workflow loads the bundled MATPOWER 8.1 case9 dataset and solves a default AC power flow. The official case data define nine buses and three generators. `runpf` uses full AC Newton's method by default and returns a `success` field with the result struct.

## Run

Install MATPOWER 8.1 and add the MATPOWER root and its subdirectories to the MATLAB or Octave path using the upstream setup instructions. Then run from this repository root:

    run('power_systems_library/examples/matpower/case9_acpf.m')

The example loads `case9` by name, checks the solve status before using result values, and reports voltage magnitude in per unit keyed by the case's external bus IDs using the named `BUS_I` and `VM` constants.

## Expected checks

- The MATPOWER result success flag is true.
- The result includes nine finite, positive bus voltage magnitudes.
- Bus IDs are reported from `results.bus(:, BUS_I)`, not inferred from row positions.

These checks are a smoke check. No numerical golden is recorded until a specific MATLAB/Octave version and reproducible baseline are available. See catalog records `mp.workflow.case9.acpf` and `mp.case9.acpf`.
