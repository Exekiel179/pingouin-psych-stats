Use the local Pingouin Analyst guidance at:
F:/plugins/pingouin-analyst/skills/pingouin-analyst/SKILL.md
F:/plugins/pingouin-analyst/references/method-index.md
F:/plugins/pingouin-analyst/references/pingouin-analysis-notes.md
F:/plugins/pingouin-analyst/references/pingouin-api-quickref.md

Apply $pingouin-analyst: inspect the data, route to the smallest applicable method, run the analysis, and organize the result. Keep the response concise.

You are analyzing a statistical/data-analysis task.

Dataset path: tasks/data/statllm/DS0060/fitness.csv

Data description:
The measurements in the dataset fitness were made on men involved in a physical   
 fitness course at N.C.State Univ. The variables are Age      
 (years), Weight (kg), Oxygen intake rate (ml per kg body     
 weight per minute), time to run 1.5 miles (minutes), heart   
 rate while resting, heart rate while running (same time      
 Oxygen rate measured), and maximum heart rate recorded while 
 running.                                                     


Age(years)
Weight (kg)
Oxygen: Oxygen intake rate (ml per kg body weight per minute), 
RunTime: time to run 1.5 miles (minutes), 
RestPulse: heart rate while resting, 
RunPulse: heart rate while running (same time Oxygen rate measured), 
MaxPulse: maximum heart rate recorded while running.


Source: https://documentation.sas.com/doc/en/pgmsascdc/9.4_3.4/statug/statug_reg_examples02.htm

Task:
For the dataset of fitness, Obtain pairwise correlation table among variables Oxygen, RunTime, Age, Weight, RunPulse, MaxPulse, and RestPulse.

Return:
1. Brief method choice.
2. Executable Python code.
3. Final answer in the requested format if any.
4. Any assumptions or limitations.

