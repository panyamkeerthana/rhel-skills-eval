# RHEL Skills Evaluation Framework

Evaluation framework to test how much RHEL skills files  help agents answer RHEL questions better than baseline knowledge alone.

**Note:** This repo contains the evaluation framework and results. The actual skill files being evaluated are not included here.

## How the Evaluation Works

Take a RHEL question. Ask one agent to answer it **with** access to a skill file, and ask another agent to answer it **without** any skill file (baseline only). Grade both answers on a 0-100 scale. Compare the scores.

If the with_skill agent consistently scores higher, the skill file is working. If the scores are similar, the skill file isn't adding value. If with_skill scores *lower*, something's wrong with the skill file.

## Steps

**Step 1: Create evaluations**

Write `evals.json` with questions and grading criteria. Each eval has a prompt (the question) and eval_notes (what a good answer should include):

```json
[
  {
    "eval_id": 0,
    "eval_name": "selinux",
    "prompt": "How do I troubleshoot SELinux denials?",
    "eval_notes": "Should mention ausearch, audit2why, sealert..."
  }
]
```

**Step 2: Generate responses**

For each eval, spawn two agents:
- One reads the skill file before answering (with_skill)
- One uses only its training data (without_skill)
- Both answer the same question

Save responses to:
- `iteration-1/eval-0/with_skill/outputs/response.txt`
- `iteration-1/eval-0/without_skill/outputs/response.txt`

**Step 3: Grade the responses**

Spawn grader agents (using Claude Haiku 4.5 for cost efficiency). Each grader reads the question, the response, and the grading criteria. It scores 0-100 and writes justification to `grading.json`:

- `iteration-1/eval-0/with_skill/grading.json`
- `iteration-1/eval-0/without_skill/grading.json`

**Step 4: Aggregate results**

Run scripts to calculate mean/stddev across all evals:

```bash
# Create metadata files
python3 scripts/create_eval_metadata.py rhel-best-practices-workspace/iteration-1

# Generate benchmark stats
python3 scripts/aggregate_benchmark.py rhel-best-practices-workspace/iteration-1 "rhel-best-practices"
```

This generates `benchmark.json` and `benchmark.md` showing:
- With skill: mean score ± stddev
- Without skill: mean score ± stddev
- Delta: the difference

**Step 5: Improve the skill file**

Create `grading_input.json` with all questions, responses, and criteria:

```bash
python3 scripts/create_grading_input.py rhel-best-practices-workspace/iteration-1
```

Feed it to an analysis agent that identifies gaps and patterns:

```
Read grading_input.json and analyze where with_skill beat without_skill and where it can be improved based on eval_notes.
What needs more detailed instructions?
Write concrete suggestions to improve SKILL.md and save them to grading_output.md.
```

The agent writes concrete improvement suggestions to `grading_output.md`. Use those to update the skill file and run iteration-2 to see if scores improve.

## Scripts

**create_eval_metadata.py** - Reads evals.json and creates eval_metadata.json files for each evaluation directory. Just metadata extraction.

**create_grading_input.py** - Combines all questions, responses, and eval_notes from all evals into one grading_input.json file. Makes it easy to feed everything to an analysis agent.

**aggregate_benchmark.py** - Reads all the grading.json files, calculates mean/stddev/min/max scores for with_skill and without_skill, computes deltas, and outputs benchmark.json and benchmark.md.