# Skill Capability Comparison

This benchmark compares analysis capability, not software stability. It runs the
same data-analysis task with the same model and tool access under three
conditions:

- `baseline`: the target plugin is not loaded; ordinary host capabilities remain
available in every condition.
- `pingouin_analyst`: the current plugin is loaded and its namespaced main skill
  is invoked directly in `analyze` mode.
- `legacy_plugin`: the multi-skill predecessor is exported from commit
  `fad1b71`, loaded as a plugin, and its namespaced main skill is invoked.

The legacy condition is the primary "other skill" comparison because it solves
the same problem and differs mainly in skill architecture. A different plugin
can be supplied with `--competitor-plugin` and `--competitor-command`.

## Design

Use at least three repetitions per task. Within each repetition, condition order
is deterministically shuffled. Each run gets an isolated working directory and
a copied input dataset. Every condition is explicitly asked for the same compact
analysis workspace (`analysis/src`, machine-readable tables, and
`analysis/report/results.md`) so shorter output is not mistaken for efficiency.
Keep these fixed across conditions:

- model and effort;
- task text and requested deliverable;
- tool allowlist and permission mode;
- input data;
- per-run budget.

The runner ignores the user's Codex config so global plugins, MCP servers,
hooks, and notification commands cannot leak into a condition. It carries over
only the selected model-provider connection fields needed to reach a custom
provider. Authentication is copied into each isolated home.

Do not interpret hidden chain-of-thought as a measurable variable. The runner
records only observable trajectory structure:

- API-reported input, cache, and output tokens;
- API-reported reasoning-output tokens when the provider exposes them;
- cost and wall-clock time;
- assistant steps, exposed reasoning blocks, and tool rounds;
- tool calls, unique tools, failed tool results, and identical repeated calls;
- created artifact count and bytes.
- exact-answer score when the source task provides machine-readable gold labels.

`reasoning_blocks` may be zero when a provider does not expose them. It is not a
count of latent "thought paths." `agent_steps`, `tool_rounds`, failures, and
repeated calls are the reproducible process proxies.

Exact-answer scores are an objective quality anchor for closed-form tasks. They
do not replace pairwise judging of method fit, interpretation, and usefulness.

## Soft Evaluation

Final answers and readable artifacts are bundled, scrubbed of condition names,
and compared anonymously in every pair:

- baseline vs. Pingouin Analyst;
- baseline vs. legacy plugin;
- Pingouin Analyst vs. legacy plugin.

The judge assigns `A`, `B`, or `tie` for:

1. numerical and factual correctness;
2. method and design fit;
3. evidence and statistical reporting;
4. interpretation and calibration;
5. usefulness and completeness;
6. overall preference.

Each pair is judged in both presentation orders by default. A win is 1 point, a
tie is 0.5, and a loss is 0. Aggregate quality and resource use remain separate;
the scorer does not hide an arbitrary quality-token tradeoff inside one number.

## Run

Codex CLI is used for task execution because isolated `CODEX_HOME` directories
provide capability isolation and JSONL usage telemetry. The benchmark invokes
the namespaced main skills instead of public command wrappers so command
frontmatter cannot override the model selected for the experiment. Claude Code
is used only as an independent, tool-free pairwise judge; judge identity and
version are recorded separately from the task runner.

```bash
codex login

python3 benchmark/scripts/run_skill_comparison.py \
  --model gpt-5.4-mini \
  --effort medium \
  --repeats 3
```

Run a small pilot first:

```bash
python3 benchmark/scripts/run_skill_comparison.py \
  --model gpt-5.4-mini --repeats 1 --limit 2
```

The runner is resumable: completed condition/task/repetition cells are skipped.
Use the printed run directory for judging and scoring:

```bash
python3 benchmark/scripts/run_pairwise_judge.py \
  benchmark/comparison/runs/<run-id> \
  --model sonnet --passes 2

python3 benchmark/scripts/score_skill_comparison.py \
  benchmark/comparison/runs/<run-id>
```

For an external competitor plugin:

```bash
python3 benchmark/scripts/run_skill_comparison.py \
  --conditions baseline,pingouin_analyst,competitor \
  --competitor-plugin /path/to/plugin \
  --competitor-command /its-command \
  --model sonnet --repeats 3
```

## Outputs

The run directory contains raw traces, stderr, isolated workspaces, a run log,
blind judge records, and these summaries:

- `metrics.csv`: one row per run with hard metrics;
- `hard_summary.csv`: condition means and completion rates;
- `paired_differences.csv`: matched hard-metric differences;
- `paired_summary.csv`: task-clustered mean differences and bootstrap intervals;
- `pairwise_scores.csv`: every anonymous criterion decision;
- `soft_summary.csv`: pairwise points and win rates by condition;
- `judge_order_consistency.csv`: agreement after reversing A/B presentation;
- `judge_metadata.json`: judge model, effort, CLI version, passes, and budget;
- `summary.md`: concise report with limitations.

Report model name, exact plugin commits, task IDs, repetitions, failures, and
judge model with every result. Do not claim general superiority from a single
model, one judge, or fewer than three repetitions.
