"""Exercise every applicable ncm-io/1 obligation for the Power Systems P2/P3 catalogs."""

import argparse
from dataclasses import asdict, dataclass
import hashlib
from importlib.metadata import version
import importlib.util
import json
import math
from numbers import Integral, Real
import os
from pathlib import Path
import platform as host
import sys


PINS = {
    "pandapower": {"pandapower": "3.5.6", "pandas": "2.3.3"},
    "pypsa": {"pypsa": "1.4.0", "pandas": "3.1.2", "highspy": "1.16.1"},
}
CATALOGS = {"pandapower": "pandapower_p2", "pypsa": "pypsa_p3"}
MISSING = object()
NAN = float("nan")


@dataclass
class Fixture:
    inputs: dict
    outputs: dict
    accepted: dict


def classify(value):
    if value is MISSING:
        return "missing"
    if value is None:
        return "none"
    if isinstance(value, Real) and math.isnan(value):
        return "nan"
    if getattr(value, "empty", False):
        return "empty"
    if type(value).__name__ == "pandapowerNet" and value.bus.empty:
        return "empty"
    if type(value).__name__ == "Network" and value.buses.empty:
        return "empty"
    if hasattr(value, "number_of_nodes") and value.number_of_nodes() == 0:
        return "empty"
    if isinstance(value, (str, set, tuple, list, dict)) and len(value) == 0:
        return "empty"
    if hasattr(value, "isna"):
        missing = value.isna()
        if hasattr(missing, "to_numpy"):
            missing = missing.to_numpy()
        if missing.any():
            return "nan"
    return None


def require_edge(value, allowed):
    """Apply the narrow study boundary before a native call or result consumption."""
    edge = classify(value)
    if edge is not None and edge not in allowed:
        raise ValueError(f"{edge} violates the study boundary")
    return value


def numeric(value):
    return isinstance(value, Real) and not isinstance(value, bool) and math.isfinite(value)


def integer(value):
    return isinstance(value, Integral) and not isinstance(value, bool)


def check_type(port, value):
    import pandas as pd
    from pandas.api.types import is_bool_dtype, is_float_dtype, is_integer_dtype, is_numeric_dtype

    declared = port["type"]
    if declared in {"finite real number", "real number or NaN"}:
        return numeric(value)
    if declared.startswith(("integer ", "positive integer")):
        return integer(value) and (not declared.startswith("positive") or value > 0)
    if declared.startswith("str"):
        return isinstance(value, str)
    if declared.startswith("bool"):
        return type(value) is bool
    if declared == "NoneType":
        return value is None
    if declared.startswith("tuple"):
        return isinstance(value, tuple) and all(isinstance(item, str) for item in value)
    if declared.startswith("set of"):
        return isinstance(value, set) and all(integer(item) for item in value)
    if declared.startswith("NetworkX"):
        import networkx as nx
        return isinstance(value, nx.Graph) and all(integer(item) for item in value.nodes)
    if declared in {"pandapowerNet", "pypsa.Network"}:
        return type(value).__name__ == declared.rsplit(".", 1)[-1]
    if "pandas.Index" in declared:
        return isinstance(value, pd.Index) and value.is_unique
    if "pandas.Series" in declared:
        return isinstance(value, pd.Series) and is_numeric_dtype(value.dtype)
    if "pandas.DataFrame" in declared and isinstance(value, pd.DataFrame):
        dtype_check = {
            "pandas.DataFrame of bool": is_bool_dtype,
            "pandas.DataFrame of integer iteration counts": is_integer_dtype,
            "pandas.DataFrame of real mismatch values": is_float_dtype,
            "numeric pandas.DataFrame": is_numeric_dtype,
        }[declared]
        return all(dtype_check(dtype) for dtype in value.dtypes)
    return False


