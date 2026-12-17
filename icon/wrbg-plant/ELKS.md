> Historical field notes. Disk names, controls and measurements below span several earlier builds. See [archive scope](README.md) before use.

# ELKS graphical edition

This edition runs the C game core on ELKS with the icon-elks BIOS. It uses a
separate disk from the QNX/Pascal edition. All plant values and outcomes are
fictional gameplay, not treatment-process calculations or operator training.

## Play

Create a **Solo ICON** network in icon-emu and select a writable copy of
`WRBG-Plant-ELKS.img`. Use the Rel 2.11 ROM and 512 KB RAM (the tested setup).
The app's QNX-only solo preparation may report that it cannot prepare this disk;
the ELKS disk is already bootable. Log in as `root` (no password), then run:

```
./plant
```

Actions use single keys without Enter. `1` opens help; `a` lists action costs.
`2` plant, `3` incident, `4` trends, `5` handoff log, `6` unit details.
`i` inspect, `s` sample, `p` repair, `c` capacity adjustment, `k` calibrate,
`v` verify, `e` escalate, `d` document, `f` defer, `h` end shift, `w` wait.
`r` restarts, `n` cycles the three scenarios, and `q` returns to the shell.
`./plant 0`, `./plant 1`, and `./plant 2` select a scenario; optional second
argument is a deterministic seed from 0 to 996.

The game is installed on the fileserver console / Solo ICON. The release's
nearly full embedded workstation floppy is preserved unchanged, so network
workstations do not yet have the game. ICON2 is not a tested delivery target.

## Build on macOS or Linux

Prerequisites: Git, a host C/C++ compiler, Make, wget, Python 3, standard Unix
build tools. On macOS, install Xcode command-line tools first. Upstream ELKS
has Apple Silicon host patches; WSL is not required for this game build.
Use a path **without spaces** for the toolchain because of upstream Makefiles.

```
bash scripts/prepare-source.sh
bash scripts/setup-elks.sh
bash scripts/build-elks.sh
```

The default toolchain lives in `$HOME/code/icon-elks/os/elks/cross`, with ELKS
libc installed into that same prefix. There is no global compiler/libc install.
`ICON_ELKS_ROOT` selects the checkout for setup; `ELKS_ROOT` selects its
`os/elks` directory for the game build. Setup pins icon-elks to
`1bec3c58ef7545abf9a7136b26153f4967ecf730` and ELKS to
`1f0a9584856526581cc23839402bc990efb1153b` plus the ICON patch.

Download `LEXICON-ELKS-fileserver.img` from
https://github.com/IGWeb-ca/icon-elks/releases/tag/v0.2.1 and retain the original.
Then create a new image (the packager rejects existing output paths):

```
python3 scripts/package-elks.py /path/to/LEXICON-ELKS-fileserver.img dist/WRBG-Plant-ELKS.img
python3 scripts/test-trackball.py dist/WRBG-Plant-ELKS.img evidence/trackball-school
```

Check the local emulator, ROM and mfs paths in test-trackball.py before use. It uses a disposable
copy, boots the real emulator, runs the cross-compiled core test, enters each
scenario's keys, captures guest screens, saves the disk and extracts result
files for assertions. PPM screenshots are the actual guest display.

## Implementation

`src/elks_main.c` supplies the event loop and extra screens. It blits the
existing 19,200-byte, LSB-first framebuffer to the BIOS-provided far-memory
back page and flips pages. The compact 5x7 game font stays unchanged.
The palette is dark blue, white, yellow and green. Game time advances only
on accepted actions, so host speed and rendering speed do not alter outcomes.

The compiler uses the ELKS small memory model: separate 64 KB code and data
segments. Game state is static; no heap is needed by the core. `plant-test`
runs the same deterministic rule checks on the target ABI, and the assertion
counter is an unsigned long so it cannot overflow a 16-bit int.

## Source and licensing

The graphics header is MIT-licensed; the build reads headers from the pinned icon-elks checkout. The base disk contains ELKS GPL-2.0 kernel code and other
components with their own licences. Preserve the upstream notices and source
references when sharing a derived image:

- https://github.com/IGWeb-ca/icon-elks/tree/v0.2.1
- https://github.com/ghaerr/elks/tree/1f0a9584856526581cc23839402bc990efb1153b
- https://github.com/IGWeb-ca/icon-elks/blob/v0.2.1/os/elks-icon/icon.patch

No QNX system software is added to this disk. The emulator supplies the ICON ROM.

## River Keepers graphical edition

The map now has four visitable workstations. Use **[ / ]**, **left/right arrows**,
or **Tab** to choose a station; **Enter / Space** visits it. In a workstation,
choose a tool the same way and press Enter / Space to use it. **2** returns to
the map; **M** toggles cosmetic animation. Costs and blocked-action explanations
are displayed before use. Existing direct action shortcuts still work.

Finish each of the three missions with a defensible handoff to collect its badge.
An honest, supported deferral counts too. Badges last for this process only;
R/N keep them, while Q exits and clears them.

The new disk is `dist/WRBG-River-Keepers-ELKS-v2.img`. The earlier disk is preserved.
See `docs/icon-game-inspiration.md` for the historical sources and design choices.

## Speaker sound edition

Use `dist/WRBG-River-Keepers-Sound-ELKS.img`. Enable the emulator window's
**Sound** control to hear the ICON speaker. In the game, **B** toggles sound
(default on). Sound preference survives mission changes/restarts within the
process. Visual messages remain sufficient to play muted.

Short original cues mark station/tool selection, inspection/sampling, machinery
changes, rejected actions, successful or failed verification, verified handoffs,
responsible deferrals and incomplete endings. There is no continuous background
hum. Each phrase takes 40–240 ms and does not spend simulation time. The speaker
is silenced after each phrase, on mute, on normal exit and on handled termination
signals. Forced termination such as SIGKILL cannot execute application cleanup.

