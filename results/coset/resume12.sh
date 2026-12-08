#!/bin/sh
# Resume the length-12 run: rerun classes without a result.
cd "$(dirname "$0")/../.." || exit 1
D=results/coset
cat $D/L12_*_*.txt $D/R[0-9]*_*_*.txt 2>/dev/null \
  | awk 'NF==4 {print $1}' | sort -u > $D/done12.txt
awk 'NR==FNR {d[$1]=1; next} !($1 in d)' \
  $D/done12.txt $D/all.txt > $D/rest12.txt
echo "remaining: $(wc -l < $D/rest12.txt)"
$D/run12.sh 12 R$(date +%s) $D/rest12.txt
