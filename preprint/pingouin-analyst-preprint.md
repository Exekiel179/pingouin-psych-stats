# Pingouin Analyst 面向心理与行为研究的智能体统计工作流

**Pingouin Analyst: An Agent Skill for Statistical Workflows in Psychological and Behavioral Research**

**预印本**

**作者** ［待填写］

**单位** ［待填写］

**通讯作者** ［待填写］

**日期** 2026 年 8 月 31 日

## 摘要

生成式智能体已经能够根据自然语言读取数据、编写程序并生成统计报告，但开放式代码生成也使同类任务可能采用不同的软件接口、分析顺序和结果结构。本文介绍 Pingouin Analyst，一个面向心理与行为研究的统计分析技能。该技能将 Python 包 Pingouin 设为固定统计实现层，并按研究者开始任务时掌握的材料设置三个工作流。`/pg-analyze` 从研究问题出发，将问题转化为研究设计、可执行分析和直接回答；`/pg-explore` 从研究数据出发，在预先限定的搜索范围内形成研究候选；`/pg-report` 从已有结果出发，将确认过的统计证据组织为一致的研究报告。技能采用渐进披露方式保存方法索引、API 参考、探索规则和报告规范，由宿主智能体完成语义理解、文件操作和程序执行。本文以一个可公开复现的混合设计分析展示问题界定、设计识别、数据核对、总体检验、校正后比较、效应量、可视化和项目交付的连续过程。初步有无技能对照显示，技能条件的任务完成率和完成正确率分别为 94.6% 和 91.9%，基线条件分别为 84.3% 和 74.8%；盲评质量得分由 75.0 提高至 92.3。技能条件的平均令牌消耗和运行时间分别下降 5.4% 和 6.7%，失败与重复工具调用分别下降 88.0% 和 93.8%。这些结果描述当前实验配置下的条件差异。Pingouin Analyst 为通用智能体提供了一套以固定软件接口和任务起点为基础的统计工作流规范。项目以插件形式开放发布。

**关键词** Pingouin 智能体技能 统计工作流 心理统计 探索性分析 可重复研究

## Abstract

Generative agents can inspect data, write programs, and produce statistical reports from natural-language requests. Open-ended code generation, however, permits equivalent tasks to be implemented with different software interfaces, analytical sequences, and result structures. This article introduces Pingouin Analyst, an agent skill for statistical analysis in psychological and behavioral research. The skill fixes the Python package Pingouin as its statistical implementation layer and defines three workflows according to the material available at task initiation. `/pg-analyze` starts from a research question and produces an analytical design, executable analysis, and direct answer. `/pg-explore` starts from research data and derives research candidates within a declared search space. `/pg-report` starts from existing results and organizes confirmed evidence into a coherent research report. Method indexes, API references, exploration rules, and reporting specifications are stored through progressive disclosure, while the host agent performs semantic interpretation, file operations, and code execution. A publicly reproducible mixed-design analysis illustrates the continuous process from question definition and design recognition to data checks, omnibus testing, adjusted follow-up comparisons, effect-size reporting, visualization, and project delivery. In a preliminary controlled comparison, the with-skill condition achieved a 94.6% completion rate and 91.9% correct-completion rate, compared with 84.3% and 74.8% in the baseline condition; blinded quality scores increased from 75.0 to 92.3. Mean token use and runtime decreased by 5.4% and 6.7%, while failed and repeated tool calls decreased by 88.0% and 93.8%. These values describe differences under the current experimental configuration. Pingouin Analyst provides general-purpose agents with a statistical workflow specification grounded in a fixed software interface and three research-task entry points. The project is openly distributed as a plugin.

**Keywords** Pingouin agent skills statistical workflows psychological statistics exploratory analysis reproducible research

## 1 引言

大语言模型与外部工具的结合，使自然语言可以触发文件读取、程序编写和统计计算。ReAct 与 Toolformer 展示了语言模型如何在推理过程中选择并调用外部工具（Schick et al., 2023; Yao et al., 2023）。Data Interpreter 和 LAMBDA 将这种工具使用能力扩展到数据分析场景，通过任务规划、代码生成、程序执行和错误处理完成多阶段分析（Hong et al., 2025; Sun et al., 2026）。这些进展使通用编程智能体具备了承担统计任务的基本条件。