def check_shape(port, value):
    shape = port["shape"]
    if shape.startswith("scalar"):
        return not hasattr(value, "__len__") or isinstance(value, str)
    if shape.startswith(("one-dimensional", "one label per")):
        return getattr(value, "ndim", 1) == 1 and len(value) > 0
    if shape.startswith("two entries"):
        return len(value) == 2
    if shape.startswith("network with labeled"):
        return value.bus.ndim == 2 and value.res_bus.ndim == 2
    if shape.startswith("graph with"):
        return len(value.nodes) > 0
    if shape.startswith(("network whose", "network with configured", "configured snapshots")):
        return len(value.snapshots) > 0
    if shape.startswith("network with matching"):
        return len(value.buses) > 0 and len(value.snapshots) > 0
    if shape.startswith(("snapshot", "one entry per", "one weight per")):
        expected_ndim = 2 if shape.startswith("snapshot") else 1
        return value.ndim == expected_ndim and all(value.shape)
    return False


def invalid_case(scenario, value):
    if scenario == "empty":
        if type(value).__name__ == "pandapowerNet":
            import pandapower as pp
            return pp.create_empty_network()
        if type(value).__name__ == "Network":
            return type(value)()
        if hasattr(value, "iloc"):
            return value.iloc[:0]
        if hasattr(value, "is_unique"):
            return value[:0]
        if hasattr(value, "nodes"):
            return type(value)()
        return "" if isinstance(value, str) else []
    if scenario == "nan" and hasattr(value, "isna"):
        if hasattr(value, "iloc"):
            return value.astype(float) * NAN
        return type(value)([NAN])
    return {"missing": MISSING, "none": None, "nan": NAN}[scenario]


def check_port(port, value, units, accepted):
    allowed = set(accepted)
    assert check_type(port, value), (port["name"], "type", type(value))
    assert units == port["units"], (port["name"], "units", units)
    passed = {"type", "units"} if units not in ("unitless", "not_applicable") else {"type"}
    if port["shape"] != "not_applicable":
        assert check_shape(port, value), (port["name"], "shape", port["shape"])
        passed.add("shape")
    edge = classify(value)
    if edge is not None:
        require_edge(value, allowed)
    for scenario, rule in port["handling"].items():
        policy = rule["policy"]
        if policy == "not_applicable":
            assert scenario not in allowed, (port["name"], scenario)
            continue
        specimen = invalid_case(scenario, value)
        assert classify(specimen) == scenario, (port["name"], scenario, type(specimen))
        if policy == "accept":
            assert scenario in accepted, (port["name"], scenario, "missing native probe")
            require_edge(specimen, allowed)
            assert accepted[scenario](), (port["name"], scenario, "native probe failed")
        else:
            assert policy == "reject" and scenario not in allowed
            try:
                require_edge(specimen, allowed)
            except ValueError:
                pass
            else:
                raise AssertionError((port["name"], scenario, "expected boundary rejection"))
        passed.add(scenario)
    return passed


def unitless(values):
    return {name: (value, "unitless") for name, value in values.items()}


