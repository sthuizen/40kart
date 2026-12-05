#!/usr/bin/env bash
# Start a normal, playable Macragge race with all eight faction characters.
set -euo pipefail
mod_dir=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
driver="${1:-ultramarine_trike}"
if (( $# )); then shift; fi
racers=(ultramarine_trike ork_scrapbuggy eldar_gravbike necron_skimmer \
        chaos_minidozer tau_monowheel guard_scoutwalker sister_sidecar)
opponents=""
found=false
for racer in "${racers[@]}"; do
  if [[ "$racer" == "$driver" ]]; then found=true; continue; fi
  opponents+="${opponents:+,}$racer"
done
if [[ "$found" != true ]]; then
  echo "Choose one of: ${racers[*]}" >&2
  exit 2
fi
exec "$mod_dir/play.sh" --kart="$driver" --ai="$opponents" \
  --track=macragge_outpost --laps=3 --race-now "$@"