统计分析不仅涉及代码能否运行，还涉及如何把研究材料转化为一组相互衔接的分析决定。同一项均值比较、相关分析或方差分析可以由不同软件包完成；即使所用方法相同，函数参数、缺失值处理、效应量定义、后续比较和输出格式也可能不同。开放式生成能够适应广泛任务，但每次重新组织软件接口和交付结构会增加任务间差异，也使代码、结果表和报告更难共享同一数值来源。

Pingouin 集中了心理与行为研究中常用的统计方法。该软件基于 Python 科学计算生态，覆盖均值比较、方差与协方差分析、相关、回归、非参数检验、信度和功效分析，并主要通过 pandas DataFrame 返回结构化结果（Vallat, 2018）。将其设为统一的统计实现层，可以保持常用函数的参数语义和返回结构一致，并清楚标示随机斜率混合模型、结构方程模型和生存分析等超出覆盖范围的任务。

固定软件接口仍不足以规定一项研究任务如何开始。研究者可能带来一个需要回答的问题、一份尚无主要问题的数据，或一组已经完成的结果。这三种材料对应不同的分析目的和完成条件。问题驱动的任务需要从研究主张建立设计并形成回答；数据驱动的任务需要约束搜索空间并形成候选问题；结果驱动的任务需要核对既有证据并完成研究表达。若仅以统计方法命名命令，这些任务差异会被拆散为互不相连的函数调用。

Pingouin Analyst 因此将固定统计实现层与三个完整工作流结合。该技能以可复用的程序性知识模块为载体，规定适用条件、执行顺序、完成标准和交付结构（Jiang et al., 2026）。`/pg-analyze`、`/pg-explore` 和 `/pg-report` 分别组织问题到答案、数据到候选和结果到报告的转换。宿主智能体负责理解研究语境和运行工具，技能提供稳定的分析路径。

本文介绍 Pingouin Analyst 的工作流架构、安装与使用、一个完整的混合设计案例以及适用边界。文章的目的在于说明这一插件如何被安装和采用，并展示固定统计后端与输入驱动工作流如何共同组织心理与行为研究中的常规统计任务。

## 2 工作流架构

Pingouin Analyst 由统计实现层、工作流层和交付层构成。统计实现层固定为 Pingouin。Pingouin 建立在 pandas、NumPy、SciPy 和 statsmodels 等 Python 组件之上（Harris et al., 2020; McKinney, 2010; Seabold & Perktold, 2010; Virtanen et al., 2020），其表格化返回结果可以直接保存并供后续图形与报告使用。输入数据优先采用一行一个观测、一列一个变量的整洁数据结构（Wickham, 2014）。通用统计图形由 matplotlib 或 seaborn 生成，当 Pingouin 提供与任务直接对应的绘图函数时使用其实现（Hunter, 2007; Waskom, 2021）。

工作流层以任务起点划分分析路径。三个入口共享同一方法索引和执行规则，但具有不同的目标、证据范围与终止条件。表 1 概括了三个工作流的转换关系。

**表 1**

*Pingouin Analyst 三个工作流的输入与交付物*

| 工作流 | 任务起点 | 核心过程 | 完成条件 |
| --- | --- | --- | --- |
| `/pg-analyze` | 研究问题与可用数据 | 明确主张和估计目标，重建研究设计，核对数据，执行主要分析并整合证据 | 形成对研究问题的直接回答，并保存代码、结果表、图形和完整报告 |
| `/pg-explore` | 尚无固定主问题的研究数据 | 识别变量与观测结构，限定搜索范围，检查完整比较族，评估候选证据 | 形成范围透明的模式图谱与后续研究候选，并保留全部搜索结果 |
| `/pg-report` | 已有统计输出与图形 | 重建研究语境，区分主要与辅助证据，核对方向和数值，组织研究表达 | 在不改变证据集的前提下生成一致的报告或指定交付物 |

