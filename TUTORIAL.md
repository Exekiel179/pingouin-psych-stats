# Pingouin Analyst Tutorial

## 1. Install

```bash
python3 -m pip install pingouin pandas numpy
```

Claude Code:

```text
/plugin marketplace add Exekiel179/pingouin-psych-stats
/plugin install pingouin-analyst@pingouin-analyst
```

Codex or another skill-aware agent can load this repository and discover `skills/` through the plugin manifest.

When upgrading an existing installation, refresh the plugin from the same configured marketplace and start a new agent thread before testing the new commands.

## 2. Run an Analysis

Use `/pg-analyze` and include the data path, research question, key variables, and desired output when known.

```text
/pg-analyze
数据在 data/anxiety.csv。score 是焦虑得分，time 有 pre/post，id 是被试编号。
比较前后变化，给我描述统计、配对检验、效应量、中文结果和一张图。
```

The agent will inspect the file, confirm the paired structure, create a complete analysis project under the current working directory, run `src/analyze.py`, and save source tables, an informative main figure, and a complete standalone `report/results.md`. The report documents the data, method, descriptive and inferential results, uncertainty, figure interpretation, limitations, and reproducibility. It asks only when a missing detail changes the method.

## 3. Run an Exploratory Analysis

```text
/pg-explore
在压力、睡眠和情绪变量中寻找稳定关联候选。
限定变量和关联范围，综合效应量、区间、多重校正与稳健性结果，并输出候选证据矩阵。
```

Explore mode is evidence-guided association discovery. It evaluates a bounded association family using magnitude, uncertainty, multiplicity-adjusted evidence, and justified stability checks, while preserving null and contradictory results. It produces transparent candidate labels for follow-up research. Same-dataset stability is not replication, so the report states what requires independent data or a prespecified confirmation. `/pg-analyze` remains the right choice for ordinary complete analyses.

## 4. Format Existing Results

```text
/pg-report
把刚才的 ANOVA 与 Games-Howell 输出整理成 APA 中文结果和 Markdown 表格。
```

`/pg-report` uses existing numerical output. In a generated analysis project it reads `outputs/tables/`, integrates relevant material from `outputs/figures/`, and updates the complete `report/results.md`; it can also create a requested Word, PDF, LaTeX, CSV, table, figure, or concise result paragraph. It does not invent missing statistics.

## 5. What Remains Automatic

- relevant missingness and group-size checks;
- subject-ID checks for paired or repeated data;
- Welch, sphericity, and multiplicity corrections when the selected method needs them;
- effect sizes and confidence intervals when available;
- concise warnings when the design is outside Pingouin.

These are part of doing the analysis correctly, not a separate approval workflow.

## 6. Evaluate Analysis Quality

Use the tasks under `benchmark/` to compare completed analyses with and without `pingouin-analyst`. Evaluate method choice, use of the supplied data, numerical correctness, interpretation, and how much manual editing the result still needs.
