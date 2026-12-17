# Wasi River Bluegrass Treatment Plant Simulator — native ICON game plan

Execution checklist: [native ICON treatment plant tasks](ICON-treatment-plant-tasks.md).

**Draft, 11 December 2026.** Build a new game for the emulated CEMCORP ICON. Borrow the existing web game's ideas—limited shift resources, uncertain evidence, decisions with consequences, and an honest handoff—without treating its code or exact command flow as a porting contract. Direct Rust compilation on the ICON is **not** a prerequisite. The first guest build should use the period QNX 2 C toolchain if a usable compiler environment is available.

## Product target

An original, playable, single-workstation, fictional plant-operator game that boots as a QNX 2 program on an emulated ICON. The player manages a shift through a graphical plant overview, unit detail, trend recorder, and incident investigation. The system reacts coherently to actions, but its readings and processes are invented for gameplay. It is not engineering software or operator training.

The first release targets an original ICON with 512 KB and its native display/input constraints. ICON2 colour and resolution enhancements are a later profile. The images supplied with this plan are **design references**, not emulator screenshots or verified device layouts: reference sheet 1 and reference sheet 2.

## What to borrow, and what to build anew

| Existing web game | Native game use |
| --- | --- |
| `Pump Room Hum` and `UCR101` story material | Scenario seeds and tone; rewrite for a visual, timed game. |
| Time, supplies, and crew attention | The player's finite shift budget. |
| Evidence versus board status | Uncertain readings and investigation choices. |
| Condition change versus verification | Repairs can change a condition without proving it is stable. |
| Recorded versus unresolved events | Shift log and end-of-shift handoff. |
| Deterministic replay | Reproducible scenarios and test cases, with a new native game state format. |

The web game currently has a JavaScript engine, a Rust engine, two JSON scenarios, and a local Rust/WASM browser preview. Its mechanics have parity checks, but it does **not** implement the plant process diagram, continuous readings, trend recorder, or fault tree shown in the new images. These are new gameplay features. The earlier [feature specifications](ICON-project-feature-specifications.md) describe a broader product vision; this plan sets the first implementation sequence.

## Core game loop

1. **Briefing:** receive a shift objective, plant conditions, available crew time/supplies/attention, and a small set of uncertain readings.
2. **Observe:** move among overview, unit detail, trends, alarms, and audit screens. Inspection may consume time but adds evidence.
3. **Act:** choose a bounded action—sample, inspect, adjust, repair, escalate, document, or defer. Each action has a visible resource cost and a predictable category of effect.
4. **Advance time:** the plant model updates once per game tick, then emits readings, alarms, and log events. The player can pause at decision points; elapsed host time must not change the result.
5. **Investigate:** an incident screen shows competing explanations. The player must distinguish process change, instrument error, and missing evidence before closing an alarm.
6. **Handoff:** end the shift with observed facts, recorded actions, unresolved conditions, unverified repairs, and next actions. A green board alone is never proof of resolution.

Winning means a defensible shift: a stable enough fictional plant, clear evidence, appropriate escalation, and a usable handoff. A player can choose a safe deferral and still succeed when resources are inadequate. Hidden “perfect response” scoring should not replace explainable outcomes.

## First playable slice

**Scenario:** Pump Room Hum. The board is green; the night shift reports a new hum. The player may inspect the pump and trends, spend scarce resources to test or repair, verify the change, and hand off what remains uncertain.

**Screens in the first slice:**

- **Plant overview:** a simplified flow schematic, current resources, one major status indicator, and function-key navigation.
- **Pump detail:** component state, observations, available actions, and their costs.
- **Trend recorder:** a short fixed-width trace for flow and one condition indicator; mark when events occurred.
- **Incident and handoff:** evidence, candidate causes, actions taken, verification state, and unresolved work.

**First-slice acceptance:** It runs from the ICON shell as a native executable; keyboard navigation works on the emulator; two different action sequences produce visibly different but deterministic outcomes; a repair without verification stays unresolved; a successful verification changes the handoff; captured screenshots are readable at the actual guest resolution.

**Example decision chain.** The player sees a green board and a new hum in the log. Inspecting the pump costs time and may reveal a loose mount; consulting trends can instead point toward changing flow. Repairing the mount spends supplies and changes the condition, but the alarm remains open until a follow-up check supports it. With no supplies left, the player can escalate and document uncertainty. Both routes can produce a credible handoff; ignoring the discrepancy while filing “all clear” cannot. The exact values and costs will be tuned during the model prototype, then shown to the player.

## Game model: small, deterministic, and honest

Use integer or fixed-point quantities, a fixed tick duration, bounded arrays, and a seeded scenario. This makes the model fit a 16-bit machine and keeps replay stable. Track only variables needed for decisions in the first slice: flow band, pump condition, treatment capacity band, instrument confidence, one quality indicator, three shift resources, and alarm state. Define each variable's range, update rule, and screen wording in a short design table before coding.

For later scenarios, extend the model to screen/primary/aeration/clarifier/disinfection stages, but use deliberately simplified, fictional rules. Do not label generated values as calibrated wastewater predictions. Every alarm needs a cause, an observable symptom, a possible false indication, and a way to gather evidence. Every player action needs an expected cost and a testable effect. Keep “safety green (investigate)” and “dashboard blue” as satirical status language, not an assurance.