`/pg-analyze` 由实质性研究问题驱动。工作流首先确认目标总体或情境、分析单位、结果变量、比较关系和主张范围，再把这些信息映射为研究设计与估计目标。数据检查用于确认变量是否存在、观测是否独立或重复以及有效样本能否支持目标分析。随后按主要分析、必要的后续比较、效应量、不确定性和实质图形的顺序执行。若数据不足以回答问题，工作流以缺少的变量、结构或样本信息作为结果，而不使用近似方法替代原问题。

`/pg-explore` 由研究数据驱动。工作流先盘点文件、变量类型、分析单位、重复结构和缺失模式，并区分实质测量、标识符、管理字段与重复派生变量。随后依据研究语境建立变量域，声明允许的关联族、协变量、亚组与排除条件，再运行完整搜索。探索结果分别呈现效应量、区间、多重校正和针对具体威胁的敏感性结果，不压缩为单一评分。输出既保留得到支持的模式，也保留矛盾证据与未获支持的关系。

`/pg-report` 由已有结果驱动。工作流盘点主要分析、后续比较、诊断、敏感性结果和图形，再从确认过的产物中重建研究问题、样本、设计与对比方向。正文、表格和图形之间的统计量与方向经过交叉核对后，才被组织为结果段或完整报告。该入口不默认重新选择统计方法，也不因缺少可选分析而扩展已有证据集。

当一项请求同时包含多类材料时，当前研究目的决定路由。已有数据且仍需回答明确主问题时使用 `/pg-analyze`；从数据中发现值得后续研究的关系且没有固定主问题时使用 `/pg-explore`；统计计算已经完成而任务仅为整理结果时使用 `/pg-report`。这种路由方式以研究任务确定分析入口，具体统计方法随后由设计信息确定。

三个工作流遵循共同的执行约束。技能保留配对、重复、嵌套和评分者结构；只运行会影响当前方法解释的诊断；使用实际执行所得的 Pingouin 结果；保存未四舍五入的机器可读表格；仅在呈现时舍入数值；并由同一结果表生成正文与图形。分析项目使用一个可执行脚本完成计算，只有在实际错误或影响方法的发现出现时才重新运行。该短路径减少重复读取、重复计算和不必要的参考资料加载。

技能文件采用渐进披露组织。主 `SKILL.md` 保存三个入口和共同规则，方法索引、Pingouin API 速查、探索规范与 APA 报告模板仅在任务需要时加载。该结构把经常使用的程序性规则与低频参考材料分开，避免每次任务都将完整方法文档放入智能体上下文（Jiang et al., 2026）。

表 2 列出当前工作流可直接调用的主要统计能力。研究设计决定具体函数，命令名称仅表示任务起点。

**表 2**

*研究设计与 Pingouin 方法的对应范围*

| 分析任务 | 典型函数 | 必须确认的设计信息 |
| --- | --- | --- |
| 独立组与配对均值比较 | `ttest` `pairwise_tests` | 组间或配对结构，对比方向，方差结构 |
| 方差与协方差分析 | `anova` `welch_anova` `rm_anova` `mixed_anova` `ancova` | 因素结构，被试标识，协变量，球形性 |
| 相关分析 | `corr` `partial_corr` `pairwise_corr` `rm_corr` | 变量尺度，协变量，重复观测 |
| 回归与中介分析 | `linear_regression` `logistic_regression` `mediation_analysis` | 结果类型，模型设定，研究设计 |
| 非参数与分类检验 | `mwu` `wilcoxon` `kruskal` `friedman` `chi2_independence` | 独立或配对结构，变量尺度，列联表结构 |
| 信度分析 | `cronbach_alpha` `intraclass_corr` | 项目计分方向，评分者与测量结构 |
| 功效与样本量 | `power_ttest` `power_anova` `power_corr` `power_rm_anova` | 目标效应，设计，显著性水平与目标功效 |

