from pathlib import Path

import matplotlib
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import pingouin as pg
import seaborn as sns


PROJECT_ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = PROJECT_ROOT / "data" / "raw"
TABLE_DIR = PROJECT_ROOT / "outputs" / "tables"
FIGURE_DIR = PROJECT_ROOT / "outputs" / "figures"
REPORT_DIR = PROJECT_ROOT / "report"

for directory in (TABLE_DIR, FIGURE_DIR, REPORT_DIR):
    directory.mkdir(parents=True, exist_ok=True)

data = pd.read_csv(RAW_DIR / "mixed_anova.csv")
time_order = ["August", "January", "June"]
data["Time"] = pd.Categorical(data["Time"], categories=time_order, ordered=True)

if data.duplicated(["Subject", "Time"]).any():
    raise ValueError("Each participant must have at most one score per time point.")

subject_counts = data.groupby("Subject", observed=False)["Time"].nunique()
if not subject_counts.eq(len(time_order)).all():
    raise ValueError("The mixed ANOVA example requires all three observations per participant.")

descriptive = (
    data.groupby(["Group", "Time"], observed=False)["Scores"]
    .agg(n="count", mean="mean", sd="std", sem="sem")
    .reset_index()
)
descriptive["ci95_low"] = descriptive["mean"] - 1.96 * descriptive["sem"]
descriptive["ci95_high"] = descriptive["mean"] + 1.96 * descriptive["sem"]
descriptive.to_csv(TABLE_DIR / "descriptive_statistics.csv", index=False)

anova = pg.mixed_anova(
    data=data,
    dv="Scores",
    between="Group",
    within="Time",
    subject="Subject",
    effsize="np2",
)
anova.to_csv(TABLE_DIR / "mixed_anova.csv", index=False)

pairwise = pg.pairwise_tests(
    data=data,
    dv="Scores",
    between="Group",
    within="Time",
    subject="Subject",
    padjust="holm",
    effsize="hedges",
)
pairwise.to_csv(TABLE_DIR / "pairwise_tests.csv", index=False)

sns.set_theme(style="whitegrid", context="notebook")
palette = {"Control": "#287271", "Meditation": "#B44C43"}
fig, ax = plt.subplots(figsize=(8.4, 5.8))

for group, group_data in data.groupby("Group", observed=False):
    for _, participant in group_data.groupby("Subject", observed=False):
        participant = participant.sort_values("Time")
        ax.plot(
            participant["Time"].astype(str),
            participant["Scores"],
            color=palette[group],
            alpha=0.12,
            linewidth=0.8,
        )

for group, group_summary in descriptive.groupby("Group", observed=False):
    group_summary = group_summary.sort_values("Time")
    positions = np.arange(len(time_order))
    ax.errorbar(
        positions,
        group_summary["mean"],
        yerr=1.96 * group_summary["sem"],
        color=palette[group],
        marker="o",
        linewidth=2.4,
        capsize=4,
        label=group,
        zorder=5,
    )

ax.set_xticks(range(len(time_order)), time_order)
ax.set_xlabel("Measurement time")
ax.set_ylabel("Memory score")
ax.set_title("Memory scores across time by group")
ax.legend(title="Group", frameon=False)
fig.tight_layout()
fig.savefig(FIGURE_DIR / "fig01_memory_trajectories.png", dpi=300)
plt.close(fig)

versions = pd.DataFrame(
    {
        "package": ["pingouin", "pandas", "numpy", "matplotlib", "seaborn"],
        "version": [
            pg.__version__,
            pd.__version__,
            np.__version__,
            matplotlib.__version__,
            sns.__version__,
        ],
    }
)
versions.to_csv(TABLE_DIR / "software_versions.csv", index=False)

effect_rows = {row["Source"]: row for _, row in anova.iterrows()}
time_followup = pairwise[
    (pairwise["Contrast"] == "Time")
    & (pairwise["A"] == "August")
    & (pairwise["B"] == "June")
].iloc[0]
cell_means = {
    (row["Group"], str(row["Time"])): row
    for _, row in descriptive.iterrows()
}

