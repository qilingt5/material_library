#!/bin/bash
SC=/tmp/claude-0/s/924189800458/scratchpad
cd /home/user/material_library/tools
for u in sia si npgcap saam nmaa chndm hmsg nmah aaa; do
  python3 si_stream.py $u $SC/si_$u.jsonl > $SC/si_$u.log 2>&1
done
echo ALLDONE > $SC/si_all.done
