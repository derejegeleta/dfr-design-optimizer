# Circular DPP pipeline (prototype)

A small, readable pipeline that links **digital product passport (DPP) data** to a
**circular end-of-use decision** for a pump:

    passport + use-phase data  ->  ML health model  ->  route decision  ->  passport updated
                                        (reuse / refurbish / remanufacture / recycle)

I built this as a learning prototype while preparing an application for the DTU Construct
PhD on data-driven circular manufacturing and digital product passports. It is not
validated work and does not use real product data.

![Policy comparison](outputs/policy_comparison.png)

## What it does

| Step | File | What happens |
|---|---|---|
| 1. Passport | `circular_dpp/passport.py` | A simplified DPP data model (bill of materials, use-phase record, end-of-use status) with validation and JSON export. |
| 2. Data | `circular_dpp/synth.py` | Simulates use-phase data for a fleet of pumps (hours, starts, temperature, vibration, cavitation, dry running, corrosion). |
| 3. ML | `circular_dpp/health_model.py` | Gradient-boosting models predict the health (0-1) of casing, impeller, bearings and motor, and estimate their own error spread. |
| 4. Carbon | `circular_dpp/lca.py` | Simplified embodied-carbon and avoided-carbon accounting per route. |
| 5. Decision | `circular_dpp/decision.py` | Turns predictions into the probability each route succeeds, then picks the route with the best expected value plus a carbon term. |

The decision step is where the uncertainty matters: a unit that probably qualifies for
refurbishment but might not is compared against a safer, lower-value route.

## Run it

    pip install -r requirements.txt
    python run_demo.py        # prints results, writes outputs/
    python -m pytest -q       # 5 tests

## Result on the synthetic fleet

Held-out units, with true (hidden) health deciding whether a route succeeds:

| Policy | Net value / unit (EUR) | CO2e avoided / unit (kg) |
|---|---|---|
| Recycle everything | 30 | 9 |
| Age rule (operating hours only) | 433 | 50 |
| Passport + ML model | 497 | 58 |
| Perfect information (upper bound) | 518 | 59 |

The model-based policy closes most of the gap between a simple age rule and perfect
information. **This only shows the pipeline works on data I generated myself.** The
degradation rules are invented, so the size of the gain says nothing about real pumps.

## Limitations

- **All data is synthetic**, and the health model is trained on rules I wrote, so good
  accuracy here is expected and proves little.
- **All prices, costs, thresholds and emission factors are placeholders.** This is not a
  life cycle assessment (no system boundary, no LCA database, no impact categories other
  than carbon).
- The passport schema is my own simplification, not the EU DPP standard.
- Components are treated independently; real degradation is correlated, and real teardown
  data would reveal more than sensor summaries do.
- No 3D geometry is used here.

## What I would do next with real data

- Replace `synth.py` with real operational and teardown data, and test whether the model
  transfers across product variants.
- Replace placeholder factors with LCA data and a defined functional unit.
- Align the schema with the emerging DPP data standards.
- Move from component thresholds to design decisions made earlier in the life cycle
  (see the companion repository, `dfr-design-optimizer`).
