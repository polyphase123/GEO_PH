#!/bin/bash
# build each assembly, in parallel; report errors
cad=${CAD:?path of the 3D Builds command line tool}; R=${CAD_ROOT:?folder that holds project/}; export cad R; mkdir -p cadout
one(){ $cad $R/project --only $1.asm --picture cadout/$1.png > cadout/$1.log 2>&1; $cad $R/project --only $1.asm --built cadout/$1.json >> cadout/$1.log 2>&1; }
export -f one; printf '%s\n' "$@" | xargs -P4 -I{} bash -c 'one {}'
for n in "$@"; do echo "== $n"; grep -E "ERROR|FAIL|Fault|part:[0-9]+|asm:[0-9]+" cadout/$n.log | grep -v "separate" | sort -u | cut -c1-330 | head -8; done
