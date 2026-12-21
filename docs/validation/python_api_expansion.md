# Python API inventory and Grid contracts

The builder follows the AltDSS source catalog pattern. It reads the official
versioned documentation inventory and the exact tagged release source.
It matches documented names to AST definitions and uses pinned installed
packages to resolve exports and method aliases. Each resolved symbol has
an implementation link. Installed matches also carry a byte comparison
against the tagged source file, with line endings normalized.

| Package | Indexed symbols | Callable symbols | Tagged source resolved | Installed source byte matches |
| --- | ---: | ---: | ---: | ---: |
| pandapower 3.5.6 | 403 | 361 | 403 | 402 |
| PyPSA 1.4.0 | 681 | 415 | 662 | 652 |

All 776 documented callable entries resolve to a tagged definition. The
pandapower CIM converter entry was matched in source without a local
runtime export. PyPSA has 19 unresolved class or attribute entries.
Documentation anchor conflicts remain visible in the catalog. The
inventory is bounded by the published versioned catalogs and explicitly
linked public calls documented on pages outside the exported inventory.
An index entry records documentation and implementation evidence. A
separate curated record records whether behavior was verified.

The curated Grid records include exact signatures, import paths, call
patterns, result access, units, and usage notes. Tests cover the specific
I/O profiles in the records. They do not imply runtime coverage for
every option or every indexed API. For example, the added `Network.add`
contract covers adding one bus with `return_names=True`.

| Package | Scoped contracts | Executable obligations |
| --- | ---: | ---: |
| pandapower | 9 | 297 |
| PyPSA | 8 | 188 |

The Windows CPU and WSL Bubblewrap checks passed, including the
wrong-unit rejection controls. The new contracts cover line switches and
topology, singleton PyPSA bus creation, and labeled linear power flow.
[pandapower receipt](pandapower-api-expansion-receipt.json) and
[PyPSA receipt](pypsa-api-expansion-receipt.json) bind the exact suite and
contract digests to the evidence.

To rebuild each inventory, download the pinned official `objects.inv`
and a GitHub source ZIP at the commit in the builder. Use that package's
separate locked Python installation and pass the inventory, source ZIP,
and output explicitly.

```powershell
python -B power_systems_library/tools/build_python_api_catalog.py --package PACKAGE --inventory PATH --source-archive ZIP --out PATH
python -B power_systems_library/tools/search_catalogs.py 'pypsa.Network.add' --exact --detail
```

The generated JSON has no dependency on external data at lookup time.
The supported Grid contracts use the existing CPU verifier entry point.

- [pandapower 3.5.6 documentation](https://pandapower.readthedocs.io/en/v3.5.6/)
- [PyPSA 1.4.0 API reference](https://docs.pypsa.org/v1.4.0/api/networks/network/)
- [AltDSS builder pattern](https://github.com/KupipiKuki/OpenDSS_AltDSS_Coding_Assist/blob/main/opendss_altdss_library/tools/build_altdss_api_catalog.py)
