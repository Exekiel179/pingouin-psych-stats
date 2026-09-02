Use the local Pingouin Analyst guidance at:
F:/plugins/pingouin-analyst/skills/pingouin-analyst/SKILL.md
F:/plugins/pingouin-analyst/references/method-index.md
F:/plugins/pingouin-analyst/references/pingouin-analysis-notes.md
F:/plugins/pingouin-analyst/references/pingouin-api-quickref.md

Apply $pingouin-analyst: inspect the data, route to the smallest applicable method, run the analysis, and organize the result. Keep the response concise.

You are analyzing a statistical/data-analysis task.

Dataset path: tasks/data/statllm/DS0004/toxic.csv

Data description:
The dataset name is toxic. 
The variable life is the response, which gives the life. 
The varialbe poison is a factor, which gives the poison type. 
The varialbe treatment is a factor, which gives the treatment type.

Task:
For the toxic dataset, conduct an two-way ANOVA analysis for the respone variable life with respect to factors poison and treatment with interaction.

Return:
1. Brief method choice.
2. Executable Python code.
3. Final answer in the requested format if any.
4. Any assumptions or limitations.

