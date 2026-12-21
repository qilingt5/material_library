#!/bin/bash
SC=/tmp/claude-0/s/924189800458/scratchpad
cd /home/user/material_library/tools
for u in fsg saam nmaa hmsg nmafa; do
  python3 si_art.py $u $SC/sia_$u.jsonl > $SC/sia_$u.log 2>&1
done
echo ALLDONE > $SC/sia_all.done
