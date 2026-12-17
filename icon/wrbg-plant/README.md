# River Keepers development archive

For the playable ICON1 and ICON2 editions, start with [River Keepers](https://github.com/chrisjones77/river-keepers).
This branch preserves early work against icon-emu ad760e3. It changes no emulator code.

* [Original proposals](design/ICON-project-feature-specifications.md), [game plan](design/ICON-treatment-plant-game-plan.md), [tasks](design/ICON-treatment-plant-tasks.md) and [Pascal results](design/ICON-game-implementation-result.md) describe the December 2026 prototypes. References to local media and earlier blockers describe those stages.
* [Game research](design/icon-game-inspiration.md), [character stories](design/character-stories.md) and [adaptive music](design/adaptive-music.md) trace the game's development.
* [Early compiler probes](probes/) predate the [native QNX beaver demo](qnx-demo/). The demo draws, tracks the pointer and speaks. Supply separate development media and use a disposable disk.
* [ELKS notes](ELKS.md) cover the experimental graphical port. From a fresh copy of this directory run the commands below. Setup builds a toolchain in a dedicated, pinned icon-elks checkout. Skip setup if it is already built.

```sh
bash scripts/prepare-source.sh
bash scripts/setup-elks.sh
bash scripts/build-elks.sh
```

Preparation fetches the [original game import](https://github.com/chrisjones77/river-keepers/tree/e6529b3a5feb83b5026b3a296cd40463f4680f6e)
including the Pascal source, shared C frontend, tests and notices. This keeps one authoritative source for the game.
The cross-build produces plant, plant-test and plant-sound-test. Older emulator scripts target specific historical disk layouts and game revisions. A successful cross-build alone does not verify those playthroughs.

No ROM, disk, compiler, guest executable or original reference image is included here.
See the [native QNX skill](https://github.com/chrisjones77/skills/tree/main/icon-qnx-native-c) for the current development workflow.