def pp_fixtures():
    from copy import deepcopy
    import pandas as pd
    import pandapower as pp
    from pandapower.topology import create_nxgraph, unsupplied_buses

    assert pp.create_empty_network().name == ""
    plain = pp.create_empty_network(add_stdtypes=False)
    default = pp.create_empty_network()
    net = pp.create_empty_network(name="study", f_hz=60.0, sn_mva=10.0, add_stdtypes=True)
    assert (net.name, net.f_hz, net.sn_mva) == ("study", 60.0, 10.0)
    empty_net = deepcopy(net)
    source = pp.create_bus(net, 20.0, name="source", index=10)
    demand = pp.create_bus(net, 20.0, name=None, index=None)
    assert source == 10 and demand != source and net.bus.at[source, "vn_kv"] == 20.0
    automatic = pp.create_bus(empty_net, 20.0)
    blank = pp.create_bus(empty_net, 20.0, name="")
    assert empty_net.bus.at[blank, "name"] == ""
    build_net = pp.create_empty_network()
    ref = pp.create_ext_grid(net, source)
    branch = pp.create_line_from_parameters(net, source, demand, 1.5, 0.2, 0.4, 0.1, 0.4)
    load = pp.create_load(net, demand, 1.0, sn_mva=NAN)
    assert (net.ext_grid.at[ref, "vm_pu"], net.ext_grid.at[ref, "va_degree"]) == (1.0, 0.0)
    branch_units = {
        "length_km": (1.5, "km"), "r_ohm_per_km": (0.2, "ohm/km"), "x_ohm_per_km": (0.4, "ohm/km"),
        "c_nf_per_km": (0.1, "nF/km"), "max_i_ka": (0.4, "kA"),
    }
    for field, (expected, _) in branch_units.items():
        assert net.line.at[branch, field] == expected, field
    assert (net.load.at[load, "p_mw"], net.load.at[load, "q_mvar"]) == (1.0, 0.0)
    assert math.isnan(net.load.at[load, "sn_mva"])
    assert (net.ext_grid.at[ref, "bus"], net.line.at[branch, "from_bus"], net.line.at[branch, "to_bus"], net.load.at[load, "bus"]) == (source, source, demand, demand)
    omitted_load_net = deepcopy(net)
    omitted = pp.create_load(omitted_load_net, demand, 1.0, index=None)
    assert math.isnan(omitted_load_net.load.at[omitted, "sn_mva"])
    rated = pp.create_load(omitted_load_net, demand, 1.0, sn_mva=2.0)
    assert omitted_load_net.load.at[rated, "sn_mva"] == 2.0
    empty_voltage = net.res_bus["vm_pu"].copy()
    returned = pp.runpp(net, numba=False)
    assert returned is None and net.converged is True
    defaults_solve = deepcopy(net)
    assert pp.runpp(defaults_solve) is None and defaults_solve.converged
    voltage = net.res_bus["vm_pu"].copy()
    assert voltage.index.equals(net.bus.index)
    assert math.isclose(voltage.loc[source], 1.0) and 0.99 < voltage.loc[demand] < 1.0
    connected = unsupplied_buses(net)
    island = pp.create_bus(net, 20.0, index=30)
    pp.runpp(net, algorithm="nr", check_connectivity=True, numba=False)
    graph = create_nxgraph(net)
    unsupported = unsupplied_buses(net, mg=graph, slacks={source}, respect_switches=True)
    assert connected == set() and unsupported == {30}
    assert unsupplied_buses(net, mg=None, slacks=None) == {30}
    assert math.isnan(net.res_bus.at[island, "vm_pu"])
    switched = deepcopy(net)
    switch = pp.create_switch(switched, source, branch, et="l", closed=False)
    assert switched.switch.loc[switch, ["bus", "element", "et", "closed"]].tolist() == [source, branch, "l", False]
    assert demand in unsupplied_buses(switched, respect_switches=True)
    assert demand not in unsupplied_buses(switched, respect_switches=False)
    default_switch = pp.create_switch(switched, demand, branch, et="l")

    def fixture(inputs, outputs, accepted=None):
        return Fixture(inputs, outputs, accepted or {})

    def auto_index(api, kwargs, counter):
        return {
            "missing": lambda: integer(counter),
            "none": lambda: integer(api(**kwargs, index=None)),
        }

    return {
        "pp.create_switch": fixture(unitless({
            "net": switched, "bus": source, "element": branch, "et": "l", "closed": False,
        }), unitless({"return": switch}), {
            "inputs.closed": {"missing": lambda: bool(switched.switch.at[default_switch, "closed"])},
        }),
        "pp.create_empty_network": fixture({
            **unitless({"name": "study", "add_stdtypes": True}),
            "f_hz": (net.f_hz, "Hz"), "sn_mva": (net.sn_mva, "MVA"),
        }, unitless({"return": build_net}), {
            "inputs.f_hz": {"missing": lambda: default.f_hz == 50.0},
            "inputs.sn_mva": {"missing": lambda: default.sn_mva == 1.0},
            "inputs.name": {"missing": lambda: default.name == "", "empty": lambda: pp.create_empty_network(name="").name == ""},
            "inputs.add_stdtypes": {"missing": lambda: bool(default.std_types["line"]) and not plain.std_types["line"]},
            "outputs.return": {"empty": lambda: build_net.bus.empty},
        }),
        "pp.create_bus": fixture({
            **unitless({"net": net, "index": source, "name": "source"}), "vn_kv": (20.0, "kV"),
        }, unitless({"return": source}), {
            "inputs.net": {"empty": lambda: integer(pp.create_bus(pp.create_empty_network(), 20.0))},
            "inputs.index": {"missing": lambda: integer(automatic), "none": lambda: integer(demand)},
            "inputs.name": {"missing": lambda: pd.isna(empty_net.bus.at[automatic, "name"]),
                            "empty": lambda: empty_net.bus.at[blank, "name"] == "",
                            "none": lambda: pd.isna(net.bus.at[demand, "name"])},
        }),
        "pp.create_ext_grid": fixture({
            **unitless({"net": net, "bus": source, "index": ref}), "vm_pu": (1.0, "p.u."), "va_degree": (0.0, "degrees"),
        }, unitless({"return": ref}), {
            "inputs.index": auto_index(pp.create_ext_grid, {"net": deepcopy(net), "bus": source}, ref),
            "inputs.vm_pu": {"missing": lambda: net.ext_grid.at[ref, "vm_pu"] == 1.0},
            "inputs.va_degree": {"missing": lambda: net.ext_grid.at[ref, "va_degree"] == 0.0},
        }),
        "pp.create_line_from_parameters": fixture({
            **unitless({"net": net, "from_bus": source, "to_bus": demand, "index": branch}), **branch_units,
        }, unitless({"return": branch}), {"inputs.index": auto_index(
            pp.create_line_from_parameters, {"net": deepcopy(net), "from_bus": source, "to_bus": demand,
                                             **{key: pair[0] for key, pair in branch_units.items()}}, branch)}),
        "pp.create_load": fixture({
            **unitless({"net": net, "bus": demand, "index": load}),
            "p_mw": (1.0, "MW (positive demand)"), "q_mvar": (0.0, "MVAr"), "sn_mva": (2.0, "MVA"),
        }, unitless({"return": load}), {
            "inputs.q_mvar": {"missing": lambda: net.load.at[load, "q_mvar"] == 0.0},
            "inputs.sn_mva": {"missing": lambda: math.isnan(omitted_load_net.load.at[omitted, "sn_mva"]),
                              "nan": lambda: math.isnan(net.load.at[load, "sn_mva"])},
            "inputs.index": auto_index(pp.create_load, {"net": deepcopy(net), "bus": demand, "p_mw": 1.0}, load),
        }),
        "pp.runpp": fixture(unitless({"net": net, "algorithm": "nr", "check_connectivity": True, "numba": False}),
            {"return": (returned, "not_applicable"), "net.converged": (net.converged, "unitless")}, {
                "inputs.algorithm": {"missing": lambda: defaults_solve.converged},
                "inputs.check_connectivity": {"missing": lambda: defaults_solve.converged},
                "inputs.numba": {"missing": lambda: defaults_solve.converged},
                "outputs.return": {"none": lambda: returned is None},
        }),
        "pp.unsupplied_buses": fixture(unitless({"net": net, "mg": graph, "slacks": {source}, "respect_switches": True}),
            unitless({"return": unsupported}), {
                "inputs.mg": {"missing": lambda: unsupplied_buses(net) == {island},
                              "none": lambda: unsupplied_buses(net, mg=None) == {island}},
                "inputs.slacks": {"missing": lambda: unsupplied_buses(net) == {island},
                                  "none": lambda: unsupplied_buses(net, slacks=None) == {island}},
                "inputs.respect_switches": {"missing": lambda: unsupplied_buses(net) == {island}},
                "outputs.return": {"empty": lambda: connected == set()},
        }),
        "pp.result.bus.vm": fixture(unitless({"net": net}), {"vm_pu": (voltage, "p.u.")}, {
            "inputs.net": {"empty": lambda: build_net.res_bus.empty},
            "outputs.vm_pu": {"empty": lambda: empty_voltage.empty, "nan": lambda: math.isnan(net.res_bus.at[island, "vm_pu"])},
        }),
    }


