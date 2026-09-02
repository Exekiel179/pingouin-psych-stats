# Psychology Statistics Intake Checklist

Use this checklist only for details that cannot be inferred from the request or data. Ask only what materially changes the analysis.

## Minimum Intake

1. Research question and hypothesis.
2. Data file/path or dataframe name.
3. Outcome variable(s) and scale: continuous, ordinal/Likert item, binary, count, categorical.
4. Predictor(s): between-subject factor, within-subject factor, covariate, mediator, rater, item.
5. Unit of analysis: participant, trial, item, dyad, clinician rating, group/class.
6. Dependency structure: independent, paired, repeated measures, nested, multiple raters.
7. Missing-data rule: listwise deletion, pairwise deletion, imputation already done, or ask for screening.
8. Planned versus exploratory comparisons when that distinction changes follow-up testing.
9. Output language: Chinese, English, or bilingual.
10. Deliverable format: Markdown, Word/docx, PDF, LaTeX, CSV tables, or Python notebook/script.
11. Figure/table requirements: APA table, descriptive table, raincloud/box/violin/scatter/interaction plot, publication size.
12. Reporting standard: APA, journal style, thesis, preregistration, supplementary material.

## Ask Strategy

If several method-critical items are missing and no data is available to inspect, ask a compact form:

```markdown
请补充这些最关键的信息：
1. 数据在哪里，或列名有哪些？
2. 因变量、自变量/组别/时间点、被试 ID 分别是什么？
3. 你希望得到什么：简要结论 / 表格 / 图 / Word / LaTeX / Python 代码？
```

Inspect supplied files before asking for columns, shape, or categories that are already visible. If enough information exists, proceed without a formal intake response and state only material assumptions.

## Output Routing

- Markdown or chat summary -> `pingouin-analyst` report mode.
- Word/docx or PDF -> use the host agent's available document tools.
- LaTeX -> produce table/prose snippets and code blocks.
- Figures -> generate Python plotting code; prefer seaborn/matplotlib unless the repo has a plotting standard.
