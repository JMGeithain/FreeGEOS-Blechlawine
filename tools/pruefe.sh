#!/bin/sh
# Alle Parkplaetze pruefen: gehen sie auf, und bleibt der Verkehr in Fluss?
cd "$(dirname "$0")/.." || exit 1
gcc -O2 -w -o /tmp/level tools/level.c && /tmp/level pruefe < Blech/bllevel.goh || exit 1
gcc -O2 -w -o /tmp/fahren tools/pruefe_fahren.c -lm && /tmp/fahren < Blech/bllevel.goh