def pypsa_fixtures():
    import pandas as pd
    import pypsa

    def case():
        net = pypsa.Network()
        snapshots = pd.Index(["early", "late"])
        returned = net.set_snapshots(snapshots)
        assert returned is None and net.snapshots.tolist() == ["early", "late"]
        net.add("Carrier", "AC")
        net.add("Bus", "source", v_nom=20.0, carrier="AC")
        net.add("Bus", "demand", v_nom=20.0, carrier="AC")
        net.add("Line", "branch", bus0="source", bus1="demand", r=0.2, x=0.4, s_nom=10.0)
        net.add("Generator", "supply", bus="source", control="Slack", p_nom=10.0, marginal_cost=20.0)
        net.add("Load", "load", bus="demand", p_set=[1.0, 2.0])
        return net, snapshots, returned

    net, snapshots, returned = case()
    added = pypsa.Network()
    names = added.add("Bus", "annex", return_names=True, v_nom=33.0)
    assert names.tolist() == ["annex"] and added.buses.at["annex", "v_nom"] == 33.0
    assert added.add("Bus", "default-return", v_nom=20.0) is None
    linear, _, _ = case()
    lpf_return = linear.lpf(snapshots=snapshots[-1:], skip_pre=False)
    assert lpf_return is None and math.isclose(linear.lines_t.p0.at["late", "branch"], 2.0)
    full_linear, _, _ = case()
    assert full_linear.lpf() is None
    assert full_linear.lines_t.p0.index.equals(full_linear.snapshots)
    assert full_linear.lines_t.p0["branch"].tolist() == [1.0, 2.0]
    defaults = net.snapshot_weightings.objective.copy()
    assert defaults.index.equals(net.snapshots) and defaults.tolist() == [1, 1]
    pf = net.pf(snapshots=snapshots, x_tol=1e-6)
    for field in ("converged", "n_iter", "error"):
        frame = pf[field]
        assert frame.shape == (2, 1) and frame.index.equals(net.snapshots), field
        assert frame.columns.tolist() == net.sub_networks.index.tolist()
    assert pf["converged"].to_numpy().all()
    assert (pf["n_iter"].to_numpy() >= 0).all()
    assert (abs(pf["error"].to_numpy()) <= 1e-6).all()
    volts = net.buses_t.v_mag_pu.copy()
    assert volts.index.equals(net.snapshots)
    assert volts.columns.tolist() == ["source", "demand"]
    assert (volts["source"] == 1.0).all() and all(0.99 < v < 1.0 for v in volts["demand"])
    subset = net.pf(snapshots=pd.Index(["late"]))["converged"]
    assert subset.index.tolist() == ["late"] and subset.to_numpy().all()

    opt, _, _ = case()
    # This type conversion must preserve snapshot labels and fractional weights.
    opt.snapshot_weightings["objective"] = pd.Series([1.5, 2.0], index=opt.snapshots)
    weights = opt.snapshot_weightings.objective
    assert weights.index.equals(opt.snapshots) and weights.tolist() == [1.5, 2.0]
    status = opt.optimize(snapshots=opt.snapshots, solver_name="highs", threads=1,
                          log_to_console=False, include_objective_constant=False)
    assert status == ("ok", "optimal")
    p = opt.generators_t.p
    assert p.index.equals(opt.snapshots) and p.columns.tolist() == ["supply"]
    assert p["supply"].tolist() == [1.0, 2.0] and math.isclose(opt.objective, 110.0)

    def defaults_pf(**kwargs):
        results = net.pf(**kwargs)
        return results["converged"].index.equals(net.snapshots) and results["converged"].to_numpy().all()

    def defaults_opt(**kwargs):
        model, _, _ = case()
        result = model.optimize(log_to_console=False, include_objective_constant=False, **kwargs)
        return result == ("ok", "optimal") and model.generators_t.p.index.equals(model.snapshots)

    return {
        "pypsa.network.add": Fixture({
            **unitless({"network": added, "class_name": "Bus", "name": "annex", "return_names": True}),
            "v_nom": (33.0, "kV"),
        }, unitless({"return": names}), {
            "inputs.network": {"empty": lambda: pypsa.Network().add("Bus", "first", return_names=True, v_nom=10.0).tolist() == ["first"]},
        }),
        "pypsa.network.lpf": Fixture(unitless({
            "network": linear, "snapshots": snapshots[-1:], "skip_pre": False,
        }), {"return": (lpf_return, "not_applicable"), "lines_t.p0": (full_linear.lines_t.p0, "MW")}, {
            "inputs.snapshots": {
                "missing": lambda: full_linear.lines_t.p0["branch"].tolist() == [1.0, 2.0],
                "none": lambda: full_linear.lpf(snapshots=None) is None and full_linear.lines_t.p0["branch"].tolist() == [1.0, 2.0],
            },
            "inputs.skip_pre": {"missing": lambda: full_linear.lines_t.p0["branch"].tolist() == [1.0, 2.0]},
            "outputs.return": {"none": lambda: lpf_return is None},
        }),
        "pypsa.network.pf": Fixture({
            **unitless({"network": net, "snapshots": snapshots}), "x_tol": (1e-6, "p.u. mismatch tolerance"),
        }, {
            **unitless({"converged": pf["converged"], "n_iter": pf["n_iter"]}), "error": (pf["error"], "p.u. mismatch"),
        }, {
            "inputs.snapshots": {"missing": defaults_pf, "none": lambda: defaults_pf(snapshots=None)},
            "inputs.x_tol": {"missing": defaults_pf},
        }),
        "pypsa.network.optimize": Fixture(unitless({
            "network": opt, "snapshots": snapshots, "solver_name": "highs", "threads": 1,
        }), unitless({"return": status}), {
            "inputs.snapshots": {"missing": lambda: defaults_opt(threads=1),
                                 "none": lambda: defaults_opt(snapshots=None, threads=1)},
            "inputs.solver_name": {"missing": lambda: defaults_opt(threads=1)},
            "inputs.threads": {"missing": lambda: defaults_opt(solver_name="highs")},
        }),
        "pypsa.network.set_snapshots": Fixture(unitless({"network": net, "snapshots": snapshots}), {
            "return": (returned, "not_applicable"), "network.snapshots": (net.snapshots, "unitless"),
        }, {"outputs.return": {"none": lambda: returned is None}}),
        "pypsa.snapshot_weightings.objective": Fixture(unitless({"network": opt}), {
            "objective": (weights, "objective multiplier"),
        }, {}),
        "pypsa.buses_t.v_mag_pu": Fixture(unitless({"network": net}), {"v_mag_pu": (volts, "p.u.")}, {}),
        "pypsa.generators_t.p": Fixture(unitless({"network": opt}), {
            "p": (p, "MW (positive for generation in this workflow)"),
        }, {}),
    }


