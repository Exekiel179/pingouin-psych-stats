# Pingouin Analyst：面向 AI 编程智能体的轻量心理统计分析技能插件

**软件系统描述草稿 · v0.6.0**

## 摘要

AI 编程智能体能够读取数据、执行 Python 并生成文档，但通用智能体仍可能在心理学统计任务中混淆独立与重复观测、选择不合适的 Pingouin 函数，或遗漏影响报告质量的效应量、置信区间和多重比较信息。本文介绍 Pingouin Analyst，一个面向 Claude Code、Codex 及其他技能型智能体的轻量领域插件。插件只包含一个 `pingouin-analyst` skill。`/pg-analyze` 完成一般论文所需的常规完整分析；`/pg-explore` 在限定变量集合内实施证据导向的关联发现，综合效应量、区间、多重比较后证据和有针对性的敏感性结果，优先识别值得后续验证的稳定关联候选，同时保留重要的零结果与矛盾结果。候选标签仅表示同一数据内的研究优先级，不表示已经重复验证、具有因果关系或在目标总体中可靠。两者都在当前工作目录建立自包含项目并保存数据、代码、结果表、图形和报告；`/pg-report` 从真实结果表或用户提供的统计输出生成所需文档。插件不实现独立的任务状态、审批或归档系统，而是复用宿主智能体的文件与执行能力，将上下文集中在研究设计识别、Pingouin API、方法边界和结果表达上。本文描述其架构、覆盖范围和面向真实分析任务的评估方案。

**关键词：** Pingouin；心理统计；数据分析；大语言模型；AI 编程智能体；APA 报告

## Pingouin Analyst: A Lightweight Domain Skill for Psychological Statistical Analysis with AI Coding Agents

### Abstract

AI coding agents can inspect files, execute Python, and generate documents, but general-purpose agents may still mishandle dependence structures, select unsuitable Pingouin functions, or omit effect sizes, confidence intervals, and multiplicity information in psychology analyses. We introduce Pingouin Analyst, a lightweight plugin containing one `pingouin-analyst` skill. `/pg-analyze` completes the conventional analysis expected in a typical paper. `/pg-explore` performs evidence-guided association discovery within a bounded variable set, integrating effect magnitude, uncertainty, multiplicity-aware evidence, and targeted sensitivity results to prioritize stable association candidates while preserving material null and contradictory findings. Candidate labels indicate same-dataset research priority, not replication, causality, or population-level reliability. Both create a self-contained project containing data, code, tables, figures, and a report. `/pg-report` organizes actual saved results or user-provided statistics. The plugin delegates generic file handling and execution to the host agent, keeping its context focused on study-design recognition, Pingouin APIs, method boundaries, and result communication. We describe the system architecture, analytical coverage, and an evaluation centered on completed analysis tasks.

**Keywords:** Pingouin; psychological statistics; data analysis; large language models; AI coding agents; APA reporting

## 1. 问题与定位

心理学研究者常从自然语言问题、CSV/SPSS 导出文件或已有统计输出开始工作。完成任务通常需要识别变量尺度和分析单位，判断观测是否独立、配对或重复，选择统计方法，运行代码，再把数值结果整理成论文、报告或补充材料。

通用智能体已经提供文件读取、Python 执行、错误修复和文档生成能力。本项目不重复实现这些通用基础设施，而是补充三个领域环节：研究设计到 Pingouin 方法的映射、易错 API 与方法边界、以及心理学结果的快速整理。

## 2. 系统设计

### 2.1 公共入口

插件只暴露三个斜杠命令：

| 命令 | 功能 |
| --- | --- |
| `/pg-analyze` | 检查数据、选择方法、执行分析并整理结果 |
| `/pg-explore` | 在限定变量范围内发现并排序稳定关联候选 |
| `/pg-report` | 将已有数值结果转换为文字、表格、图形或文档 |