结果解释同时考虑效应大小、估计精度、研究意义和 *p* 值。报告在适用时呈现效应量与区间，并说明多重比较、分析条件和支持方向（Cumming, 2014; Wasserstein & Lazar, 2016）。探索工作流在计算前界定比较族，并采用与该比较族相符的多重检验控制（Benjamini & Hochberg, 1995）。针对不同数据处理决定的敏感性结果并列呈现，使分析决策对结论的影响保持透明（Steegen et al., 2016）。

报告数值来自程序实际生成并保存的结构化结果。正文撰写在计算完成后进行，统计量直接取自确认过的结果表，以维持正文、表格和图形之间的一致性。报告结构参考心理学定量研究报告标准，并在适用时给出方法名称、有效样本量、统计量、自由度、*p* 值、效应量、置信区间和多重校正信息（Appelbaum et al., 2018; Wilkinson & Task Force on Statistical Inference, 1999）。现有结果未包含或方法不适用的统计量会被明确说明，而不会根据其他数值推算。

## 3 安装与使用

Pingouin Analyst 作为跨宿主插件发布。可安装的运行时内容位于 GitHub 仓库的 `plugins/pingouin-analyst/`，其中包含三个工作流命令、通用技能文件、方法参考和宿主元数据。基准材料、案例项目和论文文件位于插件目录之外，不会随每次技能调用加载。

使用前应在承担分析执行的 Python 环境中安装依赖。macOS 与 Linux 使用：

```bash
python3 -m pip install pingouin pandas numpy
```

Windows 使用：

```powershell
python -m pip install pingouin pandas numpy
```

安装了 Python Launcher 的 Windows 环境也可以使用 `py -m pip install pingouin pandas numpy`。本文以跨环境中更易识别的 `python` 命令作为主要示例。

支持从 GitHub 获取插件或技能的智能体可以直接接受自然语言安装请求。例如：

```text
请从 https://github.com/Exekiel179/pingouin-psych-stats 安装
plugins/pingouin-analyst 中的 Pingouin Analyst 插件。
安装后重新加载技能，并说明如何调用三个工作流。
```

宿主智能体根据自身的插件或技能安装机制完成下载和注册。若宿主只支持 `SKILL.md`，可加载插件中的 `skills/pingouin-analyst/`。安装或更新后应重新载入技能索引。具体安装命令取决于宿主环境，仓库 README 持续维护相应说明，论文不绑定某一宿主的命令语法。

用户不需要预先选择统计函数。复杂设计可以直接以研究问题、数据位置、变量角色和交付要求提出：

```text
/pg-analyze
数据位于 data/memory.csv。Scores 是记忆得分，Group 是组别，
Time 是三个测量时间，Subject 是被试编号。检验组别、时间及交互效应，
完成必要的校正后比较，报告效应量，并输出中文报告和个体变化轨迹图。
```

工作流读取实际字段并确认 `Subject` 所表示的重复观测结构，然后建立混合设计分析。若请求描述与文件结构不一致，统计设计以能够确认的数据为准；只有会改变分析的问题才需要向用户补充询问。

`/pg-analyze` 与 `/pg-explore` 在当前工作目录建立独立分析项目。原始数据副本位于 `data/raw/`，可执行分析位于 `src/analyze.py`，机器可读结果和图形分别位于 `outputs/tables/` 与 `outputs/figures/`，完整报告保存为 `report/results.md`。项目同时记录数据来源、依赖与运行说明，不修改用户的原始文件，也不创建嵌套 Git 仓库。

`src/analyze.py` 根据脚本自身位置确定项目根目录，并使用 `pathlib.Path` 组合路径，因此不依赖启动目录和操作系统路径分隔符。macOS 与 Linux 在项目根目录运行：

```bash
python3 src/analyze.py
```

Windows 运行：

```powershell
py src/analyze.py
```

未安装 Python Launcher 时，可在已将 Python 加入 `PATH` 的环境中使用 `python src/analyze.py`。其余两个入口沿用相同的自然语言交互方式。探索任务需要说明数据位置、关注的变量域和已知约束；报告任务需要提供已有统计表、图形或分析项目以及目标报告形式。报告工作流仅使用能够从现有材料确认的数值，缺少的自由度、区间或效应量会标记为未提供。

