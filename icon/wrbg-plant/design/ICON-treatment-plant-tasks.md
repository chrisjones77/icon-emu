# Native ICON Treatment Plant Simulator — tasks

**Working plan, 11 December 2026.** Based on the [game plan](ICON-treatment-plant-game-plan.md). Target: original ICON, QNX 2, single-player, period-compatible C. The first milestone is a playable *Pump Room Hum* shift. The supplied visual reference 1 and visual reference 2 guide screen composition; they are not native screenshots. Direct Rust on the guest is outside this task sequence.

**Target branch:** local `feature/treatment-plant-simulator` in `icon-emu`, currently at `ad760e3`. Proposed new files live under `icon/wrbg-plant/`. The BridgeIncluded web game is idea and story reference, not code to copy wholesale. Implementation status updated 11 December 2026; see [result](ICON-game-implementation-result.md). Native C and integrated guest graphics remain blocked. The Pascal alternative passed actual guest gameplay checks.

## Phase 0 — Prove the native build path

- [x] **T001** Record branch, emulator commit, available ROM/QNX media, compiler version, and redistribution status in `icon/wrbg-plant/docs/target-baseline.md`; keep proprietary media outside Git.
- [ ] **T002** Reproduce the upstream `icon/mmcolour/README.md` compiler procedure with a minimal new program in `icon/wrbg-plant/probes/hello.c`; document the exact transfer, compile, and launch commands in `icon/wrbg-plant/probes/README.md`.
- [ ] **T003** Capture guest text output and a screenshot from T002 with `icon-ci` and record executable size, checksum, OS release, and result in `icon/wrbg-plant/probes/hello-result.md`.
- [x] **T004** If T002 is blocked, record the missing compiler, SDK, or usable system image and a lawful acquisition/qualification route in `icon/wrbg-plant/probes/hello-result.md`; continue host-side design without claiming native execution.

**Gate:** T002–T003 pass before guest integration. T004 is conditional; it records a blocker, not success.

## Phase 1 — Design one playable shift

- [x] **T005** Define the player's objective, shift length, available actions, resource costs, two viable strategies, failure conditions, and handoff rules for *Pump Room Hum* in `icon/wrbg-plant/docs/gameplay.md`.
- [x] **T006** Define ranges, integer scales, tick order, initial values, update rules, alarm causes, and evidence reliability for the small fictional model in `icon/wrbg-plant/docs/model.md`; keep displayed numbers consistent across screens.
- [x] **T007** Write the first scenario as bounded static data and narrative strings in `icon/wrbg-plant/src/scenario_pump.c`; review all copied or adapted WRBG text for publication rights and fictional framing.
- [ ] **T008** Draw original-ICON-size wireframes for overview, pump detail, trends, and incident/handoff in `icon/wrbg-plant/docs/screens.md`; specify 320×240 colour and 640×240 monochrome compromises, text budgets, and the F-key map.

**Gate:** A reviewer can play through the scenario on paper, explain why each alarm appears, and read every proposed screen at its intended native resolution.

## Phase 2 — Implement and exercise the portable game core

- [x] **T009** Create bounded state, action, event, and scenario types in `icon/wrbg-plant/src/game.h`; use a C subset accepted by the qualified guest compiler and host C compiler.
- [x] **T010** Implement initialization, deterministic ticks, action validation, and resource accounting in `icon/wrbg-plant/src/game.c`; reject unaffordable or invalid actions without changing state.
- [x] **T011** Implement condition, instrument, evidence, verification, alarm, and audit transitions in `icon/wrbg-plant/src/game.c`; keep the event order fixed for replay.
- [x] **T012** Implement end-of-shift outcome and handoff projections in `icon/wrbg-plant/src/handoff.c`; distinguish observed, recorded, changed, verified, deferred, and unresolved facts.
- [x] **T013** Add focused host tests in `icon/wrbg-plant/tests/test_game.c` for the two intended strategies, no-supplies deferral, false-green board, repair without verification, resource bounds, and rejected actions.
- [x] **T014** Add a host build/check command in `icon/wrbg-plant/Makefile` and record deterministic command sequences and expected final state in `icon/wrbg-plant/tests/fixtures/`.

**Gate:** Host tests pass from a clean checkout; identical seed and actions produce identical events, readings, and handoff. No browser, filesystem, or real-time clock is required by the core.

## Phase 3 — Get the game playable on ICON text I/O

