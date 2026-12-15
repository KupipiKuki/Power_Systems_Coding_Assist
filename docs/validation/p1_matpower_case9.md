# P1 validation report — MATPOWER case9 AC power flow

## Scope

The P1 catalog, case9 workflow, and runnable MATLAB/Octave example are source-reviewed against MATPOWER 8.1. The example uses the upstream bundled case9 data by name. No numerical golden is defined.

## Source review

| Source ID | Reference | Use |
| --- | --- | --- |
| `matpower-runpf-81` | [runpf reference](https://matpower.org/doc/ref-manual/legacy/functions/runpf.html) | AC default, accepted inputs, result struct and success flag |
| `matpower-loadcase-81` | [loadcase reference](https://matpower.org/doc/ref-manual/legacy/functions/loadcase.html) | Case name loading and struct return |
| `matpower-caseformat-81` | [caseformat reference](https://matpower.org/doc/ref-manual/legacy/functions/caseformat.html) | Case fields, data columns, units and version 2 |
| `matpower-idx-bus-81` | [idx_bus source at tag 8.1](https://github.com/MATPOWER/matpower/blob/8.1/lib/idx_bus.m) | Named BUS_I and VM column constants |
| `matpower-case9-81` | [case9 source at tag 8.1](https://github.com/MATPOWER/matpower/blob/8.1/data/case9.m) | Bundled nine-bus case and provenance |
| `matpower-release-81` | [MATPOWER 8.1 release](https://github.com/MATPOWER/matpower/releases/tag/8.1) | Release pin |

Access checked 2026-12-15. Catalog items retain these source IDs.

## Results

- Source and static example review completed. The script prints bus IDs and voltages with `fprintf` and uses no table dependency.
- The catalog checker passed on Windows with WinPython 3.14.7 at `C:/data/WPy64-31470/python/python.exe`. It uses the declared record schemas for the supported constraints and checks catalog references.
- JSON retrieval passed. The exact MATPOWER and `runpf` queries returned one result each. The `runpf` result included the signature, source and example path. The AC power flow concept query returned three results.
- Six in-memory mutations were rejected with exit status 1 and the expected diagnostic. The mutations covered a duplicate record ID, missing summary, missing example file field, unknown source ID, unknown example ID and a nonexistent example file.
- Target execution passed with warnings on Windows x64, GNU Octave 11.3.0 and the official MATPOWER 8.1 tag (release commit 1a828c7). The bundled case resolved to that release's data/case9.m.
- MATPOWER's default Newton AC polar power flow converged in four iterations with success=1 and process exit status 0. The example printed nine finite positive voltages and a separate assertion verified bus IDs 1–9. The observed range was 0.995630858 p.u. at bus 9 to 1.040000000 p.u. at bus 1. These are smoke-run observations.
- Octave reported handle class delete-method conflicts for mp.nme_shunt_ac / mp.form_acp and mp.task_pf / mp.task_shared_legacy. The solve and result assertions still completed. MATLAB remains untested.

## Reproduction commands

From the repository root, run:

    python power_systems_library/tools/validate_catalogs.py
    python power_systems_library/tools/search_catalogs.py MATPOWER --exact --detail
    python power_systems_library/tools/search_catalogs.py runpf --exact --detail
    python power_systems_library/tools/search_catalogs.py "AC power flow" --json
    octave-cli --quiet --no-init-file --no-site-file --eval "addpath('path/to/matpower-8.1'); install_matpower(1, 0, 0); assert(strcmp(mpver(), '8.1')); run('power_systems_library/examples/matpower/case9_acpf.m'); assert(isequal(sort(bus_ids), (1:9)'));"

The run used the portable octave-cli.exe in C:/data/octave-11.3.0-w64/mingw64/bin. The release was extracted to a temporary folder with documentation symlinks omitted.