report = f"""# 混合设计中的记忆得分分析

## 结论摘要

样本中的记忆得分存在组别总体差异和测量时间总体差异。组别与时间交互效应未达到常用的 .05 显著性阈值，因此现有数据不足以支持两组具有不同变化轨迹的结论。校正后的后续比较显示，合并两组后 June 得分高于 August；该结果说明总体时间差异来自哪些时点，但不能替代交互效应检验。

## 研究问题与设计

研究问题是记忆得分是否随组别、测量时间以及二者交互而变化。`Scores` 为连续结果变量，`Group` 为被试间因素，`Time` 为具有 August、January 和 June 三个水平的被试内因素，`Subject` 用于识别同一参与者的重复观测。主要分析单位为参与者。

## 数据来源与分析样本

数据来自 Pingouin 0.5.5 随附的 `mixed_anova` 示例数据集。仓库保存的未修改副本位于 `data/raw/mixed_anova.csv`。分析包含 {data['Subject'].nunique()} 名参与者和 {len(data)} 条观测，Control 组与 Meditation 组各 30 人。数据核对未发现重复的参与者与时间组合，每名参与者在三个时间点各有一次观测，因此没有因测量不完整而排除参与者。

## 统计方法

主要分析采用 2 x 3 混合方差分析，报告组别主效应、时间主效应和组别与时间交互效应，并以偏 eta 平方表示效应量。时间水平之间及各时间点的组间比较使用 Pingouin `pairwise_tests`，同一比较族内采用 Holm 方法校正。主图呈现个体轨迹、组别均值和均值的 95% 置信区间。

## 描述统计

Control 组在 August、January 和 June 的均值分别为 {cell_means[('Control', 'August')]['mean']:.2f}、{cell_means[('Control', 'January')]['mean']:.2f} 和 {cell_means[('Control', 'June')]['mean']:.2f}，标准差分别为 {cell_means[('Control', 'August')]['sd']:.2f}、{cell_means[('Control', 'January')]['sd']:.2f} 和 {cell_means[('Control', 'June')]['sd']:.2f}。Meditation 组相应均值为 {cell_means[('Meditation', 'August')]['mean']:.2f}、{cell_means[('Meditation', 'January')]['mean']:.2f} 和 {cell_means[('Meditation', 'June')]['mean']:.2f}，标准差分别为 {cell_means[('Meditation', 'August')]['sd']:.2f}、{cell_means[('Meditation', 'January')]['sd']:.2f} 和 {cell_means[('Meditation', 'June')]['sd']:.2f}。完整描述统计位于 `outputs/tables/descriptive_statistics.csv`。

## 推断结果

组别主效应达到常用显著性阈值，*F*({effect_rows['Group']['DF1']:.0f}, {effect_rows['Group']['DF2']:.0f}) = {effect_rows['Group']['F']:.2f}，*p* = {effect_rows['Group']['p-unc']:.3f}，偏 eta 平方 = {effect_rows['Group']['np2']:.3f}。时间主效应同样达到该阈值，*F*({effect_rows['Time']['DF1']:.0f}, {effect_rows['Time']['DF2']:.0f}) = {effect_rows['Time']['F']:.2f}，*p* = {effect_rows['Time']['p-unc']:.3f}，偏 eta 平方 = {effect_rows['Time']['np2']:.3f}。组别与时间交互效应未达到该阈值，*F*({effect_rows['Interaction']['DF1']:.0f}, {effect_rows['Interaction']['DF2']:.0f}) = {effect_rows['Interaction']['F']:.2f}，*p* = {effect_rows['Interaction']['p-unc']:.3f}，偏 eta 平方 = {effect_rows['Interaction']['np2']:.3f}。

Holm 校正后的时间比较显示，August 与 June 的总体差异得到统计支持，校正后 *p* = {time_followup['p-corr']:.3f}，Hedges' *g* = {time_followup['hedges']:.3f}。效应量的负号源于对比方向为 August 减 June。其他时间比较及分时间点组间比较完整保存在 `outputs/tables/pairwise_tests.csv`，报告未根据单一后续比较改写总体交互效应的结论。

![记忆得分随时间和组别变化](../outputs/figures/fig01_memory_trajectories.png)

**图 1** 记忆得分随时间和组别变化。浅色线表示个体轨迹，实线和点表示组别均值，误差线表示均值的 95% 置信区间。

## 解释边界

该案例展示平衡混合设计的工作流。示例数据没有提供抽样框架、随机分配过程或测量工具背景，因此结果用于说明统计分析流程，不能单独支持总体推广、干预效果或因果机制主张。交互效应未达到预设阈值时，June 时点的组间差异只能作为限定性后续结果解释。

## 复现信息

macOS 或 Linux 在项目根目录运行 `python3 src/analyze.py`，Windows 运行 `py src/analyze.py`；未安装 Python Launcher 时可使用 `python src/analyze.py`。脚本基于自身位置解析全部路径，不依赖启动目录。原始数据副本位于 `data/raw/`，未舍入的结果表与软件版本位于 `outputs/tables/`，图形位于 `outputs/figures/`。本分析未使用随机重采样，不需要随机种子。
"""
(REPORT_DIR / "results.md").write_text(report, encoding="utf-8")
