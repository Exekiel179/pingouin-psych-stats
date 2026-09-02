# Pingouin Analyst

> A lightweight skill plugin that helps AI coding agents analyze psychology and behavioral-science data with [Pingouin](https://pingouin-stats.org/), then organize the real output into useful tables, figures, and result prose.
>
> 一个面向 AI 编程智能体的轻量 Pingouin 分析插件：理解研究设计、运行统计分析，并快速整理真实结果。

**License:** MIT · **Platforms:** Claude Code, Codex, and other skill-aware agents

## What It Does

Pingouin Analyst focuses on completing the analysis:

- inspect datasets and infer usable columns and shape;
- map a psychology study design to a suitable Pingouin method;
- generate and execute concise Python;
- preserve paired, repeated, and rater structure;
- return effect sizes, confidence intervals, corrected follow-ups, and relevant diagnostics;
- produce a standard detailed Markdown report with tables and analysis-relevant figures by default, or Chinese/English Word, LaTeX, CSV, and shorter formats when requested.

The host agent handles ordinary file operations, execution retries, and task state. This plugin does not impose its own approval, audit, or archive workflow.

## Commands

| Command | Use |
| --- | --- |
| `/pg-analyze` | Run a conventional complete analysis for a typical paper |
| `/pg-explore` | Discover and prioritize stable association candidates |
| `/pg-report` | Format existing output as prose, tables, figures, or documents |

Start with `/pg-analyze` in most cases.

```text
/pg-analyze
分析 data.csv。同一批被试在三个时间点测量焦虑，比较时间变化，并输出中文结果和折线图。
```

```text
/pg-explore
在压力、睡眠和情绪变量中寻找稳定关联候选。
限定变量范围，综合效应量、区间、多重校正和稳健性结果，输出候选证据矩阵。
```

```text
/pg-report
把当前 Pingouin ANOVA 和 post hoc 输出整理成 APA 中文段落与表格。
```

All three commands invoke the single `pingouin-analyst` skill in different modes. Method-selection questions can be asked directly in conversation without a command.

`/pg-analyze` covers the conventional complete analyses expected in typical papers, including required diagnostics, corrections, and follow-ups. `/pg-explore` performs evidence-guided association discovery within a bounded variable set. It prioritizes candidates using effect magnitude, interval uncertainty, multiplicity-adjusted evidence, and direction under justified sensitivity checks; bootstrap or held-out internal stability is added only when the sample supports it. The report preserves the complete search results and classifies candidates transparently as `promising`, `tentative`, `unstable`, or `unsupported`. These are follow-up priorities, not proof that an association is replicated, causal, or reliable in the population.

## Install

Install Pingouin in the Python environment used for analysis:

```bash
python3 -m pip install pingouin pandas numpy
```

Claude Code, from the current GitHub repository:

```text
/plugin marketplace add Exekiel179/pingouin-psych-stats
/plugin install pingouin-analyst@pingouin-analyst
```

The repository URL can be renamed separately later; the plugin manifest and installed plugin name are already `pingouin-analyst`.

## Upgrade

After pulling a newer release, refresh the installed plugin from its configured marketplace. Start a new agent thread afterward so command and skill discovery uses the updated files.

## Analysis Project

`/pg-analyze` creates a self-contained project under the current working directory:

```text
<project>/
├── README.md
├── requirements.txt
├── data/raw/ and data/derived/
├── src/analyze.py
├── outputs/tables/ and outputs/figures/
└── report/results.md
```

The source data is copied when practical, the analysis script uses relative paths, and the original data is never modified. `report/results.md` is a complete standalone report covering the research question, analytic sample, preprocessing, methods, descriptive statistics, diagnostics, inferential results, effect sizes and uncertainty, figures, conclusion, limitations, and reproducibility. Its values are based on saved tables rather than console text. The command does not create a nested Git repository.

`/pg-analyze` generates at least one informative main figure when the data can be meaningfully visualized. Pingouin itself provides a focused set of plots (`qqplot`, paired, repeated-measures correlation, Bland-Altman, and circular-mean plots); seaborn/matplotlib supplies general distribution, interaction, regression, and proportion plots.

`/pg-report` reads saved outputs and updates the full `report/results.md` or creates the requested Word, PDF, LaTeX, CSV, table, figure, or shorter prose deliverable. With pasted statistics and no project, it formats only the values actually supplied.

## Analysis Coverage

The single skill covers:

- data screening and reshape guidance;
- t tests and pairwise comparisons;
- one-way, factorial, repeated-measures, mixed, Welch ANOVA, and ANCOVA;
- Pearson, rank, partial, pairwise, and repeated-measures correlations;
- linear/logistic regression and mediation;
- non-parametric and categorical tests;
- Bayes factors and Hotelling's T-squared;
- Cronbach alpha, ICC, and power analysis;
- APA-style result organization.

Method rules and Pingouin API details live in compact reference files loaded only when needed.

## Scope

Pingouin does not cover every design. Random-slope mixed models, SEM, multilevel mediation, count models, survival analysis, complex survey weights, and full factorial MANOVA should use a more suitable Python or R package. The plugin identifies that boundary quickly instead of forcing a misleading approximation.

## Repository

```text
commands/       three public /pg-* commands
skills/         the single pingouin-analyst skill
references/     method, project, API, and reporting guidance
scripts/        optional Pingouin code templates
benchmark/      analysis-quality tasks and scorers
preprint/       software-paper workspace
```

Print a concise Pingouin code template:

```bash
python3 scripts/pingouin_template.py rm-anova
```

Benchmark material evaluates analysis decisions and result quality.
