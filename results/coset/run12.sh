#!/bin/sh
# usage: [BIN=./coset_q] run12.sh LEN TAG INPUT
# per-d1 slack = LEN - d1
L=$1; T=$2; IN=$3; BIN=${BIN:-./coset_new}
for d in 0 1 2 3 4 5 6 7 8 9 10; do
  awk -v d=$d '$2==d' $IN > results/coset/in_${T}_$d.txt
  [ -s results/coset/in_${T}_$d.txt ] || continue
  for w in 0 1 2 3 4 5 6 7; do
    $BIN list $((L-d)) $w 8 \
      results/coset/${T}_${d}_$w.txt \
      results/coset/in_${T}_$d.txt \
      > results/coset/log_${T}_${d}_$w.txt &
  done
  wait
done
echo done
