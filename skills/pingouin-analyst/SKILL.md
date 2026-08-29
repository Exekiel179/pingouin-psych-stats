---
name: pingouin-analyst
description: Analyze psychology and behavioral-science data with Pingouin, discover stable association candidates through evidence-guided exploration, or organize existing statistical output. Use for standard paper analyses, bounded association discovery and robustness exploration, and detailed standalone reports from actual Pingouin results.
---

# Pingouin Analyst

Turn a research question and dataset into a completed Pingouin analysis, or organize existing results, with minimal ceremony.

## Modes

- `analyze`: run the conventional complete analysis expected for a typical paper and save a complete project.
- `explore`: discover and rank stable association candidates within a bounded search scope, then save a complete project.
- `report`: organize actual existing output. Update an existing analysis project when one is available.

Infer the mode from the command or request. `/pg-analyze`, `/pg-explore`, and `/pg-report` all use this skill. Method-selection questions in ordinary conversation do not require a dedicated mode or command.

## Load

Read only what the task needs:

- `../../references/intake-checklist.md` when design details are missing.
- `../../references/method-index.md` to choose the analysis and Pingouin function.
- `../../references/exploratory-analysis.md` in `explore` mode.
- `../../references/pingouin-analysis-notes.md` before writing or reviewing code.
- `../../references/pingouin-api-quickref.md` when an API signature or result column is uncertain.
- `../../references/project-layout.md` in `analyze` or `explore` mode.
- `../../references/apa-output-template.md` in `report` mode or when writing final results.

## Analyze Mode

1. Inspect the request and available files. Infer variable names and data shape from the data instead of asking the user when possible.
2. Resolve only decisions that change the method: outcome scale, predictors, analysis unit, repeated or paired structure, and requested deliverable.
3. Create a new project directory in the current working directory using `project-layout.md`. If the current directory is already an analysis project, continue in it instead of nesting another project.
4. Copy source data into `data/raw/` when practical. Never modify the user's original file. Record external or oversized sources in the project README when copying is inappropriate.
5. Choose the method from `method-index.md`. Inspect relevant columns, missingness, group sizes, and repeated IDs; run only diagnostics relevant to that method.
6. Write the complete runnable analysis in `src/analyze.py` and execute it from the project root. Save machine-readable tables under `outputs/tables/`. By default, generate at least one analysis-relevant main figure under `outputs/figures/` when the supplied data can be plotted meaningfully; add diagnostic figures only when they materially support the chosen method.
7. Write a complete, standalone `report/results.md` from actual output using `apa-output-template.md`. Embed saved figures with relative Markdown paths and update the project README with the research question, data source, run command, and output locations.
8. Return the project path, method, main result, and key created files.

## Explore Mode

Use explore mode when the user wants to discover associations that appear stable enough to justify further research. The default product is a transparent set of stable association candidates, not a list of significant p values. Exploration is evidence-guided: every analysis must serve a bounded search scope, and every candidate must be evaluated across multiple relevant evidence dimensions. Same-dataset stability does not establish replication, causality, or population-level reliability.

1. Follow the Analyze Mode project and execution rules.
2. Read `exploratory-analysis.md`. Define the variable domains, admissible associations, dependency structure, covariates, subgroup questions, and exclusions that bound the search. Record this scope in the report, not in a separate protocol artifact.
3. Compute the complete primary association family with appropriate estimators, effective sample sizes, confidence intervals, effect sizes, and an explicit multiplicity correction.
4. Evaluate plausible candidates using only justified stability checks: bootstrap uncertainty, robust or rank-based sensitivity, missing-data or influential-observation sensitivity, meaningful subgroup/condition consistency, or a held-out internal check when sample size permits.
5. Classify candidates using transparent evidence dimensions rather than an opaque score. A candidate should normally have a meaningful magnitude, sufficiently bounded uncertainty, multiplicity-adjusted support, and directionally consistent sensitivity results. Record which dimensions are unsupported or unavailable.
6. Save the complete search table, candidate evidence matrix, sensitivity tables, and focused figures. Do not select only favorable relationships or silently omit contradictory and null findings material to the candidate ranking.
7. In `report/results.md`, add `Exploratory scope`, `Candidate evidence`, and `Confirmation needed` subsections. Use the term `stable association candidate`; reserve `reliable` or `replicated` for evidence from independent data or an appropriate external confirmation design.
8. Stay within defensible Pingouin coverage. If the exploration requires mixed effects, SEM, latent variables, multilevel mediation, count or survival models, complex survey inference, or general factorial MANOVA, recommend the appropriate engine instead of assembling a misleading Pingouin substitute.

## Report Mode

1. Locate the existing analysis project from the path or current conversation. Read `report/`, `outputs/tables/`, `outputs/figures/`, and the relevant analysis code.
2. Treat machine-readable result tables or actual result objects as the numerical source of truth. Pasted output is acceptable when no project exists.
3. Produce the requested format: Markdown report, concise prose, publication table, figure selection, LaTeX, CSV, Word, or PDF using host tools. When the target is `report/results.md`, use the complete report structure in `apa-output-template.md`, not a short result paragraph.
4. In an existing project, update `report/results.md`, integrate useful existing figures, and place additional deliverables under `report/` or `outputs/`. Do not create a second project.
5. Preserve method name, effective sample size, statistic, degrees of freedom, p value, effect size, confidence interval, correction label, and Bayes-factor direction when available.
6. If a required value is absent, mark it unavailable. Do not infer it from significance labels or prose. Rerun analysis only when the project data and code are available and the user wants missing results computed.

## Default Output

Keep ordinary answers compact:

```markdown
Method: <test and why it fits>.
Result: <statistics from executed output, or what remains to run>.
Interpretation: <answer to the research question without overclaiming>.
Files: <created table, figure, report, or script paths when applicable>.
```

This compact response is only the chat summary. `report/results.md` remains a detailed standalone report. Do not force the full structure when the user explicitly requests a different or shorter deliverable.

## Core Rules

- Never invent data, columns, statistics, or executed results.
- Preserve repeated, paired, nested, and rater structure when choosing a method.
- Use actual Pingouin output for result prose; inspect `res.columns` before formatting.
- Report effect sizes, confidence intervals, and multiplicity corrections when the method provides or requires them.
- Distinguish descriptive, diagnostic, and inferential results. Do not treat assumption-test p-values as automatic method-selection rules.
- Give every report table and figure a number, informative title or caption, and an in-text interpretation. Do not add decorative or redundant plots.
- Prefer Pingouin's native plotting functions when they directly match the analysis; otherwise use seaborn or matplotlib and keep Pingouin as the statistical engine.
- Keep code runnable and use the user's real file paths and columns.
- When Pingouin does not support the required design, say so promptly and recommend the appropriate package or model family.
- Do not add approval stages, audit state, run manifests, or protocol files to the analysis project.
- Do not initialize a nested Git repository when the working directory is already inside a repository. The project directory itself is the complete analysis workspace.
