#!/bin/bash
# Wait for the Study 63 material generation, run the Study 63 base-rate pretest, then the locked Study 62 chain. One API process at a time.
cd .
until grep -q GEN63_DONE outputs/gen_fill63.log 2>/dev/null; do sleep 30; done
export project_RPM=55 project_PAUSE=5 SS_PMC=8
if [ -s results/items63.json ] && [ -s results/fill63.json ]; then
  python scripts/make_pretest63.py > outputs/pretest63.log 2>&1 && \
  ./run.sh scripts/run.py fresh63 pretest63 results/specs_pretest63.json >> outputs/pretest63.log 2>&1
fi
echo PRE63_DONE >> outputs/pretest63.log
./scripts/chain_62.sh
