# Projects and code: suggested additions for the DTU application

Replace or extend the "CODE REPOSITORIES" section of 04_Projects_and_Code. Entries marked
[CONFIRM] need your own check before submission. Nothing here should claim more than the code does.

## Code repositories

Profile: github.com/derejegeleta

**1. circular-dpp-pipeline** (Nov-Dec 2026, prototype)
github.com/derejegeleta/circular-dpp-pipeline
Python (pandas, scikit-learn). A small pipeline that stores use-phase data in a simplified digital product
passport, predicts the condition of pump components with gradient boosting, and picks the best end-of-use
route (reuse, refurbish, remanufacture or recycle) while allowing for prediction uncertainty.
It uses simulated data and placeholder cost and carbon factors, and I wrote it to learn this problem area
before applying; it is not validated work.
My contribution: sole author; designed the passport schema, the model, the decision rule and the tests.

**2. dfr-design-optimizer** (Nov-Dec 2026, prototype)
github.com/derejegeleta/dfr-design-optimizer
Python (SciPy MILP). A mixed-integer model that chooses design options for a pump (casing joint, impeller
fixing, serviceable bearings and seals, detachable motor) given the share of units expected to return for
remanufacturing, and traces the trade-off between upfront cost and life cycle carbon. The result is
checked against brute-force enumeration. Placeholder data throughout.
My contribution: sole author; formulated the model, implemented and tested it.

**3. G-MorphPipeLine** (earlier repository)
github.com/derejegeleta/G-MorphPipeLine
Python. A morphological pipeline for multi-core image enhancement and STL mesh generation from a public
CT dataset of a patella (MorphoSource). [CONFIRM: year, what the pipeline takes as input and outputs,
and what you wrote yourself.] This is my main hands-on work with three-dimensional data.

**4. Biogas supply-chain routing under uncertainty** (2022-2026)
[CONFIRM: only list a link if the repository is public and has a README. Otherwise keep "code on request".]
My contribution: formulated, implemented and solved the scenario-based stochastic MIP in Python.

## Before you submit

- The new repositories are new. Date them honestly (as above) and do not suggest they come from earlier work.
- Open each README on GitHub in a private window and check the plots display.
- G-MorphPipeLine currently has only a one-line README and a misspelled second file (RREADME.md).
  A reviewer who clicks the link will see that first, so fix it before sending.
