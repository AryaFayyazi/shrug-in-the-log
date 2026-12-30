#!/bin/sh
# Study 53 item pool (second procedure), then Study 54 filler texts; sequential, one Adaption process at a time.
cd .
./run.sh scripts/gen_items53b.py > outputs/gen_items53b.log 2>&1; echo "items53b exit $?" >> outputs/gen_items53b.log
./run.sh scripts/gen_fill54.py > outputs/gen_fill54.log 2>&1; echo "fill54 exit $?" >> outputs/gen_fill54.log
