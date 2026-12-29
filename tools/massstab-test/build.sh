#!/bin/bash
# build.sh <repo-ref oder Datei> <zielordner>
mkdir -p $2/dashboard; cd /home/claude/brandschutzkonzepte-rn
rm -rf $2/dashboard/lib; mkdir -p $2/dashboard
if [ -f "$1" ]; then cp "$1" /tmp/_s.html; cp -r dashboard/lib $2/dashboard/; else git show $1:dashboard/index.html > /tmp/_s.html; git archive $1 dashboard/lib | tar -x -C $2; fi
python3 /tmp/vt/build.py /tmp/_s.html $2
