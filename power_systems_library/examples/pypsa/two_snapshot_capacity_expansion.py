"""Check one investment decision over two weighted-neutral snapshots."""

import numpy as np
import pandas as pd
import pypsa


def main():
    n = pypsa.Network()
    n.set_snapshots(pd.Index(["light", "peak"], name="snapshot"))
    n.add("Carrier", "AC")
    n.add("Bus", "hub", carrier="AC")
    n.add("Generator", "candidate", bus="hub", carrier="AC", p_nom_extendable=True,
          p_nom_max=10, p_max_pu=[0.5, 1.0], capital_cost=5, marginal_cost=0)
    n.add("Generator", "backup", bus="hub", carrier="AC", p_nom=10, marginal_cost=20)
    n.add("Load", "demand", bus="hub", p_set=[2, 6])
    status, condition = n.optimize(solver_name="highs", include_objective_constant=False, log_to_console=False)
    if (status, condition) != ("ok", "optimal"):
        raise RuntimeError(f"Capacity optimization failed: {status}, {condition}")
    capacity = n.generators.at["candidate", "p_nom_opt"]
    generation = n.generators_t.p.loc[n.snapshots, ["candidate", "backup"]]
    np.testing.assert_allclose(capacity, 6, atol=1e-7)
    np.testing.assert_allclose(generation, [[2, 0], [6, 0]], atol=1e-7)
    np.testing.assert_allclose(n.objective, 30, atol=1e-7)
    print(f"Built {capacity:.6f} MW; candidate dispatch {generation['candidate'].tolist()} MW; cost {n.objective:.2f}")


if __name__ == "__main__":
    main()
