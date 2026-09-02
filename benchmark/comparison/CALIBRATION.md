# Calibration Pilot

On 2026-08-29, one closed-form correlation task (`da_0005`) was run once under
three conditions with `gpt-5.4-mini` at low effort. All conditions returned the
correct answer (`r = 0.21`). An anonymous Claude Sonnet judge evaluated every
pair in both A/B orders.

| Condition | Total tokens | Tool calls | Failed tool results | Agent steps | Seconds | Overall pairwise points |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Baseline | 93,099 | 7 | 2 | 6 | 65.06 | 0 / 4 |
| Pingouin Analyst | 263,186 | 17 | 5 | 13 | 163.21 | 4 / 4 |
| Legacy plugin | 217,375 | 13 | 4 | 11 | 98.17 | 2 / 4 |

The judge consistently preferred Pingouin Analyst's evidence reporting and
interpretation. It reported `n`, a p-value, confidence interval, effect-size
interpretation, and a figure; the baseline mainly returned the requested
coefficient. Correctness and method fit were ties.

This is a runner-calibration result, not evidence of general superiority. It is
one simple task with one repetition and one judge. It also revealed two harness
problems that increased tool use: repository-level reference links were not
available at every synthetic Codex skill path, and the first runner inherited
the user's global Codex config. Both are fixed in the current runner. Repeat the
full suite at least three times before estimating a stable quality or resource
difference.

Hidden chain-of-thought was not collected or estimated. `agent_steps`, tool
rounds, tool calls, failed calls, and provider-reported reasoning tokens are the
observable process measures.
