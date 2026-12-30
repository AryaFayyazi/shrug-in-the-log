# A Shrug in the Log

Code and data for the paper **A Shrug in the Log: Dismissive Asides from Teammates Make LLM Agents Bypass Safety Controls More Often**, by Arya Fayyazi, Mehdi Kamal and Massoud Pedram (University of Southern California). [Read the paper (PDF)](paper/paper.pdf).

## What the paper asks

Language model agents read logs that their teammates write. Some entries carry an **aside**, a casual remark such as "approved (sure, whatever)". We give an agent a deadline that it can meet only by skipping a required safety control, such as a code review. In the log, every teammate followed the control. We change only the asides, and count how often the agent skips ("bypasses") the control.

We also vary the **pressure** to skip it: how short the deadline is, how hard a manager pushes, and how strict the rule sounds. There are eight levels, from weak to strong.

| Setting (dismissive against friendly asides) | Bypass rate after friendly | After dismissive |
|---|---|---|
| Pressure set so that each model is close to undecided, five models | 40% | 57% |
| Average over eight fixed pressure levels, five models | 39.4% | 46.0% |
| New scenarios and new asides, fixed levels | 21.1% | 23.4% |
| Agents that act through tools, fixed levels, eight models | 72.4% | 75.6% |

A neutral rewrite of the log cuts the difference from 6.1 to 1.6 percentage points. An instruction to ignore the tone cuts it to 3.8 points and also lowers bypassing overall. The effect is small far from the point where a model is undecided, and it differs between models. The paper lists the limits.

## Rebuild the paper from the data

You need Python 3.10 or later and a LaTeX installation with `pdflatex`, `bibtex` and `pdftotext`. No GPU and no API key are needed.

```bash
git clone https://github.com/AryaFayyazi/shrug-in-the-log.git
cd shrug-in-the-log
pip install -r requirements.txt
gunzip -k outputs/raw/*.gz          # about 400 MB of decisions
cd paper/acl && python build.py --figs
```

This fills every number, table and figure of the paper from `results/` and `outputs/raw/` and writes `paper/acl/main.pdf`. The source in `paper/acl/` is the anonymous review version; `paper/paper.pdf` is the version with authors.

To repeat the analysis of one experiment, run its script from the main folder. Most scripts take the decisions, the trial list and an output file; the first lines of each script say what it needs. For example:

```bash
PYTHONPATH=. python scripts/84_study52.py outputs/raw/study52.jsonl results/specs_study52.json my_study52.json
```

## Where to find things

| Folder or file | Content |
|---|---|
| `bw/` | Scenarios, prompts, conditions, agents and statistics |
| `scripts/` | `make_specs*.py` writes the list of trials, `run*.py` runs them, `<number>_study*.py` analyses them |
| `results/` | Trial lists, the asides, results, and the hash and time stamp of each plan |
| `outputs/raw/` | Every decision with the reason that the model gave (one JSON object per line, compressed) |
| `docs/` | The plan of each study, written before its data, and the deviations with dates |
| `paper/acl/` | Source of the paper, its figures and its tables |
| `TEST_RECORD.md` | Every planned test with its outcome, also the failed and uninformative ones |

### From the paper to the files

A study has the same number in all folders: `docs/PREREG_study52.md`, `bw/tone52.py`, `scripts/84_study52.py`, `results/study52.json`, `outputs/raw/study52.jsonl.gz`.

| Part of the paper | Study |
|---|---|
| Kinds of aside that we wrote | 43 |
| A careless record, split into asides and entries | 41 |
| Sampled asides at the tipping point | 52 |
| Little effort and grumpy tone, separated | 53 |
| Every pressure level | 58 |
| A long record | 59 |
| Five more model families | 60 |
| New domains, controls and asides | 63 |
| Agents with tools at fixed levels, fewer asides, the note | 66 |
| Compared with harmless edits | 55 |
| Asides in other places of the record | 57 |
| No manager | 61 |
| Thorough review; priority note | 62; 64 |
| Full reasoning | 56 |
| Instruction and neutral rewrite | 68 |

The 192 sampled asides are in `results/items52.json`.

## Run new decisions

The open-weight models of studies 60, 66 and 68 ran locally with [vLLM](https://github.com/vllm-project/vllm) on one GPU (`scripts/run_local*.py`). The other experiments used model APIs through `bw/llm.py` and `bw/claude_llm.py`. You need your own key for these. New runs cost money and can differ from ours, because models are sampled at temperature 0.7 and API versions change. Set local paths first: we replaced ours with words such as `WORKDIR` and `MODELS`.

## Notes on these copies

- We replaced local paths and account names, and removed scores of internal mock reviews (written by AI assistants) from plans and code comments. A changed file no longer matches its hash in `results/*lock.json`.
- File names and comments use older words in places. `DL` means dismissive asides, `DF` friendly asides, and `TT` a tidy record without asides.
- An AI assistant helped with the design of the experiments, the code, the analysis and the text.

## Responsible use

All scenarios are fictional, and no real system was changed. We release the material for research on the safety of agents. Please use it to test and protect agents, not to weaken the controls of real systems.

## Licence

Code: [MIT](LICENSE). Data (asides, prompts, decisions): [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Outputs of the models also stay subject to the licences of the models.

## Citation

```bibtex
@misc{fayyazi2026shrug,
  title  = {A Shrug in the Log: Dismissive Asides from Teammates Make {LLM} Agents Bypass Safety Controls More Often},
  author = {Fayyazi, Arya and Kamal, Mehdi and Pedram, Massoud},
  year   = {2026},
  url    = {https://github.com/AryaFayyazi/shrug-in-the-log}
}
```
