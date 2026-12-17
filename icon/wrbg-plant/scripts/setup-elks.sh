#!/usr/bin/env bash
# Native macOS/Linux cross tools; no global compiler or system libc install.
set -euo pipefail
: "${ICON_ELKS_ROOT:=$HOME/code/icon-elks}"
PIN=1bec3c58ef7545abf9a7136b26153f4967ecf730
ELKS_PIN=1f0a9584856526581cc23839402bc990efb1153b
case "$ICON_ELKS_ROOT" in *' '*) echo 'ELKS makefiles need a path without spaces' >&2; exit 1;; esac
if [ ! -d "$ICON_ELKS_ROOT" ]; then
 git clone https://github.com/IGWeb-ca/icon-elks.git "$ICON_ELKS_ROOT"
 git -C "$ICON_ELKS_ROOT" checkout --detach "$PIN"
fi
[ "$(git -C "$ICON_ELKS_ROOT" rev-parse HEAD)" = "$PIN" ] || { echo 'Unexpected icon-elks revision; use a separate pinned checkout' >&2; exit 1; }
if [ ! -d "$ICON_ELKS_ROOT/os/elks" ]; then
 bash "$ICON_ELKS_ROOT/os/elks-icon/get-elks.sh"
fi
cd "$ICON_ELKS_ROOT/os/elks"
[ "$(git rev-parse HEAD)" = "$ELKS_PIN" ] || { echo 'Unexpected ELKS revision' >&2; exit 1; }
source env.sh
cp icon.config .config
# Explicit targets avoid unrelated emulator dependencies.
make -C tools "$CROSSDIR/.binutils.install"
make -C tools "$CROSSDIR/.gcc.install"
make include/autoconf.h
make -C elks/tools/mfs all
make -C elks/tools/mfsck all
make -C elks/tools/elf2elks all
make -C libc all
make -C libc DESTDIR="$CROSSDIR" install
printf '\nReady. Set ELKS_ROOT=%s for build-elks.sh\n' "$PWD"
