"""Check nonlinear AC power flow on two buses over two snapshots."""

import numpy as np
import pandas as pd
import pypsa


def main():
    n = pypsa.Network()
    snapshots = pd.Index(["light", "peak"], name="snapshot")
    n.set_snapshots(snapshots)
    n.add("Carrier", "AC")
    n.add("Bus", "source", v_nom=110, carrier="AC")
    n.add("Bus", "demand", v_nom=110, carrier="AC")
    n.add("Generator", "grid", bus="source", carrier="AC", control="Slack", p_nom=100)
    n.add("Line", "feeder", bus0="source", bus1="demand", r=2, x=8, s_nom=100)
    n.add("Load", "demand", bus="demand", p_set=[20, 40], q_set=[5, 10])

    result = n.pf()
    convergence = result["converged"]
    if (not convergence.index.equals(snapshots) or convergence.shape[1] != 1
            or not convergence.eq(True).fillna(False).to_numpy().all()):
        raise RuntimeError(f"AC power flow did not converge for every snapshot:\n{convergence}")

    voltage = n.buses_t.v_mag_pu.loc[snapshots, ["source", "demand"]]
    if not (np.isfinite(voltage.to_numpy()).all()
            and np.allclose(voltage["source"], 1.0, atol=1e-8, rtol=0.0)
            and 0 < voltage.at["peak", "demand"] < voltage.at["light", "demand"] < 1):
        raise RuntimeError(f"Unexpected per-unit voltage magnitudes:\n{voltage}")
    print(f"PyPSA {pypsa.__version__}: AC power flow converged for both snapshots")
    print(voltage.to_string(float_format=lambda value: f"{value:.9f}"))


if __name__ == "__main__":
    main()