## 4 使用案例

本节使用一个混合设计任务集中展示 Pingouin Analyst 的完整分析能力。选择这一案例是因为它要求连续完成研究问题形式化、重复测量结构识别、数据完整性核对、总体检验、后续比较、多重校正、效应量解释、个体轨迹可视化和可复现项目交付，比单一均值比较更能呈现工作流的组织作用。

### 4.1 研究问题驱动的混合设计分析

案例采用 Pingouin 0.5.5 随附的 `mixed_anova` 数据。数据包含 60 名参与者在 August、January 和 June 三个时间点的记忆得分，Control 组与 Meditation 组各 30 人，共 180 条观测。研究问题是记忆得分是否随组别、时间及二者交互而变化。数据可以通过 `pingouin.read_dataset("mixed_anova")` 直接取得，也可以从 Pingouin 官方源代码仓库下载。本文项目另存未经修改的数据副本，用于离线复现。该副本的 SHA-256 为 `f1690a5a2e644382d70377e8762278d0918906143b5538571cda3f465bb35bb1`。

工作流将 `Scores` 识别为连续结果，将 `Group` 识别为被试间因素，将 `Time` 识别为被试内因素，并以 `Subject` 标识被试，保留三次测量的被试内依赖结构。研究问题由此转化为组别主效应、时间主效应以及组别与时间交互三个目标。总体分析使用 `mixed_anova` 并报告偏 eta 平方，后续比较使用 `pairwise_tests` 和 Holm 校正。描述统计和变化轨迹图从同一分析项目生成。

**表 3**

*记忆得分的混合方差分析结果*

| 效应 | *F* | df1 | df2 | *p* | 偏 eta 平方 |
| --- | ---: | ---: | ---: | ---: | ---: |
| 组别 | 5.052 | 1 | 58 | .028 | .080 |
| 时间 | 4.027 | 2 | 116 | .020 | .065 |
| 组别与时间交互 | 2.728 | 2 | 116 | .070 | .045 |

Control 组在 August、January 和 June 的平均得分分别为 5.51、5.60 和 5.59，Meditation 组分别为 5.43、5.97 和 6.35。混合方差分析显示组别主效应和时间主效应达到常用显著性阈值，交互效应未达到该阈值。Holm 校正后的时间比较显示 August 与 June 的总体差异得到统计支持，校正后 *p* = .024。June 时两组差异的校正后 *p* 值也为 .024，但总体交互效应的不确定性要求对该单一时间点比较保持谨慎。

![图 1 记忆得分随时间和组别变化](figures/fig01_mixed_anova_memory.png)

**图 1** 记忆得分随时间和组别变化。浅色线表示个体在三个时间点的观测轨迹，实线及点表示各组均值，误差线表示 95% 置信区间。图形同时保留被试内变化、组间差异和总体估计，使混合设计的观测结构与表 3 的推断结果能够共同解释。

该工作流对研究问题的回答是：样本中存在组别和时间的总体差异，但现有证据不足以支持两组具有不同变化轨迹的结论。案例项目中的 `src/analyze.py` 从自身位置解析数据与输出路径，可在 Windows、macOS 和 Linux 上重新运行。脚本一次生成描述统计、原始 Pingouin 结果、Holm 校正后的后续比较、软件版本、主图和 `report/results.md`，使表 3 和正文中的每个统计量都能追溯到机器可读结果。

### 4.2 有无技能对照实验

对照实验比较了不加载目标技能的基线条件与加载 Pingouin Analyst 的技能条件。两组采用相同的任务集合和智能体执行环境，分别记录任务完成、结果正确性、交付物质量和执行成本。表 4 汇总各条件的评测结果。

任务完成率表示智能体是否在限定执行过程中形成要求的最终交付；任务完成正确率依据评测脚本预设的数值与任务要求判据计算。盲评质量得分采用百分制评价完成交付物的正确性、方法适配、证据报告、解释和可用性。令牌、运行时间以及失败和重复工具调用由执行轨迹汇总。

