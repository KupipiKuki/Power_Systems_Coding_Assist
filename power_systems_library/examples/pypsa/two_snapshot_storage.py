"""Check a one-hour charge/discharge cycle and storage energy balance."""

import numpy as np
import pandas as pd
import pypsa


def main():
    n = pypsa.Network()
    n.set_snapshots(pd.Index(["charge", "peak"], name="snapshot"))
    n.add("Carrier", "AC")
    n.add("Bus", "hub", carrier="AC")
    n.add("Generator", "cheap", bus="hub", carrier="AC", p_nom=4, p_max_pu=[1, 0], marginal_cost=10)
    n.add("Generator", "peaker", bus="hub", carrier="AC", p_nom=10, marginal_cost=50)
    n.add("StorageUnit", "battery", bus="hub", carrier="AC", p_nom=4, max_hours=1,
          efficiency_store=1, efficiency_dispatch=1, standing_loss=0,
          state_of_charge_initial=0, cyclic_state_of_charge=False)
    n.add("Load", "demand", bus="hub", p_set=[0, 6])
    status, condition = n.optimize(solver_name="highs", include_objective_constant=False, log_to_console=False)
    if (status, condition) != ("ok", "optimal"):
        raise RuntimeError(f"Storage optimization failed: {status}, {condition}")
    battery = n.storage_units_t.p["battery"]
    soc = n.storage_units_t.state_of_charge["battery"]
    peaker = n.generators_t.p["peaker"]
    np.testing.assert_allclose(battery, [-4, 4], atol=1e-7)
    np.testing.assert_allclose(soc, [4, 0], atol=1e-7)
    np.testing.assert_allclose(peaker, [0, 2], atol=1e-7)
    np.testing.assert_allclose(n.objective, 140, atol=1e-7)
    print(f"Storage net MW {battery.tolist()}; state of charge MWh {soc.tolist()}; cost {n.objective:.2f}")


if __name__ == "__main__":
    main()
