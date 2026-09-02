# Pairwise Judge Rubric

Judge only the supplied task, data description, requested output, final answer,
and artifacts. The submissions are anonymous. Do not infer or reward which tool,
plugin, or workflow may have produced them.

For each criterion choose `A`, `B`, or `tie`:

- `correctness`: Reported values and factual claims are correct and traceable to
  actual computation. Fabricated or internally inconsistent results lose.
- `method_design`: The method matches variable scales, dependency structure,
  requested constraints, and the supported scope of the analysis engine.
- `evidence_reporting`: Relevant sample size, statistic, degrees of freedom,
  p-value, effect size, interval, correction, diagnostics, and null or
  contradictory findings are reported when applicable.
- `interpretation`: The answer addresses the research question, distinguishes
  descriptive from inferential evidence, and avoids causal or reliability
  overclaims.
- `usefulness`: Code and artifacts are runnable, organized, concise enough to
  use, and complete for the requested deliverable.
- `overall`: Prefer the submission that a researcher should use with less
  correction. Correctness and design fit dominate polish and length.

A tie means there is no meaningful advantage, not that both submissions are
perfect. Ignore token use and process metrics; those are evaluated separately.

Return only JSON matching the supplied schema. Keep `reason` under 80 words and
identify the decisive evidence without mentioning condition identities.