def run_contracts(package, contracts):
    actual = {key: version(key) for key in PINS[package]}
    assert actual == PINS[package], (actual, PINS[package])
    fixtures = pp_fixtures() if package == "pandapower" else pypsa_fixtures()
    assert set(contracts) == set(fixtures)
    checked = {}
    for key, contract in contracts.items():
        fixture = fixtures[key]
        seen = {("interface", "normal")}
        for direction in ("inputs", "outputs"):
            values = getattr(fixture, direction)
            ports = contract[direction]
            assert set(values) == {port["name"] for port in ports}, (key, direction)
            for port in ports:
                name = port["name"]
                target = f"{direction}.{name}"
                value, units = values[name]
                try:
                    scenarios = check_port(port, value, units, fixture.accepted.get(target, {}))
                except AssertionError as exc:
                    raise AssertionError(f"{key} {target}: {exc}") from exc
                seen.update((target, scenario) for scenario in scenarios)
        declared = {(check["target"], check["scenario"]) for check in contract["verification"]["checks"]}
        assert seen == declared, (key, "missing", sorted(declared - seen), "extra", sorted(seen - declared))
        checked[key] = [f"{target}.{scenario}" for target, scenario in sorted(seen)]
    return checked


def load_contracts(package, catalog_root):
    path = catalog_root / f"{CATALOGS[package]}.json"
    rows = json.loads(path.read_text(encoding="utf-8-sig"))["records"]
    return {row["id"]: row["io_contract"] for row in rows if "io_contract" in row}


