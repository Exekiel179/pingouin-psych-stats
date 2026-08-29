# Usage Guide · 使用说明

Pingouin Analyst has three public commands:

| Command | English | 中文 |
| --- | --- | --- |
| `/pg-analyze` | Run a conventional paper analysis | 执行常规论文分析 |
| `/pg-explore` | Discover stable association candidates | 发现稳定关联候选 |
| `/pg-report` | Format existing output | 整理已有输出 |

## Analyze · 分析

```text
/pg-analyze
Analyze survey.csv. Compare wellbeing across three groups, include corrected follow-ups, and create an English result table.
```

```text
/pg-analyze
分析 survey.csv，比较三组幸福感，做必要的事后比较，并输出中文结果表。
```

The command inspects available data before asking questions, creates a self-contained project in the current working directory, executes `src/analyze.py`, and saves data, source tables, analysis-relevant figures, and a detailed standalone `report/results.md`. The report includes the research question, analytic sample, preprocessing, methods, descriptive and inferential results, diagnostics, effect sizes and uncertainty, figures, conclusion, limitations, and reproducibility details.

## Explore · 探索性分析

```text
/pg-explore
Find stable association candidates among stress, sleep, and mood. Bound the variables, preserve the
complete search results, and compare magnitude, uncertainty, adjusted evidence, and stability checks.
```

Use this to discover associations worth confirmatory research. Exploration must have a bounded variable scope, complete family-aware results, and transparent evidence dimensions rather than p-value ranking or an opaque score. Candidates are labeled `promising`, `tentative`, `unstable`, or `unsupported`; even promising candidates remain exploratory until confirmed with independent data or a prespecified analysis. For conventional analyses used in most papers, use `/pg-analyze`.

## Report · 报告

```text
/pg-report
Update report/results.md as a complete APA-style report from the saved Pingouin output.
```

Use this after analysis or when you already have numerical output. For an analysis project, it reads the saved result tables and figures and updates the full report. It can still produce concise prose or another format when explicitly requested. For pasted output, it formats only confirmed values and marks unavailable statistics instead of guessing.

## Direct Skill Use

Skill-aware agents invoke `pingouin-analyst`. The three slash commands select its analyze, explore, or report mode.

## Installation

```bash
python3 -m pip install pingouin pandas numpy
```

```text
/plugin marketplace add Exekiel179/pingouin-psych-stats
/plugin install pingouin-analyst@pingouin-analyst
```

The current repository URL retains its old GitHub slug until the remote repository is renamed.

## Upgrade

Pull the latest repository version, refresh `pingouin-analyst` from the configured marketplace, and start a new agent thread. The new thread is required for updated skill discovery.
