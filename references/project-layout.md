# Analysis Project Layout

Use this layout for `/pg-analyze` and `/pg-explore`. Create the project inside the current working directory. Choose a short descriptive slug such as `anxiety-pre-post`; if it already exists, add a timestamp or continue in it only when it is clearly the same analysis.

```text
<project>/
├── README.md
├── .gitignore
├── requirements.txt
├── data/
│   ├── raw/
│   └── derived/
├── src/
│   └── analyze.py
├── outputs/
│   ├── tables/
│   └── figures/
└── report/
    └── results.md
```

## File Responsibilities

- `README.md`: research question, variables, source-data location, chosen method, run command, and output map.
- `data/raw/`: unchanged input data copied into the project when practical.
- `data/derived/`: analysis-ready data only when preprocessing creates a meaningful reusable dataset.
- `src/analyze.py`: complete analysis from loading data through saving results. It must run from the project root.
- `outputs/tables/`: CSV or TSV results with unrounded or appropriately precise source values.
- `outputs/figures/`: publication-ready main figures and any method-relevant diagnostic figures. Use stable descriptive filenames such as `fig01_group_distribution.png` and save at sufficient resolution for the requested medium.
- `report/results.md`: complete standalone analysis report generated from the saved tables and figures. It must be understandable without reading console output or the Python script.
- `requirements.txt`: direct runtime dependencies, normally `pingouin`, `pandas`, `numpy`, and plotting packages actually used.
- `.gitignore`: Python caches, local environments, and generated temporary files. Do not ignore the result tables or report by default.

## Creation Rules

- Create all directories even when a particular run produces no figure or derived dataset.
- Do not add workflow states, approval files, audit logs, or an archive hierarchy.
- Do not overwrite an unrelated existing directory.
- Do not modify the source data in place.
- Use relative paths in `src/analyze.py` so the project can be moved.
- Save every table used by the report; prose must be traceable to a table or explicit user-provided statistic.
- In `/pg-explore`, save the complete declared search family, candidate evidence matrix, and all sensitivity results used for candidate labels. Do not save only shortlisted associations.
- Generate at least one informative main figure by default when the supplied data are meaningfully visualizable. A main figure should answer the research question; a Q-Q plot alone does not satisfy this requirement.
- Reference figures from `report/results.md` with paths relative to `report/`, for example `![Figure 1. Group distributions](../outputs/figures/fig01_group_distribution.png)`.
- Run the script before presenting results. If execution is impossible, leave a runnable project and label the report as not yet computed.
- Do not run `git init` inside an existing repository. Outside a repository, initialize Git only when the user asks.
