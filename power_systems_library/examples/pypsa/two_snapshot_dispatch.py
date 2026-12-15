"""Check fixed-capacity economic dispatch and a weighted objective."""

from math import isclose

import numpy as np
import pandas as pd
import pypsa


def main():
    n = pypsa.Network()
    snapshots = pd.Index(["light", "peak"], name="snapshot")
    n.set_snapshots(snapshots)
    n.snapshot_weightings["objective"] = pd.Series([1.0, 3.0], index=snapshots)
    n.add("Carrier", "AC")
    n.add("Bus", "market", carrier="AC")
    n.add("Generator", "cheap", bus="market", carrier="AC", p_nom=40, marginal_cost=10)
    n.add("Generator", "peaker", bus="market", carrier="AC", p_nom=50, marginal_cost=30)
    n.add("Load", "demand", bus="market", p_set=[30, 60])

    status, condition = n.optimize(solver_name="highs", log_to_console=False)
    if (status, condition) != ("ok", "optimal"):
        raise RuntimeError(f"Dispatch solve returned {status=}, {condition=}")

    dispatch = n.generators_t.p.loc[snapshots, ["cheap", "peaker"]]
    if not np.allclose(dispatch.to_numpy(), [[30, 0], [40, 20]], atol=1e-7, rtol=0.0):
        raise RuntimeError(f"Unexpected generation dispatch in MW:\n{dispatch}")
    expected_cost = 30 * 10 + 3 * (40 * 10 + 20 * 30)
    if not isclose(n.objective, expected_cost, abs_tol=1e-6, rel_tol=0.0):
        raise RuntimeError(f"Expected weighted cost {expected_cost}, got {n.objective}")
    print(f"PyPSA {pypsa.__version__}: HiGHS status={status}, condition={condition}")
    print(dispatch.to_string())
    print(f"Weighted objective: {n.objective:.2f}")


if __name__ == "__main__":
    main()
