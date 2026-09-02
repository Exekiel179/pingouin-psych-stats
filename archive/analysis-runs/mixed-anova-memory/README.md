# Mixed-design memory analysis

This reproducible `/pg-analyze` example uses the `mixed_anova` dataset distributed with Pingouin 0.5.5.

## Research question

Do memory scores vary by group, measurement time, or their interaction?

## Data

- Independent source: `pingouin.read_dataset("mixed_anova")`
- Upstream CSV: <https://raw.githubusercontent.com/raphaelvallat/pingouin/master/src/pingouin/datasets/mixed_anova.csv>
- Repository copy: `data/raw/mixed_anova.csv`
- Rows: 180 observations from 60 participants
- SHA-256: `f1690a5a2e644382d70377e8762278d0918906143b5538571cda3f465bb35bb1`

The repository copy is unchanged from the dataset distributed with Pingouin 0.5.5. It is included so the example remains runnable without a network request.

## Analysis

The primary analysis is a 2 x 3 mixed ANOVA with group as the between-participant factor, time as the within-participant factor, and participant as the repeated-measures identifier. The project also saves descriptive statistics, Holm-adjusted follow-up comparisons, effect sizes, a subject-level trajectory figure, and a standalone report.

## Run

macOS or Linux:

```bash
python3 src/analyze.py
```

Windows:

```powershell
py src/analyze.py
```

Use `python src/analyze.py` when Python Launcher is unavailable and Python is on `PATH`.

## Outputs

- Main result: `outputs/tables/mixed_anova.csv`
- Follow-up comparisons: `outputs/tables/pairwise_tests.csv`
- Descriptive statistics: `outputs/tables/descriptive_statistics.csv`
- Main figure: `outputs/figures/fig01_memory_trajectories.png`
- Standalone report: `report/results.md`
