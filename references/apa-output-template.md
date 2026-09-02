# Standard Analysis Report

Use this file after the analysis code has run. `report/results.md` is a detailed, standalone analysis report by default. Adapt the language and statistical notation to the user's requested standard, but retain the substantive sections below whenever the underlying information is available.

## Required Report Structure

```markdown
# <Analysis title>

## Summary
<In one short paragraph: data and method, primary numerical finding, effect magnitude and uncertainty, and the direct answer to the research question.>

## 1. Research question
<Question, hypothesis, outcome, predictors/conditions, and unit of analysis.>

## 2. Data and analytic sample
<Source, rows/participants, exclusions, missingness, effective n by analysis, and relevant group/time counts.>

## 3. Variables and preprocessing
<Operational definitions, coding, transformations, derived variables, and missing-data handling. State "not provided" where necessary.>

## 4. Statistical methods
<Chosen method, why it fits the design, sidedness, alpha, effect size and CI, follow-up/correction method, software and Pingouin version.>

### Exploratory scope (`explore` mode only)
<Association-discovery objective; bounded variable domains and admissible pairs; dependency structure; covariates, groups, exclusions, estimators, multiplicity family, and stability checks.>

## 5. Results

### 5.1 Descriptive statistics
<Narrative plus a numbered table containing n and suitable location/dispersion summaries.>

### 5.2 Diagnostics and assumptions
<Only checks relevant to the method, interpreted in context. Include corrective choices.>

### 5.3 Primary analysis
<Numbered result table followed by complete statistical sentences and direct interpretation.>

### 5.4 Follow-up or sensitivity analyses
<Corrected comparisons, robust/non-parametric checks, or "not applicable".>

### 5.5 Candidate evidence (`explore` mode only)
<Evidence matrix for prioritized associations: magnitude, uncertainty, multiplicity, relevant stability checks, candidate label, contradictions, and unavailable dimensions.>

## 6. Figures
<Embed each relevant figure, give it a numbered caption, and explain the pattern without using the plot as a substitute for inference.>

## 7. Conclusion
<Direct answer to the research question, magnitude and uncertainty, and limits on causal or population claims.>

<In explore mode, call prioritized findings stable association candidates, distinguish them from confirmed results, and state what requires independent data or a prespecified analysis.>

## 8. Limitations
<Data, design, measurement, model, missing-data, multiplicity, and generalizability limitations that actually apply.>

## 9. Reproducibility
<Data path, analysis command, code path, table/figure locations, package versions, and random seed when used.>
```

Omit a subsection only when it is genuinely inapplicable. When information is required for interpretation but unavailable, retain the subsection and state exactly what is missing. Never turn unknown information into an assumed fact.

Before delivery, remove all template placeholders and drafting instructions. A completed report must contain actual values or an explicit `not available` / `not applicable` statement, must open every embedded figure path successfully, and must agree numerically with the saved source tables.

## Tables And Figures

- Number tables and figures in order of first mention and refer to each one in the prose.
- Give tables informative titles, define abbreviations in notes, and state what correction or confidence level was used.
- Keep full-precision source tables in `outputs/tables/`; round only the Markdown presentation.
- Embed figures from `outputs/figures/` using relative paths from the report.
- A main figure should expose the observed data or estimated pattern. Prefer distributions plus observations for independent groups, paired trajectories for paired data, mean-and-interval interaction plots for repeated/factorial designs, scatterplots with fitted relationships for correlation/regression, and counts/proportions for categorical outcomes.
- Use a diagnostic figure only when it helps evaluate a method assumption or model issue. Label it as diagnostic and do not present it as evidence for the substantive hypothesis.
- Use Pingouin native plots when appropriate: `qqplot`, `plot_paired`, `plot_rm_corr`, `plot_blandaltman`, and `plot_circmean`. Use seaborn/matplotlib for general plots. Check the installed Pingouin version because the available plot functions can change.

## Statistical Result Block

```markdown
**Analysis.** <test name> was used to test <hypothesis>. <Design and variables>. Missing data were handled by <method>.

**Assumption checks.** <normality / homogeneity / sphericity / independence summary>. <Correction or robust alternative if needed>.

**Result.** <APA sentence with statistic, df, p, effect size, CI>.

**Interpretation.** The result suggests <plain-language finding>. This does not by itself establish <causal/clinical/generalization claim> unless the study design supports it.
```

## Formatting Rules

- Use italic statistical symbols in Markdown: `*t*`, `*F*`, `*r*`, `*p*`, `M`, `SD`.
- Round most statistics to 2 decimals and p-values to 3 decimals.
- Write `p < .001` instead of `p = .000`.
- Include exact `p` where possible.
- Include effect size: Cohen's d, Hedges g, partial eta squared, odds ratio, r, R-squared, alpha, or ICC as appropriate.
- Include confidence intervals when Pingouin returns them.
- If output is Chinese, keep statistical symbols in English and translate interpretation only.

## Chinese Style

```markdown
**分析方法。** 采用 <test name> 检验 <hypothesis>。因变量为 <dv>，自变量为 <iv>。

**结果。** 结果显示，<condition/group> 在 <dv> 上 <direction>，*t*(df) = value, p = value, Cohen's d = value, 95% CI [low, high]。

**解释。** 这说明 <plain-language interpretation>。需要注意，该结果只能支持 <statistical claim>，不能单独证明 <unsupported claim>。
```

## Statistical Table Content

Use compact Markdown tables for user-facing summaries. Put machine-readable full output in a fenced code block only when needed.

Recommended columns:

- Mean tests: comparison, statistic, df, p, adjusted p, effect size, CI, BF10, power.
- ANOVA: source, df, F, p, corrected p, partial eta squared, sphericity note.
- Correlation: variables, n, r, CI, p, BF10, power.
- Regression: predictor, coefficient, SE, statistic, p, CI, model R-squared.
- Reliability: scale or rater model, estimate, CI, F or p if available.
