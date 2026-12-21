# NCM I/O contract CPU verification

The fourteen P2/P3 contracts cover the pinned pandapower 3.5.6 and PyPSA
1.4.0 study interfaces. PyPSA uses HiGHS 1.16.1. The packages use separate
environments because their NumPy and pandas pins differ.

| Package | Contracts | Declared obligations passed | Skill examples | Numerical baselines |
| --- | ---: | ---: | ---: | ---: |
| pandapower | 8 | 265 | 3/3 | 2/2 |
| PyPSA | 6 | 126 | 4/4 | 2/2 |

The native Windows runs used CPython 3.14.0. The skill release audit remains
pinned to CPython 3.14.7. The development replay checked every installed
distribution against its lock. The same versions were installed from Linux
wheels in separate WSL CPython 3.14.4 virtual environments.

The suite checks normal operation, types, shapes, units, and each applicable
missing, empty, None, and NaN case. It calls the pinned package for supported
defaults and sentinel values. For rejection policies, it checks the
declared study boundary with invalid specimens before API calls or result
consumption. Those tests describe the caller's validation obligations. A
native package may store an invalid value or normalize it differently.

- pandapower wrote a finite voltage for supplied buses and NaN at an
  unsupplied island. An empty unsupplied-bus set was valid for a connected
  feeder. `runpp` returned None and stored convergence on the network.
- PyPSA returned snapshot-by-subnetwork convergence frames and dispatched
  1 MW and 2 MW across the two snapshots. The fractional snapshot weight
  example yielded a weighted objective of 110. Assigning a float list
  in place to the integer objective weight column can raise `TypeError`
  under pandas 3.1.2. Replacing the column with a float Series on the
  complete snapshot index preserved the fractional weights.

The NCM development dispatcher accepted both full suites under Bubblewrap
and rejected a deliberately wrong output unit in each. The package
profiles passed the host-drive, home, network, read-only, and cleared
environment checks. Each selected package environment was mounted
read-only and the shared EvalPlus environment was absent. The receipts
link the exact suite and policy digests to these verdicts.

- [pandapower receipt](pandapower-io-receipt.json)
- [PyPSA receipt](pypsa-io-receipt.json)

## Reproduce the checks

From the skill checkout, run in each corresponding pinned Windows Python
environment.

```powershell
python -B power_systems_library/tools/verify_io_contracts.py --platform pandapower
python -B power_systems_library/tools/verify_io_contracts.py --platform pypsa
```

For Bubblewrap, provision `$HOME/.ncm-verifiers/pandapower` and
`$HOME/.ncm-verifiers/pypsa` in the Ubuntu WSL distribution with the system
Python and the matching `validation/*-windows-py314.lock.txt` pins.
These two locks resolved as-is with Linux wheels in this run. For example,
from the skill checkout within WSL, using uv:

```sh
for package in pandapower pypsa; do
    envdir="$HOME/.ncm-verifiers/$package"
    uv venv --python /usr/bin/python3 "$envdir"
    uv pip install --python "$envdir/bin/python" --only-binary :all: \
        -r "power_systems_library/validation/$package-windows-py314.lock.txt"
    uv pip check --python "$envdir/bin/python"
done
```

Append `--bubblewrap --ncm-verifier PATH` to each Windows probe command.
Use the NCM development path `ncm_platform/runtime/engine/verifiers.py`.
Pass `--receipt PATH` to save the detailed results. These are CPU toolchain
and I/O contract results. Model quality and serving qualification have their
own gates.

## Versioned references

- [pandapower load parameters](https://pandapower.readthedocs.io/en/v3.5.6/elements/load.html)
- [pandapower 3.5.6 solver implementation](https://github.com/e2nIEE/pandapower/blob/v3.5.6/pandapower/run.py)
- [PyPSA 1.4.0 power flow](https://docs.pypsa.org/v1.4.0/api/networks/power-flow/)
- [PyPSA 1.4.0 optimization](https://docs.pypsa.org/v1.4.0/api/networks/optimize/)
- [PyPSA 1.4.0 snapshot indexing and weighting](https://docs.pypsa.org/v1.4.0/api/networks/indexing/)
