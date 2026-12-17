#!/usr/bin/env bash
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
: "${ELKS_ROOT:=$HOME/code/icon-elks/os/elks}"
export PATH="$ELKS_ROOT/cross/bin:$ELKS_ROOT/elks/tools/bin:$PATH"
command -v ia16-elf-gcc >/dev/null || { echo 'Build the ELKS toolchain first; see ELKS.md' >&2; exit 1; }
cd "$ROOT"
mkdir -p build/elks
CORE=(src/game.c src/handoff.c src/trends.c src/scenario_pump.c src/scenario_freshet.c src/scenario_instrument.c)
FLAGS=(-DWRBG_ELKS -melks-libc -mcmodel=small -march=i186 -mtune=i186 -ffunction-sections -fdata-sections -Wl,--gc-sections -Os -Wall -Wextra -Isrc)
ia16-elf-gcc "${FLAGS[@]}" -I"$ELKS_ROOT/../.."/apps/graphics -I"$ELKS_ROOT/../.."/apps/sound -o build/elks/plant "${CORE[@]}" src/icon_graphics.c src/elks_main.c
ia16-elf-gcc "${FLAGS[@]}" -o build/elks/plant-test "${CORE[@]}" tests/test_game.c
ia16-elf-gcc "${FLAGS[@]}" -I"$ELKS_ROOT/../.."/apps/graphics -I"$ELKS_ROOT/../.."/apps/sound -o build/elks/plant-sound-test tests/elks_sound_probe.c
ls -l build/elks/plant build/elks/plant-test build/elks/plant-sound-test
