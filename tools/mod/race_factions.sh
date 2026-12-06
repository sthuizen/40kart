#!/usr/bin/env bash
# Start a normal, playable race on the driver's home track with all eight factions.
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
case "$driver" in
  ultramarine_trike) home_track=macragge_outpost ;;
  ork_scrapbuggy) home_track=ork_scrapyard ;;
  eldar_gravbike) home_track=eldar_spirit_garden ;;
  necron_skimmer) home_track=necron_tombway ;;
  chaos_minidozer) home_track=chaos_warpforge ;;
  tau_monowheel) home_track=tau_orbital_port ;;
  guard_scoutwalker) home_track=guard_supply_depot ;;
  sister_sidecar) home_track=sisters_convent ;;
esac
exec "$mod_dir/play.sh" --kart="$driver" --ai="$opponents" \
  --track="${STK_TRACK:-$home_track}" --laps=3 --no-start-screen "$@"
