#!/bin/bash
# usage: gen2.sh <book> "<subject style>" [max_pages]  -- no reference image (it caused repetition); 9 scenes per codex call; skips existing files
B=$1; SUBJ=$2; MAX=${3:-999}
cd "$B/raw" || exit 1
STYLE="coloring book page, PORTRAIT 3:4, very thick bold black outlines, $SUBJ, cute chubby cartoon characters with big friendly eyes, anatomically correct (correct number of legs/arms for the animal, one head, no extra or merged limbs), a SIMPLE background of 2-4 big shapes so the page feels complete but not busy, no shading, no gray, no text, no letters, pure white paper, clean closed lines. Every page a different pose and composition."
mapfile -t L < <(head -n "$MAX" ../scenes.txt)
for ((i=0;i<${#L[@]};i+=9)); do
  todo=$(printf '%s\n' "${L[@]:i:9}" | while read -r l; do [ -f "${l%%:*}" ] || echo "$l"; done)
  [ -z "$todo" ] && continue
  n=$(echo "$todo" | wc -l)
  codex exec --skip-git-repo-check -s workspace-write "Generate $n separate images, one per line below; save each PNG in the current directory with the exact filename given. Style for ALL: $STYLE
$todo" < /dev/null >> ../gen.log 2>&1
  echo "after batch $i: $(ls *.png 2>/dev/null | wc -l) pages" >> ../gen.log
done
echo DONE >> ../gen.log
