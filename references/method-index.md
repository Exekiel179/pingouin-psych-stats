# Pingouin Method Index

Choose the method directly. There are no method-specific skills. In `analyze` mode, prefer the conventional complete analysis normally expected in a paper. Do not introduce a specialized method solely because Pingouin exposes it. In `explore` mode, use this design map together with `exploratory-analysis.md`.

## Conventional Paper Analyses

| Design or question | Pingouin functions |
| --- | --- |
| Inspect missingness, distribution, variance, sphericity, or outliers | pandas plus `normality`, `homoscedasticity`, `sphericity`, `madmedianrule` |
| One-sample, two independent groups, or paired scores | `ttest` with the correct `paired` and `correction` values |
| Several pairwise comparisons | `pairwise_tests`; use `pairwise_gameshowell` after Welch ANOVA when appropriate |
| One-way or factorial between-subject comparison | `anova`; use `welch_anova` for a one-way unequal-variance design |
| Repeated or mixed factorial comparison | `rm_anova`, `mixed_anova`; requires a stable subject ID |
| Group comparison with a continuous covariate | `ancova` |
| Ordinary continuous or ordinal association | `corr` with `pearson`, `spearman`, or `kendall` |
| Several ordinary correlations | `pairwise_corr` with an explicit multiplicity correction |
| Linear or binary-outcome prediction | `linear_regression`, `logistic_regression` |
| Rank-based independent or repeated comparison | `mwu`, `wilcoxon`, `kruskal`, `friedman`, `cochran` |
| Independent categorical association or paired binary change | `chi2_independence`, `chi2_mcnemar` |
| Internal consistency for a conventional scale check | `cronbach_alpha` |
| Sample size, power, or detectable effect | `power_ttest`, `power_ttest2n`, `power_anova`, `power_rm_anova`, `power_corr`, `power_chi2` |

## Route To Explore Mode When Requested

Use `exploratory-analysis.md` when the user explicitly wants to discover and prioritize stable association candidates or explore their robustness, boundary conditions, and alternative explanations. The default search centers on bounded correlation families, repeated-measures or partial associations, and justified stability checks. Other exploratory methods are used only when tied to the stated objective.

Do not automatically redirect a clear conventional request to `/pg-explore`. Infer exploratory intent from language such as “探索”, “寻找稳定关联”, “还有什么模式”, “稳健性”, “替代解释”, “异质性”, “边界条件”, or an explicitly requested exploratory method.

The exploratory catalog is not a prohibition list for `analyze` mode. If the study design itself requires a specialized method to avoid an invalid analysis, use the correct method in `/pg-analyze` and explain why. `/pg-explore` is distinguished by bounded, explicitly exploratory searching, not by withholding correct methods from ordinary analysis.

## Minimum Design Information

- Identify the outcome scale, predictors, analysis unit, and dependency structure.
- Repeated and paired designs need a subject ID or aligned pairs.
- Reliability needs item columns or target/rater/rating columns.
- Planning needs an effect-size assumption, alpha, and target power.
- When the method requires mixed effects, SEM, counts, survival, or complex survey weights, use another package instead of forcing a Pingouin function.

## Decisions That Matter

- Preserve paired, repeated, nested, item, and rater structure. Ordinary independent tests are invalid when observations are dependent.
- Use two-sided tests unless a directional hypothesis was specified before analysis.
- For exploratory comparison families, apply and report an explicit multiplicity correction.
- Treat assumption checks as diagnostics. Do not switch methods mechanically from one normality p value.
- Select the ICC row from the rating design before inspecting which estimate is largest.
- State the Bayes-factor direction and prior scale.
- Pingouin's multivariate support is Hotelling-style mean-vector testing, not general factorial MANOVA.