def digest_contracts(contracts):
    data = {}
    for key, contract in contracts.items():
        data[key] = dict(contract)
        data[key]["verification"] = {
            "checks": sorted((check["target"], check["scenario"]) for check in contract["verification"]["checks"]),
        }
    return hashlib.sha256(json.dumps(data, sort_keys=True).encode()).hexdigest()


def check_ncm(verifier_path, package, contracts):
    # This verifier module is standalone and has no model or torch dependency.
    spec = importlib.util.spec_from_file_location("ncm_cpu_verifier", verifier_path)
    verifier = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = verifier
    spec.loader.exec_module(verifier)
    source = Path(__file__).read_text(encoding="utf-8")
    setup = f"contracts = json.loads({json.dumps(contracts, ensure_ascii=True)!r})"
    command = f"checks = run_contracts({package!r}, contracts)"
    os.environ["NCM_BWRAP_TOOLCHAIN"] = package
    verified = verifier.verify_python_candidate(source, [setup, command], timeout_sec=90)
    if not (verified.ast_valid and verified.tests_passed):
        raise ValueError(f"NCM rejected the valid package checks: {verified.error}")
    key = "pp.result.bus.vm" if package == "pandapower" else "pypsa.generators_t.p"
    bad_output = "vm_pu" if package == "pandapower" else "p"
    # Exercise a real I/O check as the negative control by corrupting the output unit.
    wrong = f"contracts[{key!r}]['outputs'][0]['units'] = 'incorrect unit'"
    rejected = verifier.verify_python_candidate(source, [setup, wrong, command], timeout_sec=90)
    if not (rejected.ast_valid and not rejected.tests_passed and rejected.error
            and "AssertionError" in rejected.error and f"outputs.{bad_output}" in rejected.error):
        raise ValueError(f"NCM failed the wrong-unit control: {rejected}")
    return {"positive": asdict(verified), "wrong_unit_control": asdict(rejected)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--platform", choices=tuple(PINS), required=True)
    parser.add_argument("--catalog-root", type=Path, default=Path(__file__).resolve().parents[1] / "references")
    parser.add_argument("--ncm-verifier", type=Path, help="Optional NCM development verifier source file")
    parser.add_argument("--bubblewrap", action="store_true", help="Run the NCM checks through WSL Bubblewrap")
    parser.add_argument("--receipt", type=Path, help="Write the full machine-readable list of passing checks")
    args = parser.parse_args()
    if args.bubblewrap and not args.ncm_verifier:
        parser.error("--bubblewrap requires --ncm-verifier")
    if not __debug__:
        parser.error("Run this verifier without Python optimization")
    package = args.platform
    contracts = load_contracts(package, args.catalog_root)
    checks = run_contracts(package, contracts)
    receipt = {
        "package": package, "runtime": host.platform(), "python": host.python_version(),
        "versions": PINS[package], "contracts_sha256": digest_contracts(contracts),
        "suite_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(), "checks": checks,
    }
    if args.ncm_verifier:
        os.environ["NCM_BWRAP_VERIFY"] = "1" if args.bubblewrap else "0"
        sys.path.insert(0, str(args.ncm_verifier.resolve().parents[2]))
        receipt["bubblewrap" if args.bubblewrap else "windows_verifier"] = check_ncm(args.ncm_verifier, package, contracts)
        receipt["verifier_sha256"] = hashlib.sha256(args.ncm_verifier.read_bytes()).hexdigest()
        if args.bubblewrap:
            import benchmarks.wsl_sandboxed_evalplus as wrapper
            receipt["bubblewrap_wrapper_sha256"] = hashlib.sha256(Path(wrapper.__file__).read_bytes()).hexdigest()
            containment = wrapper.run_containment_self_test(toolchain=package)
            assert containment["all_boundaries_enforced"] and containment["isolated_package_env"]
            assert containment["package_env_readonly"], containment
            receipt["bubblewrap_containment"] = containment
    if args.receipt:
        args.receipt.write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8", newline="\n")
    print(f"{package}: {len(checks)} contracts, {sum(map(len, checks.values()))} obligations passed")
    if args.ncm_verifier:
        print(f"{'Bubblewrap' if args.bubblewrap else 'Windows'}: valid suite accepted, wrong output unit rejected")


if __name__ == "__main__":
    main()
