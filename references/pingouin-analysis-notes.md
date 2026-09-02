# Pingouin Analysis Notes

Use these notes while generating or reviewing concrete analysis code.

## Efficient Defaults

- Inspect the data before asking about columns or shape.
- Record `pingouin.__version__` in analysis output when version differences matter.
- Use the installed function signature when uncertain.
- Prefer `pairwise_tests`; `pairwise_ttests` is deprecated.
- Use `alternative="two-sided"` unless a directional hypothesis was specified in advance.
- Keep raw result objects and round only copies used for display.

## Design Details That Change Results

- Use stable subject IDs and long data for repeated-measures functions.
- Check sphericity when relevant and report corrected repeated-measures results.
- Consider Welch ANOVA and Games-Howell for unequal variances in one-way independent designs.
- Apply an explicit multiplicity correction to a family of exploratory comparisons.
- Make missing-data handling explicit for regression and mediation; retain bootstrap count and seed.
- Select the ICC model from the design, not from whichever row looks strongest.
- State the Bayes-factor direction and prior scale.

## Scope

Pingouin is not the right engine for random-slope mixed models, SEM, multilevel mediation, count models, survival models, complex survey weights, or full factorial MANOVA. Recommend a suitable package and continue with a Pingouin subset only when it still answers a defensible part of the question.
