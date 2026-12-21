#!/bin/bash
SC=/tmp/claude-0/s/924189800458/scratchpad
cd /home/user/material_library/tools
for u in nmah hmsg chndm saam nmaa npg; do
  python3 si_topic.py $u $SC/sit_$u.jsonl > $SC/sit_$u.log 2>&1
done
echo ALLDONE > $SC/sit_all.done
