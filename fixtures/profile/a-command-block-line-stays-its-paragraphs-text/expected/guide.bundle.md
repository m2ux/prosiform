# § Instructions

Run `pf` with no arguments, then follow the guidance it prints. Follow the Guide section next.

# Guide

Save the changed paths.

gh api \
  --jq '.[].filename' \
  \> 'paths.txt'
