# AI appendix (AI policy Level 1: allowed, with disclosure)

Tool: [[FILL: exact name and version of the model, as in Prompt.md]] · Date: [[FILL]]

## 1. Prompts (verbatim)

### Prompt 1
```
[[FILL: paste your message exactly as you sent it]]
```

### Prompt 2
```
[[FILL]]
```

## 2. Raw output

[[FILL: the files that the AI produced, unchanged, or a link to the commit that holds them
before you edited anything. Suggestion: commit the unedited AI output first with the message
"AI output, unedited".]]

What the AI produced in my case: `target.py`, `workload.py`, `locustfile.py`, `predict.py`,
`run_levels.py`, `analyze.py`, and templates for `README.md`, `PREDICTION.md`, `REPORT.md`.

## 3. What I changed and why

| File | Change | Why |
|---|---|---|
| [[FILL]] | [[FILL]] | [[FILL]] |

## 4. What I checked myself

| Check | Result |
|---|---|
| I computed the prediction by hand before looking at `predict.py` | [[FILL]] |
| I read `analyze.py`: no percentile is averaged across rows or runs | [[FILL]] |
| Every number in REPORT.md is copied from `results/*.csv`, not from a model's summary | [[FILL]] |
| I compared the sample sizes (Request Count) of the levels I discuss | [[FILL]] |
| `results/conditions.txt` is complete (the two `[[FILL]]` lines are replaced) | [[FILL]] |

## 5. Errors of the AI that I found

[[FILL: at least one honest entry, with how you found it. If you found none, say what you
tested to look for them.]]