三个命令均调用同一个 `pingouin-analyst` skill，并分别选择常规分析、证据导向的关联发现或报告模式。常规方法、关联发现与稳定性规则、项目目录、API 和报告知识存放在按需读取的参考文件中。单纯的方法咨询由用户与模型直接对话完成，不再占用独立命令。

### 2.2 分析能力

单一 skill 覆盖数据筛查、均值比较、ANOVA、相关、回归与中介、非参数和分类检验、Bayes factor、多变量均值比较、信度与效能分析。具体代码使用已安装的 Pingouin 版本，保留真实结果对象，并在呈现层完成四舍五入。完整分析会在当前工作目录建立自包含项目，保存输入数据、分析代码、结果表、图形和报告。

插件保留会影响分析结论的统计处理，包括 Welch/Games-Howell、重复测量球形性、探索性比较的多重校正、有效样本量、bootstrap 参数和 ICC 模型选择。这些是完成分析的组成部分，而不是额外的审批协议。

### 2.3 适用边界

Pingouin 不适合随机斜率混合效应模型、SEM、多层中介、计数模型、生存分析、复杂抽样权重和完整析因 MANOVA。遇到这些设计时，插件应尽快推荐 statsmodels、R/lme4、lavaan 或其他合适工具，仅在仍能回答一个清晰子问题时提供 Pingouin 子集。

## 3. 与已有工作的关系

Data Interpreter 和 LAMBDA 展示了通用数据分析 agent 的规划、代码生成与迭代执行能力；StatLLM 提供统计代码任务与人类评分；LAPS 面向社会科学研究者构建了从研究问题到报告的交互式统计系统。Pingouin Analyst 不主张提出新的通用 agent 架构，其贡献定位为一个可安装、低上下文成本、紧贴 Pingouin 与心理学常见分析的领域技能层。

## 4. 评估对象

项目不把 manifest、目录结构、函数签名或合成调用是否稳定当作核心效果证据。评估对象是智能体完成统计分析的能力：能否从研究问题和数据识别设计，选择合适方法，执行分析，提取真实数值，并快速整理成可用结果。

## 5. 评估计划

后续评估应比较普通智能体与加载 Pingouin Analyst 的相同智能体。主要指标包括：完成分析的交互轮次和时间、方法选择正确率、数值结果一致性、关键统计信息完整性，以及生成可用结果表或文字所需的人工修改量。

任务应包含合成设计题、公开心理学数据与原分析脚本，并分别评估已支持的 Pingouin 方法和应该转向其他工具的边界案例。跨模型和重复运行用于估计结果稳定性。

## 6. 局限

第一，Pingouin 的覆盖范围限制了插件可直接完成的模型。第二，领域 skill 仍依赖宿主智能体正确读取数据、运行代码和理解中间输出。第三，快速分析不能修复不充分的研究设计、低质量测量或不可识别的因果问题。第四，在受控评估完成前，不应声称该插件优于普通提示或提高研究生产力。

## 7. 结论

Pingouin Analyst 将心理学常见统计方法与 Pingouin API 组织成一个单 skill、按需参考的能力层。它通过常规分析、证据导向的关联发现和报告三个轻量命令模式，把交互重点放在建立完整分析项目、完成分析和整理结果上，同时复用宿主智能体已有的通用执行能力。探索模式以限定搜索范围、多维候选证据和完整披露约束关联排序，避免显著性挖掘、技术堆叠和事后包装。

## 参考资料

Hong, S., et al. (2024). *Data Interpreter: An LLM Agent for Data Science*. arXiv:2402.18679.

Song, X., et al. (2025). *StatLLM: A Dataset for Evaluating the Performance of Large Language Models in Statistical Analysis*. arXiv:2502.17657.

Sun, M., et al. (2024). *LAMBDA: A Large Model Based Data Agent*. arXiv:2407.17535.

Vallat, R. (2018). Pingouin: statistics in Python. *Journal of Open Source Software, 3*(31), 1026. https://doi.org/10.21105/joss.01026

LAPS citation and final bibliographic metadata should be verified against the published CHI 2026 record before submission.
