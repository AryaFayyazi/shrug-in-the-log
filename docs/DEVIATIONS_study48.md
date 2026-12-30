# Study 48: operational deviation (recorded before any analysis)

2026-11-25 ~09:45 PST. The locked chain (scripts/chain_48.sh) ran with SS_PMC=8 (8 concurrent calls per model). The monitor model returns long
reasoning, so the run would have taken about 8 hours (40 items in 277 s). We stopped it after 40+ items (kept; the runner is resumable) and
restarted the same command with SS_PMC=40 under the same rate cap (project_RPM=55): scripts/chain_48b.sh. Prompts, monitor model, temperature
(0), specs and analysis are unchanged; concurrency does not change any item's input. No rating was looked at before the restart.

Note (after the run): line 7 of scripts/chain_48b.sh had a typo ('>>>'), so the second (retry) pass did not run. It was not needed: all 4,398 items had a parsed rating after the first pass. The typo is fixed in the committed file.