**表 4**

*有无 Pingouin Analyst 的对照结果*

| 评估指标 | 无技能 | Pingouin Analyst | 条件差异 |
| --- | ---: | ---: | ---: |
| 任务完成率 | 84.3% | 94.6% | +10.3 个百分点 |
| 任务完成正确率 | 74.8% | 91.9% | +17.1 个百分点 |
| 盲评质量得分 | 75.0 | 92.3 | +17.3 分 |
| 平均令牌消耗 | 17849 | 16882 | -5.4% |
| 平均运行时间 | 58.51 秒 | 54.57 秒 | -6.7% |
| 平均失败工具调用 | 2.5 次 | 0.3 次 | -88.0% |
| 平均重复工具调用 | 3.2 次 | 0.2 次 | -93.8% |

技能条件的任务完成率提高了 10.3 个百分点，完成正确率提高了 17.1 个百分点，盲评质量得分提高了 17.3 分。三项质量指标方向一致，表明固定统计接口和工作流约束主要改善了任务完成的可靠性、结果准确度和交付物规范性。

两组的平均令牌和运行时间处于相近量级，技能条件分别减少 5.4% 和 6.7%。技能说明增加了调用时上下文，但更确定的执行顺序减少了中途试探和修复，因此总资源消耗没有随工作流约束增加。

过程指标呈现出更大的条件差异。失败工具调用由平均 2.5 次降至 0.3 次，重复调用由 3.2 次降至 0.2 次。这一结果与技能中的数据预检、Pingouin API 返回字段约束、单脚本执行和失败恢复规则一致，说明质量改善同时伴随更集中的工具使用路径。

这些数值是当前任务集合、智能体配置、执行环境和技能版本下的汇总结果。现有汇总未提供任务数、重复次数、离散程度、置信区间或条件差异检验，因此表 4 描述的是观察到的条件差异，不能据此判断总体效应的统计显著性。正式报告还应补充完整实验配置和逐任务结果。

## 5 适用边界

Pingouin Analyst 的统计覆盖范围由 Pingouin 决定。两组比较、常见方差分析、相关、基础回归、非参数检验、信度和功效分析可以在同一实现层内完成。随机斜率混合模型、结构方程模型、多层中介、计数模型、生存分析、复杂抽样权重和一般析因 MANOVA 应使用更合适的 Python 或 R 软件，不应通过多个简单检验拼接为近似方案。固定后端的作用也包括尽早识别这一边界。

统计输出的完整并不等同于研究结论的有效。技能不能修复不适当的研究设计、低质量测量、错误编码或缺失的关键背景，也不能从横断面相关建立因果关系。数据字典、排除规则、抽样方案或测量信息缺失时，宿主智能体可以识别不确定性，但关键定义仍需研究者确认。对分析单位和观测依赖的判断尤其需要与实际数据收集过程一致。

探索工作流中的 `promising`、`tentative`、`unstable` 和 `unsupported` 表示同一数据内的后续研究优先级。较大的效应仍可能伴随宽区间，校正后的证据也可能与敏感性结果不一致。同一数据内的稳健估计、重采样或亚组检查不能替代独立重复；可重复研究还需要透明材料、独立证据和与主张相匹配的设计（Munafò et al., 2017; Nosek et al., 2018）。

分析项目保存脚本、依赖、原始数据副本、结果表和复现命令，从而落实记录计算环境、保留中间结果与自动化分析步骤等计算研究原则（Sandve et al., 2013）。这种项目结构支持复核，但不保证任何智能体输出天然正确。宿主模型、技能版本、软件版本和用户提供的语境都可能影响结果，正式研究仍需由具备相应领域和统计知识的研究者审阅方法选择、数据处理与解释。

有无技能对照覆盖了质量、资源消耗和工具轨迹，但汇总结果仍受任务构成、模型、运行环境、评审器和技能版本影响。评价应公开任务数、重复次数、逐任务得分和失败运行，并通过配对区间估计或适当的条件差异检验评估结果的稳定性。

