#!/bin/sh
# Resume the QTM length-14 run: rerun classes without a result.
cd "$(dirname "$0")/../.." || exit 1
D=results/coset
for f in $D/Q14_*_*.txt $D/QR[0-9]*_*_*.txt; do
  [ -f "$f" ] && awk 'NF==4 {print $1}' "$f"
done | sort -u > $D/doneq.txt
awk 'NR==FNR {d[$1]=1; next} !($1 in d)' \
  $D/doneq.txt $D/allq.txt > $D/restq.txt
echo "remaining: $(wc -l < $D/restq.txt)"
BIN=./coset_q $D/run12.sh 14 QR$(date +%s) $D/restq.txt
