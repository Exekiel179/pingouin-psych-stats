Use the local Pingouin Analyst guidance at:
F:/plugins/pingouin-analyst/skills/pingouin-analyst/SKILL.md
F:/plugins/pingouin-analyst/references/method-index.md
F:/plugins/pingouin-analyst/references/pingouin-analysis-notes.md
F:/plugins/pingouin-analyst/references/pingouin-api-quickref.md

Apply $pingouin-analyst: inspect the data, route to the smallest applicable method, run the analysis, and organize the result. Keep the response concise.

You are analyzing a statistical/data-analysis task.

Dataset path: tasks/data/statllm/DS0003/crack.csv

Data description:
The dataset name is crack. 
The variable id gives the id of the observation. 
The variable load is the response, which gives the load amount. 
The varialbe age is a covariate, which gives the age. 
The variable agef is a factor, which treats age as a factor.

Task:
For the crack dataset, do a simple linear regression and plot the result from PROC REG. The response is load and the covariate is age.

Return:
1. Brief method choice.
2. Executable Python code.
3. Final answer in the requested format if any.
4. Any assumptions or limitations.