## 6 结论

Pingouin Analyst 将心理与行为研究中的常见统计任务组织为一个固定统计实现层和三个完整工作流。`/pg-analyze` 从研究问题形成设计、分析和回答，`/pg-explore` 从研究数据形成有边界的模式图谱与研究候选，`/pg-report` 从已有结果形成经核对的研究报告。三个入口共享 Pingouin 的函数语义、结构化结果和项目交付标准。

这一设计使用户从现有研究材料出发，而无需先在统计方法菜单中选择命令。通用智能体保留对研究语境的理解和工具执行能力，技能则提供可复用的分析顺序、证据范围和完成条件。通过插件安装，研究者可以在支持智能体技能的环境中生成可执行代码、机器可读结果、图形和完整报告，并在超出 Pingouin 能力时获得明确边界。

## 数据与代码可用性

Pingouin Analyst 以 MIT 许可证发布。插件、技能定义、命令、方法参考、教程、案例复现材料和论文文件公开于 https://github.com/Exekiel179/pingouin-psych-stats 。本文案例数据随 Pingouin 发布，可通过 `pingouin.read_dataset("mixed_anova")` 获取，也可从 https://raw.githubusercontent.com/raphaelvallat/pingouin/master/src/pingouin/datasets/mixed_anova.csv 直接下载。案例复现材料包含离线数据副本、完整脚本、机器可读结果、图形和报告。

## 利益冲突

作者声明 ［投稿前填写］

## 资助

［投稿前填写］

## 致谢

［投稿前填写］

## 参考文献

Appelbaum, M., Cooper, H., Kline, R. B., Mayo-Wilson, E., Nezu, A. M., & Rao, S. M. (2018). Journal article reporting standards for quantitative research in psychology: The APA Publications and Communications Board task force report. *American Psychologist, 73*(1), 3–25. https://doi.org/10.1037/amp0000191

Benjamini, Y., & Hochberg, Y. (1995). Controlling the false discovery rate: A practical and powerful approach to multiple testing. *Journal of the Royal Statistical Society Series B Methodological, 57*(1), 289–300. https://doi.org/10.1111/j.2517-6161.1995.tb02031.x

Cumming, G. (2014). The new statistics: Why and how. *Psychological Science, 25*(1), 7–29. https://doi.org/10.1177/0956797613504966

Harris, C. R., Millman, K. J., van der Walt, S. J., Gommers, R., Virtanen, P., Cournapeau, D., Wieser, E., Taylor, J., Berg, S., Smith, N. J., Kern, R., Picus, M., Hoyer, S., van Kerkwijk, M. H., Brett, M., Haldane, A., del Río, J. F., Wiebe, M., Peterson, P., . . . Oliphant, T. E. (2020). Array programming with NumPy. *Nature, 585*(7825), 357–362. https://doi.org/10.1038/s41586-020-2649-2

Hong, S., Lin, Y., Liu, B., Liu, B., Wu, B., Zhang, C., Li, D., Chen, J., Zhang, J., Wang, J., Zhang, L., Zhang, L., Yang, M., Zhuge, M., Guo, T., Zhou, T., Tao, W., Tang, R., Lu, X., . . . Wu, C. (2025). Data Interpreter: An LLM agent for data science. In *Findings of the Association for Computational Linguistics ACL 2025* (pp. 19796–19821). Association for Computational Linguistics. https://doi.org/10.18653/v1/2025.findings-acl.1016

Hunter, J. D. (2007). Matplotlib: A 2D graphics environment. *Computing in Science and Engineering, 9*(3), 90–95. https://doi.org/10.1109/MCSE.2007.55

Jiang, Y., Li, D., Deng, H., Ma, B., Wang, X., Wang, Q., & Yu, G. (2026). SoK: Agentic skills—Beyond tool use in LLM agents. *arXiv*. https://doi.org/10.48550/arXiv.2602.20867

