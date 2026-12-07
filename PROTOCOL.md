# Drift Desk: prospective exact synthetic audit

Frozen7December2026 after full CGESv2paper and relevant original implementation
reading. No evaluation cohort has been scored. No generation/model call is planned.

Question: does the conditional log-confidence difference displayed in AppendixJ
have the same sign as Theorem3.5's frequency-weighted drift, and how do finite
stopping outcomes differ when early stopping requires three rather than one call?
The theorem itself is not challenged; the authors already distinguish noisy
pseudo-scores from calibrated posteriors and discuss minimum samples.

Cohort:27authored iid binary response laws. True labelTappears with probability
p∈{1/4,1/2,3/4}; its confidence isct∈{3/5,3/4,9/10}; wrong labelWconfidence is
cw∈{11/20,7/10,17/20}. Both labels and OTHER are possible hypotheses. Enumerate
all256length8T/Wstreams for every law (6912weighted streams). These are not
LLM responses or estimates of any benchmark. Save probabilities exactly.

The fixed-support diagnostic uses Ktotal3, so ell(c)=log(2c/(1−c)). Compare
delta=ell(ct)−ell(cw) with mu=p*ell(ct)−(1−p)*ell(cw). Verify sign(mu) exactly
by rational powers after clearing p's denominator; floating log values are for
display only. Primary endpoint: number of27laws with delta>0but mu<=0. Also
report all sign combinations. No claim about general prevalence or novelty.

Baseline scoring follows Eq3/official semantics on observed concrete labels plus
OTHER: for each prefix, use the CURRENT number of concrete labels as the residual
denominator for EVERY historical observation, recompute products exactly, include
OTHER in normalization, exclude it from prediction and threshold max. Tie-break
concrete candidates by first observation, matching Python insertion order in the
source. The threshold condition is top>=gamma. A single sample has concrete score equalc.

Budget8, gamma∈{4/5,9/10,19/20}, minimum calls∈{1,3}. This gives162law/settings
cells and41472stream/settings outcomes. At budget exhaustion return a concrete
argmax even below gamma; do not mislabel it threshold-certified. Controls on the
same full8stream: fixed-budget confidence scoring and majority vote with first-seen
tie-breaking. Both controls are mandatory, not selected after outcomes.

Substantive extension: delay threshold eligibility until the third sample while
keeping all scoring/data/budget matched. Compare exact expected calls and exact
wrong-answer probability, threshold-stop probability, threshold-stop wrong mass,
and below-threshold budget-exhaustion probability. Report change for every cell,
including ties or harm; no expectation that minimum3universally helps. This is
an already-suggested robustness control, not a new algorithm or safety guarantee.

All probabilities/call expectations are exact rational sums over complete finite
streams, no Monte Carlo/seed/CI. Wrong-answer risk is with respect to the authored
distribution. In noisy settings gamma does not certify1−gamma risk. Source
empirical accuracy/call savings are not endpoints here.

Independent checker: separate count/odds closed-form scoring, exact rational
normalization, independent binomial/grouped path aggregation where possible,
all cohort/decision/probability/summary checks. Reject planted missing stream,
wrong mass and premature-stop changes. Replay must match saved bytes in the
same environment; no external-review/fresh-environment claim.

Stop after exactly the fixed enumeration, checker and deterministic replay. No
adaptive changes, tuned thresholds, model generation or new paid services. Save
first failures. App shows diagnostic-vs-drift, exact stopping comparisons, a saved
sequence's prefix ledger and export with hashes/source. Ground truth is known
only for these synthetic audit laws; this is not an online deployable oracle.
