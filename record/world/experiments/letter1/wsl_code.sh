#!/bin/sh
# The code replay inside WSL Ubuntu (the tree is read natively): python3 -I replay_code.py <tree> <N> <min occ> <seed> <manifest> <out>
cd /mnt/f/FROM_CLAUDE/RSOS-Multimodal-World/experiments/letter1 && python3 -I replay_code.py /usr/lib/python3.14 "$1" 200 "$2" TREE_MANIFEST_py314.json "$3"
