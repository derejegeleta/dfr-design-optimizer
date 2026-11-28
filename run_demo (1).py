"""Demo: how the best design changes with the return rate, and the cost-vs-carbon trade-off."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from dfr.model import load_options, evaluate, describe
from dfr.optimize import solve

df = load_options()

# 1. Cost-optimal design as the return rate r rises
print("Cost-optimal design by return rate r (share of units that come back):\n")
rows = []
for r in [0.0, 0.2, 0.4, 0.6, 0.8, 1.0]:
    d = solve(df, r, "net_cost")
    e = evaluate(df, d, r)
    rows.append({"r": r, **e, "design": describe(df, d)})
    print(f"r={r:.1f}  upfront {e['upfront_cost_eur']:.0f} EUR  net cost {e['net_cost_eur']:.0f} EUR  "
          f"net CO2e {e['net_co2e_kg']:.0f} kg\n       {describe(df, d)}")
pd.DataFrame(rows).to_csv("outputs/design_by_return_rate.csv", index=False)

# 2. Trade-off between upfront cost and net carbon at r = 0.6 (epsilon-constraint on upfront cost)
r = 0.6
lo = df.groupby("decision")["upfront_cost_eur"].min().sum()          # cheapest possible design
hi = evaluate(df, solve(df, r, "net_co2e"), r)["upfront_cost_eur"]    # upfront cost of the lowest-carbon design
pts = []
for budget in np.linspace(lo, hi, 40):
    d = solve(df, r, "net_co2e", max_upfront=budget)
    if d:
        e = evaluate(df, d, r)
        pts.append((e["upfront_cost_eur"], e["net_co2e_kg"], e["net_cost_eur"], describe(df, d)))
front = pd.DataFrame(pts, columns=["upfront_cost_eur", "net_co2e_kg", "net_cost_eur", "design"]).drop_duplicates("design")
front.to_csv("outputs/pareto_front.csv", index=False)
print(f"\nCost-vs-carbon frontier at r={r}: {len(front)} distinct designs")
print(front[["upfront_cost_eur", "net_co2e_kg", "net_cost_eur"]].round(1).to_string(index=False))

fig, ax = plt.subplots(figsize=(6.5, 4.5))
ax.plot(front["upfront_cost_eur"], front["net_co2e_kg"], "o-", color="#2e7d32")
ax.set_xlabel("Upfront manufacturing cost per pump (EUR)")
ax.set_ylabel("Net life cycle CO2e per pump (kg)")
ax.set_title(f"Design trade-off at return rate {r} (illustrative data)")
ax.grid(alpha=0.3)
fig.tight_layout()
fig.savefig("outputs/pareto_front.png", dpi=150)
