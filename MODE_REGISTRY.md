# Pingouin Analyst Surface

This file is the source of truth for public commands and skill loading.

## Public Commands

| Command | Skill | Purpose |
| --- | --- | --- |
| `/pg-analyze` | `pingouin-analyst` | Inspect data, choose a method, run the analysis, and organize results |
| `/pg-explore` | `pingouin-analyst` (`explore`) | Discover and prioritize stable association candidates |
| `/pg-report` | `pingouin-analyst` (`report`) | Format existing results as prose, tables, figures, or documents |

`/pg-analyze` is the default entry for conventional analyses used in typical papers. `/pg-explore` uses the same project layout for bounded, evidence-guided association discovery. Method-selection questions can be asked directly in conversation.

## Skill Surface

The plugin contains one skill: `pingouin-analyst`. Statistical methods live in reference files and are loaded as needed.

## Loading

1. Load `pingouin-analyst` and infer analyze, explore, or report mode from the command.
2. Use `references/method-index.md` to choose the method directly.
3. Load `references/exploratory-analysis.md` only for exploratory work; load project, API, and reporting references only as needed.
4. Keep benchmark fixtures outside ordinary user analysis context.
