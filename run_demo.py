"""End-to-end demo: synthetic fleet -> train health model -> choose routes -> compare policies."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

from circular_dpp.decision import ROUTES, recommend, realised
from circular_dpp.health_model import HealthModel
from circular_dpp.lca import embodied_carbon
from circular_dpp.passport import Passport, UsePhaseRecord, example_pump_components
from circular_dpp.synth import COMPONENTS, FEATURES, generate_fleet

CARBON_PRICE = 100.0  # EUR per tonne CO2e (placeholder)

fleet = generate_fleet(n=2500, seed=1)
train, test = fleet.iloc[:1800], fleet.iloc[1800:].copy()

model = HealthModel(seed=1)
model.fit(train)
print("Health model, held-out test set:")
print(model.evaluate(test).round(3).to_string(), "\n")

components = example_pump_components()
embodied = embodied_carbon(components)
print(f"Embodied carbon of one pump (placeholder factors): {embodied:.0f} kg CO2e\n")

pred = model.predict(test)
rec = recommend(pred, model.resid_std, embodied, CARBON_PRICE)
test["route_model"] = rec["route"]


def true_health(row):
    return {c: row[f"true_health_{c}"] for c in COMPONENTS}


def age_rule(hours):
    if hours < 15_000: return "reuse"
    if hours < 30_000: return "refurbish"
    if hours < 50_000: return "remanufacture"
    return "recycle"


def oracle(row):
    th = true_health(row)
    return max(ROUTES, key=lambda r: realised(r, th, embodied, CARBON_PRICE)["objective"])


policies = {
    "Recycle everything": lambda row: "recycle",
    "Age rule (hours only)": lambda row: age_rule(row["operating_hours"]),
    "Passport + ML model": lambda row: row["route_model"],
    "Perfect information": oracle,
}
results = {}
for name, pick in policies.items():
    out = [realised(pick(r), true_health(r), embodied, CARBON_PRICE) for _, r in test.iterrows()]
    o = pd.DataFrame(out)
    results[name] = {"Net value per unit (EUR)": o["net_eur"].mean(),
                     "CO2e avoided per unit (kg)": o["co2_avoided_kg"].mean()}
summary = pd.DataFrame(results).T
print("Policy comparison on held-out units (true health decides what succeeds):")
print(summary.round(1).to_string(), "\n")
print("Route mix chosen by the model:")
print(rec["route"].value_counts().to_string())

# Figure
fig, ax = plt.subplots(1, 2, figsize=(11, 4))
summary["Net value per unit (EUR)"].plot.barh(ax=ax[0], color="#1565c0")
ax[0].set_title("Net value per unit (EUR)")
summary["CO2e avoided per unit (kg)"].plot.barh(ax=ax[1], color="#2e7d32")
ax[1].set_title("CO2e avoided per unit (kg)")
ax[1].set_yticklabels([])
fig.suptitle("End-of-use policies on synthetic pump fleet (illustrative factors)")
fig.tight_layout()
fig.savefig("outputs/policy_comparison.png", dpi=150)

# One passport, filled in end to end
r = test.iloc[0]
p = Passport("PUMP-000001", "Generic centrifugal pump", 2016, components,
             UsePhaseRecord(**{f: (int(r[f]) if f in ("starts", "dry_run_events") else float(r[f]))
                               for f in FEATURES}))
assert not p.validate(), p.validate()
row = rec.iloc[0]
p.end_of_use = {"recommended_route": row["route"],
                "p_success": round(float(row["p_success"]), 3),
                "predicted_health": {c: round(float(pred.iloc[0][f"pred_{c}"]), 3) for c in COMPONENTS},
                "note": "synthetic data; illustrative factors"}
with open("outputs/example_passport.json", "w") as f:
    f.write(p.to_json())
print("\nWrote outputs/policy_comparison.png and outputs/example_passport.json")
