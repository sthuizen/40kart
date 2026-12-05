#!/usr/bin/env bash
# Start a normal, playable Macragge race with all four faction characters.
set -euo pipefail
mod_dir=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
driver="${1:-ultramarine_trike}"
if (( $# )); then shift; fi
case "$driver" in
  ultramarine_trike) opponents=ork_scrapbuggy,eldar_gravbike,necron_skimmer ;;
  ork_scrapbuggy) opponents=ultramarine_trike,eldar_gravbike,necron_skimmer ;;
  eldar_gravbike) opponents=ultramarine_trike,ork_scrapbuggy,necron_skimmer ;;
  necron_skimmer) opponents=ultramarine_trike,ork_scrapbuggy,eldar_gravbike ;;
  *) echo "Choose ultramarine_trike, ork_scrapbuggy, eldar_gravbike or necron_skimmer." >&2; exit 2 ;;
esac
exec "$mod_dir/play.sh" --kart="$driver" --ai="$opponents" \
  --track=macragge_outpost --laps=3 --race-now "$@"
