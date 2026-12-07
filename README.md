# Drift Desk

Inspect confidence diagnostics, frequency-weighted drift and exact finite-budget
stopping outcomes in an authored binary response model. Based on CGES by Ehsan
Aghazadeh, Ahmad Ghasemi, Hedyeh Beyhaghi and Hossein Pishro-Nik, arXiv v2 (2026).

The source theorem requires a frequency-weighted log-score drift. Appendix J
displays a conditional mean difference as an empirical diagnostic. These quantities
can have different signs. This project audits that distinction; it does not
contradict the theorem or reproduce the paper's original model experiments.

## Saved result

Enumerating 27 authored iid laws gives 6,912 weighted length-eight streams and
41,472 stream/settings outcomes. Five laws have a positive conditional score gap
but negative weighted drift. Comparing minimum three versus minimum one sample
at three fixed thresholds gives 17 lower-error settings, 20 higher-error settings
and 44 ties. The delay is an already-suggested robustness control, not a new method.

All probabilities and call expectations are exact rational sums over the complete
finite cohort. Displayed decimals are rounded. No Monte Carlo confidence interval,
real-world error-rate estimate or model-performance reproduction is claimed.

The app opens an actual saved response law, compares two stopping rules with
fixed-budget confidence scoring and majority vote, and exports exact outcomes.
The sequence view uses saved stopping decisions and clearly labelled approximate
browser calculations for prefix scores. Unobserved candidates remain unobserved.

## Reproduce

Python 3.12 or later, standard library only. No dependencies, model or GPU.

```sh
python3 check.py
python3 run.py
python3 check.py
python3 build.py
python3 -m http.server 8000 --directory website
```

The first check validates the supplied frozen census. A new `run.py` execution
deterministically regenerates it and creates a local `analysis/run.json` record.
The original same-environment replay was byte-identical. `check.py` independently
uses count/odds identities, rational threshold comparisons and binomial checks of
both full-budget controls; it also rejects three planted corruptions.

PROTOCOL.md and inputs.json specify the frozen cohort and tie-breaking. The
prospective seal was made before outcomes. Full saved results are in
results/study.json. Its whole-file hash includes the trailing newline and differs
from the hash of inputs.json. No fresh-environment or external-review claim.

## Limits

These deliberately noisy confidence signals do not satisfy the paper's ideal
calibration assumptions. High pseudo-scores do not certify correctness here.
The theorem is asymptotic; our budget is eight calls. The candidate set grows
with observed labels plus OTHER, whose mass is included but whose hypothesis is
excluded from prediction/stopping. Ground truth is known only for these authored
laws; the diagnostic is not a deployable online oracle. See SOURCES.md and QUALITY.md.
