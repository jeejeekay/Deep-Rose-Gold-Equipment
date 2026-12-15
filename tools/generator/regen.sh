#!/bin/bash
# regen.sh <mod id> <branch>: regenerate one branch + README/docs + generator copy.
set -e
MOD=$1; BR=$2
REPO=$(python3 -c "import sys; sys.path.insert(0,'/home/claude/sister'); from mods import MODS; print(MODS['$MOD']['repo'])")
python3 /home/claude/sister/make_sister.py $MOD $BR
python3 /home/claude/sister/readme.py $MOD /home/claude/$REPO
mkdir -p /home/claude/$REPO/tools/generator/tpl
cp /home/claude/sister/{make_sister.py,mods.py,readme.py,retex.py,regen.sh,pullout.py} /home/claude/$REPO/tools/generator/
cp /home/claude/sister/tpl/*.py /home/claude/$REPO/tools/generator/tpl/
mkdir -p /home/claude/$REPO/tools/generator/assets && cp /home/claude/sister/assets/*.png /home/claude/$REPO/tools/generator/assets/
