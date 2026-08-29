# Evidence-Guided Association Discovery

Use this reference only in `explore` mode. Its default goal is to identify stable association candidates that merit confirmatory research. It is not a significance-mining workflow. Stability means that an observed association has a meaningful magnitude, bounded uncertainty, multiplicity-aware support, and reasonable consistency under justified same-dataset sensitivity checks. It does not mean that the association is replicated, causal, or established as reliable in the target population.

## Exploration Loop

1. **Context:** State the substantive domain and why association discovery is useful.
2. **Scope:** Bound the variable domains, admissible pairs, dependency structure, covariates, subgroups, and exclusions.
3. **Primary family:** Compute the complete association family with appropriate estimators and multiplicity correction.
4. **Candidate screen:** Use magnitude, confidence intervals, effective sample size, and adjusted evidence to identify plausible candidates.
5. **Stability checks:** Apply only checks that target a credible threat to a candidate.
6. **Evidence matrix:** Classify candidates transparently across evidence dimensions and retain contradictory results.
7. **Next evidence:** Specify the independent sample or prespecified analysis needed for confirmation.

If the scope cannot be stated concretely, use `/pg-analyze` instead of scanning all columns.

## Candidate Evidence Dimensions

Assess dimensions separately; do not hide tradeoffs inside a single unexplained score.

| Dimension | Evidence to record |
| --- | --- |
| Magnitude | Effect estimate in domain units or a justified standardized scale, with a practical-importance threshold when available |
| Uncertainty | Confidence or bootstrap interval and effective sample size; flag intervals too wide to support a useful interpretation |
| Multiplicity | Adjusted p value or other family-aware evidence for the declared search family |
| Directional stability | Whether the direction persists under the specifically justified estimator or sensitivity analysis |
| Influence sensitivity | Whether a few influential observations materially drive the estimate |
| Missing-data sensitivity | Whether a justified alternative missing-data treatment materially changes the pattern |
| Context consistency | Whether the association is broadly consistent across prespecified meaningful groups or conditions, with adequate sample sizes |
| Internal resampling | Bootstrap distribution or, when sufficiently powered, a held-out internal check; never call this external replication |
| Measurement quality | Reliability information for multi-item or rater-based measures when available; do not treat high alpha as proof of validity |

Default candidate labels:

- `promising`: several relevant dimensions support the association and no material contradiction is present.
- `tentative`: some support exists, but uncertainty or an unavailable dimension prevents a stronger candidate claim.
- `unstable`: direction, magnitude, or inference changes materially under a justified check.
- `unsupported`: the declared search evidence does not support prioritizing the association.

These labels prioritize follow-up research; they are not truth labels.

## Primary Association Families

- Independent continuous variables: Pearson when linear assumptions are reasonable; Spearman or Kendall for a justified monotonic/ordinal target.
- Repeated observations: `rm_corr` for within-participant association when its design assumptions fit.
- Named covariate adjustment: `partial_corr` or semi-partial correlation when the adjusted estimand is scientifically meaningful.
- Bounded correlation search: `pairwise_corr` with an explicit family correction and complete saved output.
- Bounded categorical association search: `chi2_independence` with Cramer's V and an explicit correction across the declared family.
- Broader dependence: `distance_corr` only when nonlinear dependence is an explicit exploratory target, not as a routine add-on.
- Robust correlation: choose one estimator based on the credible contamination pattern; do not run every robust option by default.

Inspect the installed Pingouin version and actual result columns before extracting `n`, effect estimates, intervals, p values, adjusted p values, Bayes factors, or power.

## Targeted Stability Questions

| Stability question | Pingouin option | Evidence sought |
| --- | --- | --- |
| Is an association sensitive to influential observations? | `corr` with a justified robust estimator | Persistence or attenuation under robust estimation |
| Is there broader nonlinear dependence? | `distance_corr` | Dependence that ordinary linear correlation can miss |
| Does a repeated-observation relationship exist within participants? | `rm_corr` and `plot_rm_corr` | Within-participant rather than between-participant association |
| Does a focal association remain after named covariates? | `partial_corr` or semi-partial correlation | Adjusted association and possible confounding pattern |
| Is a categorical relationship practically meaningful? | `chi2_independence` with Cramer's V | Adjusted evidence and association magnitude for a declared categorical family |
| Is association being mistaken for agreement? | `plot_blandaltman` and design-appropriate agreement statistics | Bias, limits of agreement, and disagreement pattern |
| Is uncertainty sensitive to distributional assumptions? | `compute_bootci` with justified pairing, seed, and resample count | Resampling-based interval sensitivity |

These are targeted checks, not a checklist. Select only those tied to a credible threat or explicit exploratory objective.

Equivalence, Bayes factors, mediation, multivariate mean testing, circular statistics, relative predictor importance, and power sensitivity remain available elsewhere in Pingouin, but they are not default association-discovery steps. Use them only when the user defines an exploratory question that directly requires that estimand or evidence type.

## Anti-Stacking And Disclosure

- Every method must map to one exploratory question and one distinct evidence contribution.
- Do not run several similar estimators merely to collect outputs.
- Do not add Bayes factors, bootstrap intervals, or nonparametric tests as generic credibility badges.
- Define and correct genuine multiplicity families; do not combine unrelated diagnostics and estimands into one family.
- Preserve complete machine-readable results for the declared search scope.
- Do not rank candidates by p value alone. Consider magnitude, uncertainty, multiplicity, and relevant stability evidence.
- Do not split small samples merely to manufacture a confirmation set; prefer bootstrap uncertainty and recommend independent confirmation.
- Do not call a candidate `stable` solely because several estimators produce p values below the same threshold.
- Do not report only favorable results or disguise data-driven selection as a planned hypothesis.
- Do not treat concordant analyses on the same data as independent replications.
- Stop when the exploratory objective is answered or the available data cannot answer it.

## Reporting Contract

The exploratory report must state:

- the exploratory objective and bounded scope;
- which analyses were performed and why each had distinct evidence value;
- correction methods and method-specific settings;
- material positive, null, and contradictory results within scope;
- how findings affect the conventional interpretation, if one exists;
- the evidence dimensions and label for every prioritized candidate;
- which candidates are hypothesis-generating and what independent or prespecified confirmation they require.

## Default Artifacts

Save these when applicable:

- `outputs/tables/association_search.csv`: complete primary association family, including non-prioritized pairs.
- `outputs/tables/candidate_evidence.csv`: one row per prioritized candidate with each evidence dimension, label, contradictions, and unavailable checks.
- `outputs/tables/sensitivity_results.csv`: every targeted stability result actually used in candidate assessment.
- `outputs/figures/fig01_association_overview.png`: family-level overview when the search contains several associations.
- Focused candidate figures with observed data and uncertainty or fitted patterns, using numbered descriptive filenames.

Do not create empty placeholder tables. When a default artifact is inapplicable, explain why in `report/results.md`.

## Outside Pingouin

Do not approximate an unsupported exploratory question with a collection of Pingouin tests. Random-intercept or random-slope mixed models, generalized mixed models, SEM or latent-variable models, multilevel mediation, count models, survival analysis, complex survey inference, longitudinal growth models, and general factorial MANOVA require a suitable engine.
