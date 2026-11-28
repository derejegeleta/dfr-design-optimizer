# Design-for-remanufacturing optimizer (prototype)

A small mixed-integer programme that chooses **design options for a pump** (how the casing is
joined, how the impeller is fixed, whether bearings and seals are serviceable, whether the
motor detaches) so that the product is cheaper and lower-carbon over its life cycle, given
how likely it is to come back for remanufacturing.

I built it as a learning prototype while preparing an application for the DTU Construct PhD on
data-driven circular manufacturing. All numbers are illustrative placeholders, not product data.

![Cost vs carbon trade-off](outputs/pareto_front.png)

## The question it answers

Modular, easy-to-disassemble designs cost more to make but recover far more value at end of use.
Whether that pays off depends on how many units actually return. For each return rate `r`, the
model finds the best combination of options.

For one design `x` (one option per decision):

    upfront cost = sum of option costs
    net cost     = upfront + r * (disassembly labour - value of recovered parts)
    net CO2e     = sum embodied_CO2e * (1 - r * recovery_share)

The solver (`scipy.optimize.milp`) picks one option per decision to minimise net cost or net
carbon, with optional caps on upfront cost and disassembly time. The tests check the MILP result
against brute-force enumeration of all 48 designs.

## Run it

    pip install -r requirements.txt
    python run_demo.py        # prints results, writes outputs/
    python -m pytest -q       # 4 tests

## What the demo shows (illustrative data)

**1. The best design changes step by step as the return rate rises.** With no returns the cheapest
conventional design wins. As `r` grows, the optimiser adopts modular options one at a time:

| Return rate | Cost-optimal design adds... |
|---|---|
| 0.00 | none (snap-fit casing, press-fit impeller, sealed bearings, integral seal and motor) |
| 0.11 | threaded impeller nut |
| 0.17 | detachable motor |
| 0.20 | serviceable bearing housing |
| 0.44 | bolted casing |
| 0.52 | cartridge shaft seal |

**2. Upfront cost and life cycle carbon pull in different directions.** At `r = 0.6` the frontier
above runs from the cheapest design (347 EUR upfront, about 77 kg CO2e) to the lowest-carbon
design (427 EUR, about 51 kg). There is a knee near 377 EUR where adding the detachable motor
removes most of the carbon. In this toy model, at `r = 0.6` the lowest-net-cost design is also
the lowest-carbon one, so the conflict is between *upfront* cost and life cycle outcomes, which
is the incentive problem an OEM faces.

## Limitations

- All cost, carbon, disassembly-time and recovery figures are invented placeholders.
- The return rate is a single parameter, and uncertain in reality. A real model would treat it,
  and component condition, as uncertain (see the companion repository `circular-dpp-pipeline`).
- Only 5 decisions and 11 options, so brute force would also work. The MILP form is there to
  show a formulation that scales to many more decisions and constraints.
- Recovery share is a fixed number per option. In practice it depends on product condition,
  geometry and the remanufacturing process.
- No 3D geometry, no assembly sequence, and no multi-life-cycle effects.

## Possible next steps

- Treat return rate and condition as random (scenario-based stochastic programme, as in my
  biogas routing work).
- Derive disassembly time from an assembly graph or CAD model instead of fixed numbers.
- Add more objectives (service life, performance) and compare solution methods.
