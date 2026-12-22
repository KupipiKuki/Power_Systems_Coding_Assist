# Power Systems Coding Assistant 0.1.1

Version 0.1.1 is packaged in this workspace as a repository skill. Open the repository in Codex and start at [SKILL.md](../SKILL.md). Keep the package directory and documentation together for relative links. Retrieval and fixture tooling require Python 3.10 or later and use the standard library. The numerical examples require their target packages in separate environments where dependencies differ.

| Platform | Validated environment | Supported examples |
| --- | --- | --- |
| MATPOWER 8.1 | Windows x64, GNU Octave 11.3.0, bundled MIPS 1.5.2 for AC OPF | case9 AC and DC power flow and AC OPF, plus case33bw radial distribution AC power flow |
| pandapower 3.5.6 | Windows x64, WinPython 3.14.7, native balanced power flow and PYPOWER for AC OPF | Two-bus power flow and island diagnosis, controller time series, single-bus AC OPF |
| PyPSA 1.4.0 | Windows x64, WinPython 3.14.7, Linopy 0.10.1 and HiGHS 1.16.1 for optimization | Nonlinear power flow, weighted dispatch, storage dispatch, capacity expansion |

The [audit setup guide](audit_reproduction.md) pins the validation environments and gives one command for all 11 examples. The catalog and source provenance are in the [package README](../power_systems_library/README.md). The [P5 validation report](validation/p5_release_checks.md) links the earlier runtime reports. MATLAB is deferred to the home lab. Octave emits runtime cleanup warnings in some MATPOWER runs. Distribution coverage is balanced and radial.

## Release verification

On Windows x64 with CPython 3.14.0 and separate environments installed from the repository locks, all seven pandapower and PyPSA examples passed with four numerical baseline comparisons. The fixture parser regression suite rejects duplicate output lines and repeated measurement names. MATPOWER examples and their two baselines carry forward the recorded Octave 11.3.0 release audit. The MATLAB lane remains separate.

The troubleshooting catalog (`power_systems_library/references/troubleshooting.json`) links convergence, supply-island and dispatch-termination findings to their tested examples. These published cases are suitable for retrieval and regression. Preserve distinct problem families for blind NCM tests.

## Maintenance

When updating a package pin, review the upstream release notes and the versioned API sources used by each affected record. Update the source inventory, catalog version scopes, and environment metadata. Replay the example and package checks. If an intentional change moves a reference value outside its tolerance, record the reason and revise the baseline and changelog together.