The implementation uses upstream `icon-sound.h` and ELKS `KIOCSOUND`, not PC
speaker port assumptions. `plant-sound-test` checks Solo ICON speaker-bit edges
with a 220 Hz tone, including silence before and after. This is driver evidence,
not a listening review: the headless emulator cannot capture ICON speaker audio.

## One-bit bluegrass edition

`dist/WRBG-Bluegrass-ELKS-v2.img` adds **Clarifier Breakdown**, an original 16-bar
G-major tune: G/C/D changes, alternating low notes, high drones and rolling
arpeggios on a single square-wave speaker voice. It loops by default.
**T** toggles music independently; **B** is master mute for music and cues.
Turning music off leaves action effects available. Neither toggle advances the
game. Music preferences survive mission changes for the current process.

The score uses 242 ms eighth-notes (approximately 124 BPM), with 165 ms gates
for a plucked effect. The nonblocking sequencer uses guest wall time, skips
missed notes if drawing runs late, and yields to short action cues before
resuming at the next note. Actual cadence depends on guest rendering and
scheduling; this is not a multi-voice synthesizer or a recorded banjo.

`src/bluegrass.h` is the shared score. Generate a synthetic mono square-wave
preview with `python3 scripts/preview-bluegrass.py /path/to/preview.wav`.
That WAV is generated from the score, not recorded from the emulator.

Drawing and framebuffer copying periodically service the music clock to avoid
long notes during full-screen updates. The output download is named
`WRBG-Bluegrass-ELKS.img` and contains this revised build.

## Graphics-first edition

`dist/WRBG-Animated-ELKS.img` replaces the dashboard-like main screens with a
plant landscape, a walking beaver, moving river and pipe flows, larger rotating
pump, rising bubbles, paired sample vessels, a clipboard and trophy/confetti
endings. The four tools at each workstation now use icons and short labels.

Controls are unchanged: [/] or arrows select, Enter/Space visits or acts, 2
returns to the map. The compact header is mission / T time / A attention /
S supplies / C crew. Tool costs use the same abbreviations. Exact blocked-action
reasons still appear. 1 opens help; A lists full costs; 3 shows investigation;
4 shows trends; 5 on the completion screen opens the detailed handoff log.
B/T/M toggle sound/music/motion. All three choices are shown at the bottom.

The ELKS display copy uses a single 80186 word transfer to the BIOS-provided
backbuffer segment. Filled shapes write packed pixels in spans. Host tests keep
the portable display copy. Idle animation never advances the simulation.

## Trackball classroom edition

Current image: `dist/WRBG-Plant-ELKS.img`, delivered as
`WRBG-Trackball-School-ELKS.img`. Click buildings and tools with the trackball
and left ACTION button. Use the bottom bar for map, help, grade mode, music and
quit. Right ACTION/Escape cancels a task. The same game is playable with arrows
and Space; ICON keypad arrows require Cursor Lock.

LOOK, SAMPLE, REPAIR, BOOST, MATCH and TEST now require activities before their
actions take effect. Existing letter shortcuts open these activities too.
Mistakes and cancellations do not spend resources. Successful actions retain
the original time/resource rules and verification requirements.

See [the classroom guide](docs/classroom-guide.md) for learning objectives,
control options, grade modes, science references and the distinction between
fictional challenges and real wastewater treatment.

Validation: `make check check-elks-ui elks`;
`python3 scripts/test-trackball.py IMAGE evidence/trackball-school`.
`--smoke` tests one pointer-only mission; `--extras-only` checks cancellation,
keyboard arrows, right ACTION, master mute and the water tour. The earlier
`test-elks.py` is retained for pre-challenge images; its shortcut playthroughs
are intentionally no longer valid for the school edition.

## Animated WRBG title and adaptive station score

`make check check-elks-ui elks` builds the current C89 edition. The new title is
procedural four-colour ICON artwork based on the retro-dtp Print Shop concept;
see `docs/title-design/` and `docs/adaptive-music.md`. The map and four stations
have distinct original speaker parts. Observed problems, active skill tasks,
changes awaiting verification and endings alter pacing and phrasing at bar
boundaries. B/T remain the mute controls.

Current packaged disk: `dist/WRBG-Adaptive-Title-ELKS.img`. The reproducible
actual-speaker demonstration uses `docs/demos/adaptive-title-events.json` with
`tools/demo-recorder`. It includes a completed pump mission and all station tunes.

## Detailed beaver and note-driven picking

The current tested disk is `dist/WRBG-Beaver-Picking-v7-ELKS.img`. See `design/beaver-title.md` for source, hardware limits, memory/performance changes and emulator evidence. Previous disk revisions are preserved; the earlier experimental v1-v3 memory builds are not release candidates.

## River revue

Latest tested disk: `dist/WRBG-River-Revue-v2-ELKS.img`. Click the beaver or press J for another act. See `docs/river-revue.md` for features and measured performance.

## Gameplay learning revue

Latest edition: `dist/WRBG-Learning-Revue-v4-ELKS.img`. Station companions,
challenge progress animations and ascending musical cues extend the title's
revue into gameplay. See `docs/gameplay-revue.md`. The build uses `-march=i186`
and linker section garbage collection to fit the expanded game in the original
512 KB test environment.

## Large character and story edition

Latest disk: `dist/WRBG-Character-Stories-v4-ELKS.img`. Larger expressive station
portraits and six progress-driven visual stories retain the previous controls
and learning rules. See `docs/character-stories.md` and the two-mission recording
plan `docs/demos/character-stories-events.json`.