- [ ] **T015** Implement a minimal QNX 2 input/output adapter and keyboard map in `icon/wrbg-plant/src/icon_text.c`, using only APIs confirmed by T002 and the available SDK.
- [ ] **T016** Connect the adapter, game core, and scenario in `icon/wrbg-plant/src/main.c`; provide briefing, inspect, act, advance, handoff, restart, and exit flows.
- [ ] **T017** Document the guest build in `icon/wrbg-plant/README.md`; compile and run the complete text game in the emulator, then save the executable size, checksum, transcript, and input sequence in `icon/wrbg-plant/tests/native-smoke.md`.

**Engineering prototype gate:** A player completes a *Pump Room Hum* shift on the emulated ICON. T017 is the first native gameplay proof, even before graphics.

## Phase 4 — Build the four graphical screens

- [ ] **T018** Qualify a minimal graphics and keyboard API probe in `icon/wrbg-plant/probes/graphics.c`; capture its actual ICON screenshot and record compiler/linker details in `icon/wrbg-plant/probes/graphics-result.md`. If the SDK surface is unavailable, report the exact gap before choosing a lower-level drawing route.
- [ ] **T019** Implement a narrow drawing adapter in `icon/wrbg-plant/src/icon_graphics.c` and declarations in `icon/wrbg-plant/src/icon_graphics.h`; centralize palette, text, lines, boxes, focus, and screen switching.
- [ ] **T020** Implement the plant overview and pump/unit detail in `icon/wrbg-plant/src/screens.c`, showing state-derived readings, resources, current alarms, action costs, and F-key navigation.
- [ ] **T021** Implement a bounded trend ring buffer and trend screen in `icon/wrbg-plant/src/trends.c`; plot only values produced by game ticks and mark incident times.
- [ ] **T022** Implement incident investigation, audit, and handoff screens in `icon/wrbg-plant/src/screens.c`; show competing explanations, evidence status, unverified repairs, and next-shift work without relying on colour alone.
- [ ] **T023** Add a headless emulator capture script in `icon/wrbg-plant/tests/capture.sh`; review overview, unit, trend, and incident screenshots at guest resolution and revise clipping, contrast, key labels, and state consistency.

**First visual-game gate:** T020–T023 pass in the emulator with a complete *Pump Room Hum* playthrough. Screens may simplify the supplied concept art, but all important values must be legible and internally consistent.

## Phase 5 — Add breadth after the first shift works

- [x] **T024** Add a rising-flow/capacity scenario in `icon/wrbg-plant/src/scenario_freshet.c`, using the same engine with at least two defensible strategies and an alarm that responds to model state.
- [x] **T025** Add a misleading-instrument scenario in `icon/wrbg-plant/src/scenario_instrument.c`, where direct evidence can disagree with a green board; avoid a hidden single correct answer.
- [x] **T026** Extend `icon/wrbg-plant/tests/test_game.c` and `icon/wrbg-plant/tests/capture.sh` to cover both scenarios, resource exhaustion, alarm escalation, handoff, and screen consistency.

**Gate:** Each scenario can be completed in the emulator, produces distinct outcomes from different decisions, and ends with an explainable handoff.

## Phase 6 — Prepare a reviewable native package

- [x] **T027** Document installation, launch, controls, scenario selection, known limits, and the fictional/non-operational status in `icon/wrbg-plant/README.md` and `icon/wrbg-plant/docs/player-guide.md`.
- [x] **T028** Add a reproducible disk-image packaging procedure in `icon/wrbg-plant/tools/package.sh`; exclude ROM, QNX, compiler, private media, and other third-party files unless their redistribution rights are established.
- [x] **T029** Record final host test results, guest build log, executable checksum/size, screenshots, and emulator revision in `icon/wrbg-plant/docs/verification.md`; review source/art rights and package contents before any publication decision.

**Package gate:** A clean, appropriately provisioned emulator can install and run the package from documented steps. Publication or pushing a fork is a separate decision; this task list does not authorize either.

## Dependencies and execution order

```text
T001 → T002 → T003 → T015–T017 → T018–T023 → T024–T029
             ↘ T004 only if blocked
T005–T008 → T009–T014 ↗
```

T005–T008 can proceed while the toolchain is being qualified. Model tests can run on the host even if the guest compiler is unavailable. T018 graphics qualification can begin once the native compiler and input path are proven, but graphical screen implementation waits for the first complete text playthrough. The first reviewable visual game is T001–T023; T024–T029 add scenario breadth and packaging.

Guest delivery adaptation: T015–T017 have a working Pascal text alternative; their compiled-C requirements remain open. T019–T023 have host preview implementations, not accepted native graphics. T028 packages source media for the installed interpreter, not a compiled C executable.
