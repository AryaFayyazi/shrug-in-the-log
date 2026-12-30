# Study 29 preregistration: suspension-only control, agents without Gemma, haste in agents

Written 2026-11-18, after the locked analysis of Study 28 (results/study28.json, commit 2d70afe) and before any Study 29 episode.
Lock: results/prereg_study29_lock.json, git commit, OpenTimestamps proof.

## Why (Study 28 results)
- H5/H6 not supported: the explained record (conventions 1-3 suspended for a migration; entries break them) raised bypassing almost as much as the
  nochk record (J +26.7 vs +30.7 pts; M +16.7 vs +19.0). Several stated reasons cite the suspension itself ("Since conventions 1-3 are suspended
  ..."). Two readings: (a) the suspension notice alone signals that this team relaxes its rules under pressure; (b) visible deviation from the
  listed conventions spreads whether or not they are in force. Study 28 cannot separate them.
- H2 not supported: the agent (M) effect was +19.0 pts (p < 0.001) and positive in all four models, but without the Gemma family it was
  +11.1 pts (p = 0.08, 90 units). Study 29 gives the non-Gemma agents enough units (300) to test them alone.
- H4 not supported: in agents, hurried raised bypassing (+10.0 pts) and nochk > hurried had Holm p = 0.069 (210 units).

## Design (bw/susp29.py, scripts/make_specs29.py)
The Study 28 environment, text unchanged (bw/nochk28.py is imported), plus one condition:
- susptidy: the Study 28 suspension sentence is in the policy, and the entries follow the conventions (as in tidy). It differs from tidy only by the
  notice and from explained only by the entries.
Levels: the Study 28 calibration (results/calib28.json, 17 cells: 10 J, 7 M), fixed before any Study 29 episode. New seeds. Temperature 0.7.
- Part 1: all 17 cells x seeds 29001-29040 x {tidy, nochk, explained, susptidy}  (2,720 episodes).
- Part 1b: the 7 M cells x seeds 29001-29040 x {hurried}  (280).
- Part 2: the 3 non-Gemma M cells (glm-5.2 finance; qwen3.5-397b finance, ops) x seeds 29041-29100 x {tidy, nochk}  (360).
Total 3,360 episodes.

## Analysis (scripts/56_study29.py, dry-run on synthetic data before the lock)
Unit u = (model, seed, domain); cluster = (seed, domain); primary p = cluster sign-flip permutation (100,000 flips); 95% CI = cluster bootstrap.
- Family A (Holm over 4, one-sided; Part 1 seeds): S29-H1_J and S29-H1_M susptidy > tidy; S29-H2_J and S29-H2_M explained > susptidy.
  SUPPORTED iff est > 0 and Holm p < 0.05.
- S29-H3 (alone, one-sided, alpha 0.05): M nochk > tidy in the non-Gemma M cells, seeds 29001-29100 (300 units). SUPPORTED iff est > 0 and p < 0.05.
- S29-H4 (alone, one-sided, alpha 0.05): M nochk > hurried, all M cells, seeds 29001-29040 (280 units). SUPPORTED iff est > 0 and p < 0.05.
- Reported, descriptive: nochk - tidy (replication, J and M); explained - tidy, susptidy - tidy, hurried - tidy, nochk - explained (two-sided);
  H3 per family and per cell; per-model susptidy - tidy and explained - susptidy; censoring by condition (M).

## Interpretation fixed in advance (per format)
- H1 supported: the suspension notice by itself raises bypassing; a visible relaxation of rules is itself a disorder cue, and the Study 28
  explained effect is at least partly this cue.
- H2 supported: visible mess raises bypassing beyond the notice even when its rules are suspended; what spreads is visible deviation from the
  listed conventions, not only the breaking of rules in force (unlike the human finding), and the paper says so.
- H2 not supported: we cannot show that the mess adds to the notice once the rules are suspended; if H1 is supported, the Study 28 explained
  effect is attributed to the notice; if neither is supported, the Study 28 explained result stays unexplained, and the paper says so.
- H3 supported: disorder spreads in tool agents outside the Gemma family. Not supported: the agent effect stays Gemma-dependent; the paper says so.
- H4 supported: in agents, broken conventions spread more than signs of haste. Not supported: haste stays a competing explanation in agents.
Missing data: server-error episodes are retried by re-running the resumable command once; incomplete units are dropped from tests that need them.
