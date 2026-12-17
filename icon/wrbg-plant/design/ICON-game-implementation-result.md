# ICON game implementation result

Implemented on local branch feature/treatment-plant-simulator at icon/wrbg-plant/.
No commit or push. QVCH build/verify framing, UWH scoped work record, isolated
implementation dispatch and independent read-only review were used.

## Delivered and verified

- Portable C89 game, three scenarios, 11 actions, resource accounting, evidence,
  verification, deterministic ticks, bounded audit/trends, restart and handoff.
- Standalone Pascal edition actually executed inside the ICON emulator using
  the already installed Watcom interpreter. All three resolution paths and one
  deferral path passed; invalid action, unknown key and clean exit checked.
- Host C tests: 86,518 assertions, scripted playthroughs, seed boundary checks,
  and address/undefined-behaviour sanitizers passed.
- Four-colour native-resolution host screen previews; these are not guest graphics.
- Source archive and clean 640KB source diskette, with no OS, ROM or compiler.

## Play on the ICON

Attach ICON-game-source.img to the emulated fileserver. On a network workstation
with the existing Pascal installation, type `pascal 2:/plant.pas`, wait for the
editor, then type `run`. Enter one command key and Return. `1` help, `2` plant,
`3` incident, `4` trends, `5` handoff, `6` costs. Pump path: i,s,p,v,d,h.
Use n for next scenario, r to restart, q to exit. Tested with 1MB RAM, QNX2.05b,
SSW4.10.05 and WATCOM Pascal V3.2. The solo fileserver failed to start GKS;
a network workstation worked. Original user disk was not modified.

## Remaining gates

The local image lacks Quantum C and /lib. Compiled native C and integrated guest
SCADA graphics are not delivered or qualified. Host preview graphics are separate
from the running Pascal text game. 512KB, F-keys, trackball and physical ICON tests
remain open. The Pascal edition supports q exit; Ctrl-D/EOF is unqualified.

The reviewed source is in icon/wrbg-plant/.
The supplied source archive includes build instructions and verification records.
