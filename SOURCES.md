# Sources and provenance

Ehsan Aghazadeh, Ahmad Ghasemi, Hedyeh Beyhaghi, Hossein Pishro-Nik. CGES:
Confidence-Guided Early Stopping for Efficient and Accurate Self-Consistency.
arXiv:2511.02603v2, 9 June 2026.
https://arxiv.org/abs/2511.02603v2

All 19 pages read through EOF, including appendices A–M, proofs, assumptions,
limitations, references and disclosure. Figures 1–7 and tables 1–5 inspected.
The paper is a preprint; no later journal acceptance is established here.

Official implementation: https://github.com/EhsanAghazadeh/cges
Inspected commit 0ee41c1e9127c2b68ec946c14c1b90c9a9bfd2e4 on 7 December 2026.
Read scoring kernel, evaluator/threshold loop, README and relevant utility and
calibration analysis. No response/confidence pool was established in the tracked
tree. The benchmark question files are not generated-response evidence.

The published rule multiplies confidence/residual likelihoods and normalizes
over candidate hypotheses. In the inspected implementation, K counts concrete
groups; its residual divisor K equals the paper's total-support-size minus one.
OTHER remains in normalization and is excluded from prediction and stopping.
No denominator defect is alleged.

The source theorem's weighted drift and Appendix J's conditional diagnostic are
different quantities. Our binary finite-law audit makes that difference explicit;
it does not establish that the authors' reported benchmark results are incorrect.

No upstream reuse license file was established. The paper uses arXiv's
nonexclusive distribution license. Upstream code, benchmark text, full paper and
figures are excluded from this public release. The mathematical reimplementation,
synthetic input laws, application and saved results are original to this project.

Current appointment verified on both official sources, 7 December 2026:
https://www.cics.umass.edu/about/directory/hedyeh-beyhaghi
https://hedyehbeyhaghi.github.io/
No MS availability or university endorsement is implied.