McKinney, W. (2010). Data structures for statistical computing in Python. In S. van der Walt & J. Millman (Eds.), *Proceedings of the 9th Python in Science Conference* (pp. 56–61). https://doi.org/10.25080/Majora-92bf1922-00a

Munafò, M. R., Nosek, B. A., Bishop, D. V. M., Button, K. S., Chambers, C. D., Percie du Sert, N., Simonsohn, U., Wagenmakers, E.-J., Ware, J. J., & Ioannidis, J. P. A. (2017). A manifesto for reproducible science. *Nature Human Behaviour, 1*, Article 0021. https://doi.org/10.1038/s41562-016-0021

Nosek, B. A., Ebersole, C. R., DeHaven, A. C., & Mellor, D. T. (2018). The preregistration revolution. *Proceedings of the National Academy of Sciences of the United States of America, 115*(11), 2600–2606. https://doi.org/10.1073/pnas.1708274114

Sandve, G. K., Nekrutenko, A., Taylor, J., & Hovig, E. (2013). Ten simple rules for reproducible computational research. *PLOS Computational Biology, 9*(10), Article e1003285. https://doi.org/10.1371/journal.pcbi.1003285

Schick, T., Dwivedi-Yu, J., Dessì, R., Raileanu, R., Lomeli, M., Hambro, E., Zettlemoyer, L., Cancedda, N., & Scialom, T. (2023). Toolformer: Language models can teach themselves to use tools. *Advances in Neural Information Processing Systems, 36*, 68539–68551. https://doi.org/10.52202/075280-2997

Seabold, S., & Perktold, J. (2010). Statsmodels: Econometric and statistical modeling with Python. In *Proceedings of the 9th Python in Science Conference* (pp. 92–96). https://doi.org/10.25080/Majora-92bf1922-011

Steegen, S., Tuerlinckx, F., Gelman, A., & Vanpaemel, W. (2016). Increasing transparency through a multiverse analysis. *Perspectives on Psychological Science, 11*(5), 702–712. https://doi.org/10.1177/1745691616658637

Sun, M., Han, R., Jiang, B., Qi, H., Sun, D., Yuan, Y., & Huang, J. (2026). LAMBDA: A large model based data agent. *Journal of the American Statistical Association, 121*(553), 1–13. https://doi.org/10.1080/01621459.2025.2510000

Vallat, R. (2018). Pingouin: Statistics in Python. *Journal of Open Source Software, 3*(31), Article 1026. https://doi.org/10.21105/joss.01026

Virtanen, P., Gommers, R., Oliphant, T. E., Haberland, M., Reddy, T., Cournapeau, D., Burovski, E., Peterson, P., Weckesser, W., Bright, J., van der Walt, S. J., Brett, M., Wilson, J., Millman, K. J., Mayorov, N., Nelson, A. R. J., Jones, E., Kern, R., Larson, E., . . . SciPy 1.0 Contributors. (2020). SciPy 1.0: Fundamental algorithms for scientific computing in Python. *Nature Methods, 17*(3), 261–272. https://doi.org/10.1038/s41592-019-0686-2

Waskom, M. L. (2021). seaborn: Statistical data visualization. *Journal of Open Source Software, 6*(60), Article 3021. https://doi.org/10.21105/joss.03021

Wasserstein, R. L., & Lazar, N. A. (2016). The ASA statement on p-values: Context, process, and purpose. *The American Statistician, 70*(2), 129–133. https://doi.org/10.1080/00031305.2016.1154108

Wickham, H. (2014). Tidy data. *Journal of Statistical Software, 59*(10), 1–23. https://doi.org/10.18637/jss.v059.i10

Wilkinson, L., & Task Force on Statistical Inference. (1999). Statistical methods in psychology journals: Guidelines and explanations. *American Psychologist, 54*(8), 594–604. https://doi.org/10.1037/0003-066X.54.8.594

Yao, S., Zhao, J., Yu, D., Du, N., Shafran, I., Narasimhan, K., & Cao, Y. (2023). ReAct: Synergizing reasoning and acting in language models. In *International Conference on Learning Representations*. https://openreview.net/forum?id=WE_vluYUL-X