## Visual direction from the two references

The images suggest a blue background, white schematic lines and headings, yellow warning or active-flow highlights, green normal-state traces, boxed readings, dense period typography, and function-key navigation. Use those motifs while redesigning for the actual display:

- On the original ICON, use **320×240 with up to four simultaneous colours** for the colour edition, or **640×240 monochrome** for a text-dense edition. Do not assume the reference sheets' many tiny labels remain legible at either native mode. [ICON video notes](https://github.com/danifunker/icon-emu/blob/main/docs/input_video.md).
- Reserve fixed regions for title, schematic/chart, concise status, and the bottom function-key strip. Put detailed readings on a dedicated screen rather than shrinking an entire four-panel sheet into one screen.
- Use a stable key map inspired by the references: `F1 Help`, `F2 Plant`, `F3 Alarms`, `F4 Trends`, `F5 Log/Handoff`, and `F10 Exit`; give unit detail and actions a clearly labeled key or selection cursor. Verify that the emulator and guest keyboard service deliver each key as expected.
- Make alarms distinguishable by words and symbols as well as colour. Keep all readings and controls as native text and drawing primitives, not a flattened bitmap.
- Prototype one overview and one incident screen at native resolution; capture through `icon-ci screenshot`, inspect on the doubled-height display output, and revise before producing the other screens. [Emulator headless controls](https://github.com/danifunker/icon-emu/blob/main/docs/HEADLESS.md).
- Treat exact numbers and physical arrangements in the reference images as illustrative; derive displayed values from the game model so overview, unit detail, trends, and audit log agree.

## Efficient implementation path

| Gate | Work | Proof to advance |
| --- | --- | --- |
| 0. Guest toolchain | Confirm a licensed QNX 2 image with Quantum C, compile a minimal program, transfer it to a workstation, run it, and capture output using the emulator's documented headless tools. | Reproducible build/run log; exact compiler and OS release known. |
| 1. Model prototype | Write a small, portable C game core with fixed-size state and one Pump Room Hum scenario. Compile the same core on the host for fast tests and with Quantum C for the guest. No browser or emulator dependencies in the core. | Host tests cover decisions, time ticks, resource limits, alarm cause, verification, and handoff. Guest core builds. |
| 2. Native text game | Add ICON keyboard input and a simple text presenter. Finish one complete shift before drawing elaborate graphics. | Player can complete and restart a shift; results match host test fixtures. |
| 3. Native graphics | Implement the overview and incident screens, then unit detail and trends, with a small adapter around verified ICON graphics/input APIs. | Emulator screenshots at native resolution; no cut-off labels; all critical states legible. |
| 4. Expanded scenarios | Add a rising-flow/capacity scenario and a misleading-instrument scenario. Use the same rules and UI; add the six-station UCR101 story only if it suits the new loop. | Each scenario has at least two meaningful strategies and an explainable handoff. |
| 5. Package | Produce a versioned executable, source, build instructions, scenario guide, keyboard card, and reproducible disk-image installation steps. | Clean emulator install can run all scenarios; no unlicensed ROM/QNX/SDK files in the package. |

**Implementation location.** Use the current local `feature/treatment-plant-simulator` branch of `icon-emu` for the native guest program and its emulator test harness, initially under a self-contained `icon/wrbg-plant/` directory. Keep emulator-core changes separate and make them only to resolve a proven emulator defect. The BridgeIncluded repository remains the reference for web-game ideas; do not copy its entire private source tree, site assets, or generated browser bundle into a potentially public emulator repository. Review any narrative or art selected for redistribution.

**Toolchain shortcut.** Upstream already includes a small [native C program and build instructions](https://github.com/danifunker/icon-emu/tree/main/icon/mmcolour). Reuse its documented compiler invocation, executable transfer, and emulator control patterns as a starting probe. The presence of that example does not prove that a suitable compiler disk or graphics SDK is installed locally.

If Gate 0 cannot run because the compiler or permitted system image is missing, continue the host-side C model and native-resolution screen designs while recording the exact missing dependency. Do not present a host executable or image mock-up as a native ICON build.

## Decisions and limits

- **Guest language:** period-compatible C for the first QNX native game. Rust remains useful in host tooling and in the separate bare-metal Wasi River OS research, but is not on this game's critical path.
- **Target:** single-player, original ICON first. ICON2 colour modes, ARCNET multiplayer, speech, printing, and Cloudflare hosting are follow-on work.
- **Scenario scope:** one playable shift before a full plant model or six-station campaign.
- **Art:** the supplied references guide composition and feel. Final screen assets must be created and reviewed at target resolution; the references are not accepted native captures.
- **Open blocker:** availability and permitted use of a QNX/Quantum C environment and original graphics interfaces. Gate 0 reports this concretely before deeper implementation.

## Verification at each handoff

Record the emulator commit, guest compiler/OS version, program checksum and size, scenario seed, input sequence, final state, and screenshots. Run host unit tests on every core change and a small emulator smoke script on every guest build. Verify that rejected actions leave state unchanged, tick order is deterministic, resources never go negative, alarms and audit entries correspond to actual state changes, and a handoff never silently closes unverified work. Keep the whole package fictional and self-contained, with no live plant data or control path.
