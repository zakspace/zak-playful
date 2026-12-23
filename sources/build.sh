#!/bin/sh
# Builds the released TTFs from the UFO sources.
set -e
cd "$(dirname "$0")"
rm -rf ../fonts && mkdir -p ../fonts/ttf
for s in Light Regular Medium SemiBold Bold Black; do
  fontmake -u ufo/ZakPlayful-$s.ufo -o ttf --no-production-names --output-path raw.ttf --verbose ERROR
  python3 finish.py raw.ttf ../fonts/ttf/ZakPlayful-$s.ttf
done
rm -rf raw.ttf master_ttf instance_ufo
