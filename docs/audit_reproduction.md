# Run the independent audit checks

Use a clean checkout of the submitted revision. The audit tool checks the catalog and fixture references, verifies the recorded runtime and dependency versions, runs every catalogued example, and compares six of the runs with the numerical baselines. It reports each example and returns a nonzero exit code on failure. The catalog checker covers the declared constraints it implements and reference integrity. It is not a general JSON Schema validator.

## Set up the Windows x64 audit environment

Use CPython 3.14.7 and GNU Octave 11.3.0. Portable WinPython and Octave are suitable. Create two environments: pandapower and PyPSA use different NumPy and pandas versions. Supply the path to your CPython 3.14.7 executable if it is not on PATH.

~~~powershell
python -m venv .audit-env/pandapower
python -m venv .audit-env/pypsa
& ./.audit-env/pandapower/Scripts/python.exe -m pip install --only-binary=:all: -r power_systems_library/validation/pandapower-windows-py314.lock.txt
& ./.audit-env/pypsa/Scripts/python.exe -m pip install --only-binary=:all: -r power_systems_library/validation/pypsa-windows-py314.lock.txt
& ./.audit-env/pandapower/Scripts/python.exe -m pip check
& ./.audit-env/pypsa/Scripts/python.exe -m pip check
~~~

The [pandapower lock](../power_systems_library/validation/pandapower-windows-py314.lock.txt) includes 23 exact distribution versions. The [PyPSA lock](../power_systems_library/validation/pypsa-windows-py314.lock.txt) includes 50, including HiGHS through highspy 1.16.1. Use the lock files with the corresponding Python environments only.

Extract the [MATPOWER 8.1 tag archive](https://codeload.github.com/MATPOWER/matpower/zip/refs/tags/8.1) outside the checkout. The archive used here had SHA-256 aebdc566e7d09a747c9197e7f69815e00cfe1d84db980d2121821b99b679c383. Use the extracted directory containing install_matpower.m. On Windows, the archive's documentation symlinks can be skipped. The runtime files and bundled cases must remain intact.

## Run from the repository root

~~~powershell
python power_systems_library/tools/run_audit.py --octave 'C:/path/to/octave-cli.exe' --matpower-root 'C:/path/to/matpower-8.1' --pandapower-python './.audit-env/pandapower/Scripts/python.exe' --pypsa-python './.audit-env/pypsa/Scripts/python.exe'
~~~

The development baseline inventory requests 11 example passes with six comparisons. The release audit recorded five comparisons. Use --platform matpower, --platform pandapower or --platform pypsa to run a single platform. The runner also accepts --pandapower-path and --pypsa-path for separately installed dependency directories, such as those used with portable WinPython.

| Runtime | Examples |
| --- | --- |
| MATPOWER via Octave | Case9 AC power flow, case9 DC power flow, case9 MIPS AC OPF, case33bw radial AC power flow |
| pandapower | Two-bus AC power flow and island check, two-step controller time series, single-bus AC OPF |
| PyPSA | Two-bus AC power flow, weighted two-snapshot dispatch, storage dispatch, capacity expansion |

For a separate retrieval spot check, search for PQSUM, runopp or Network.optimize with --exact --detail and the desired platform and version. See [P5 validation](validation/p5_release_checks.md) for the tested filter combinations and the distinction between the example assertions and the numerical baseline replay.

MATLAB validation remains pending for the home lab. Run the four MATPOWER scripts directly there after configuring the official MATPOWER 8.1 release, and record the MATLAB release, result, and any warnings. The audit command validates the Windows Octave path.
