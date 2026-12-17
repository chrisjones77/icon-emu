# ICON project: feature specifications

**Status:** Draft from the ICON emulator project conversation, 10 December 2026. These are proposed features and acceptance criteria, not claims of completed software. The user explicitly requested a native Wasi River OS and then required that OS to be written in Rust. The QNX application, SDK tools, cloud cluster, and graphics workbench were discussed as separate projects; their proposed implementation languages were not all changed by that Rust requirement.

**Reference baseline:** [`danifunker/icon-emu`](https://github.com/danifunker/icon-emu), fetched locally as `upstream/main` at `8c370d7` on 10 December 2026. The existing checkout is `icon-emu`, with clean `main` four commits behind upstream. No project fork was created or merged.

## Shared product boundaries

1. Target the ICON's actual emulated hardware and period software interfaces when claiming a *native ICON* feature. A themed web page alone does not qualify.
2. Distinguish three runtime profiles: **QNX native application** (QNX 2 present), **Wasi River OS/86** (its own kernel, no QNX runtime), and **host/cloud tooling** (modern software outside the guest). Every build and test report names its profile.
3. Treat the emulator as a development and verification platform. Physical ICON compatibility is an objective requiring separate hardware testing, not an automatic consequence of emulator success.
4. Keep ROM, QNX, original SDK, disk image, and other third-party rights separate from the emulator's source license. Do not publish proprietary images or compiler components without a documented right to do so. [Upstream licensing note](https://github.com/danifunker/icon-emu#license).
5. Label all treatment-plant material as fictional training/satire. It is not a calibrated wastewater model, safety system, or operating guidance.

## SPEC 01 — Reproducible emulator baseline and project layout

**Goal.** Establish one known emulator revision and test environment so subsequent native and cloud features can be compared against it.

**Requirements.**

- Record upstream commit, local branch, remotes, available ROM/system images, license provenance, and build commands. Preserve local changes before any integration.
- Build the Rust CLI and run the upstream test suite on the development host. Record exact command, result, and emulator revision.
- Demonstrate a headless boot, a screenshot, keyboard or trackball input, and controlled emulated time using documented `icon-cli`/`icon-ci` interfaces where legally usable media is available. [Headless reference](https://github.com/danifunker/icon-emu/blob/main/docs/HEADLESS.md).
- Keep upstream-compatible emulator changes in a clearly identified branch or fork only if changes become necessary. A separate repository for guest software and a separate one for cloud orchestration are proposed, not yet created.

**Acceptance.** A new developer can reproduce the same boot and captured screen from documented inputs, or receives a precise missing-media/rights report. The baseline does not require merging upstream.

## SPEC 02 — LEXICLOUD: hosted ICON cluster

**Goal.** Let a user operate a network of emulated ICON workstations and a shared LEXICON in a browser.

**Initial scope.** One isolated classroom with one fileserver and two workstations. Boot, power, reset, keyboard, trackball, display, disk state, and print output are accessible through a simple management UI. Each session has a named owner, quota, and cleanup policy. Guest media rights are checked before any public deployment.

**Architecture decision to validate.** Prefer running the complete emulated ARCNET network in one execution boundary for the first prototype. Compare browser WASM with a server-side container after measuring timing, memory, persistence, and cost. A split browser-workstation/cloud-fileserver design remains a research option because internet delay may violate guest ARCNET timing.

**Requirements.**

- A workstation sees the same network behavior as the chosen emulator baseline; cloud transport must not bypass guest hardware semantics.
- Users can start, stop, and reconnect to their classroom without exposing another classroom's disks or input.
- Persist disk images and supported snapshots atomically. A restored session must boot and reproduce a recorded smoke test. Document what emulator state cannot be snapshotted.
- Provide an operator interface for inventory, node power, screenshots, input, storage import/export, and captured print jobs. An MCP interface may expose the same authorized operations later.
- Collect latency, CPU, memory, storage, and error data sufficient to compare deployment models.

**Acceptance.** Two workstations network-boot from one LEXICON in one hosted classroom; two independent classrooms show no cross-session state; a documented restore test succeeds. A management mock-up alone does not meet acceptance.

**Open questions.** External ARCNET interface, multi-instance headless support, consistent snapshots, browser suspension, resource limits, running cost, and redistribution rights.

## SPEC 03 — Native ICON SDK and agent development loop

**Goal.** Allow modern developers and coding agents to create *new QNX 2 ICON applications* using the contemporaneous SDK, compile them in the guest environment, run them in the emulator, and collect verifiable evidence.

**Requirements.**

- Inventory original compiler, headers, libraries, manuals, OS release, and permitted use/redistribution. Maintain a versioned target profile, beginning with ICON Classic/QNX 2 and extending to ICON2 only after qualification.
- Give each documented API a provenance level: found in original documentation, observed in code, compiled, executed in emulator, and tested on hardware. Do not claim a higher level without evidence.
- Build a repeatable source-to-binary loop: transfer source, compile with the historical compiler, capture diagnostics, execute, capture screen/output, export executable and test log.
- Prevent agent-generated code from assuming modern POSIX, Linux, QNX 4/Neutrino, GCC, flat memory, or unverified API signatures.
- Expose SDK search, API lookup, compile, run, screen capture, input, network test, and package export through a host tool or MCP server only as each operation becomes implemented and verified.
- Keep original SDK binaries and manuals in access-controlled storage subject to their rights; publish only materials that may be redistributed.

**Acceptance.** A minimal native source file passes through the loop without manual guest interaction, produces a QNX 2 executable, runs on the emulator, and yields compiler output plus a screenshot or text capture. A second probe exercises one verified graphics or input API. [Upstream headless interface](https://github.com/danifunker/icon-emu/blob/main/docs/HEADLESS.md).

**Dependency.** Access to an appropriate historical compiler and SDK image. The conversation's example shell sequence was illustrative and untested.

## SPEC 04 — ICON graphics workbench and authentic screen language

**Goal.** Design and test native graphical interfaces that respect ICON display modes, palette limits, input conventions, and period SDK capabilities.

**Requirements.**

- Support the original ICON's 640×240 one-bit and 320×240 two-bit display profiles, with palette choices constrained by the hardware. Treat ICON2 modes as a separately qualified profile. [Video hardware notes](https://github.com/danifunker/icon-emu/blob/main/docs/input_video.md); [ICON2 notes](https://github.com/danifunker/icon-emu/blob/main/docs/icon2_hardware.md).
- Create screen layouts for boot, operator overview, process schematic, alarms, trends, shift log, scenario selection, and instructor controls. Use native text, pixel patterns, line art, icons, window and trackball conventions where verified.
- Provide a host-side palette and layout editor that exports period-compatible assets and source. Generated guest applications must have no runtime dependency on the workbench.
- Maintain an executable graphics API reference: source snippet, compiler result, emulator screenshot, target OS/hardware release, and provenance for each primitive.
- Explore Telidon/NAPLPS assets as a separate format-qualification feature. Do not assert SVG-to-NAPLPS compatibility until an actual supported subset is compiled and rendered.

**Acceptance.** One source-controlled native demo draws text, primitives, and a responsive selection control in each supported profile; screenshots are captured in the emulator and reviewed at native resolution. Concept art and HTML mock-ups are design references only.

## SPEC 05 — Wasi River Bluegrass Treatment Plant Simulator, QNX native edition

**Implementation update, 11 December 2026:** The [native ICON game plan](ICON-treatment-plant-game-plan.md) supersedes the porting sequence below. The existing web game is an evidence-and-handoff shift game; it does not contain the physical process model proposed in this broader product specification. The user authorized starting the native game from scratch with the available period toolchain and removed direct Rust-on-ICON from this game's critical path. The process model and SCADA screens are new gameplay work inspired by the supplied visual references.

**Goal.** Build a fictional but internally coherent operator-training game that executes as a native ICON application on QNX 2. The earlier proposal used the period C/SDK toolchain; a Rust requirement for this *application* was not explicitly stated in the conversation and would require its own toolchain proof.

**Core loop.** A timed shift advances influent, treatment, clarifier, disinfection, and effluent state. The player adjusts controls, investigates alarms, records evidence, and chooses corrective actions. A deterministic seed and fixed timestep make a run replayable.

**Requirements.**

- Define units, state variables, transition equations, invariants, and simplifications for flow, load, capacity, residuals, quality, and alarm thresholds. Maintain a documented mass-balance check for the simplified model.
- Present an overview, process diagram, telemetry/trends, alarm queue, audit history, and shift report through the native graphics profile.
- Ship three initial scenarios: routine operation, rising influent, and misleading telemetry. Add catalogue-inspired satire only after the core simulation works.
- Separate plant state from fictional governance state. Narrative events may alter information and decisions, but must not silently rewrite physical calculations.
- Score stability, evidence integrity, escalation, recovery, and unresolved risk. Show why a shift passed or failed.
- Provide save/replay and an instructor fault-injection interface if the chosen QNX/file APIs support them; otherwise document the limitation.
- Preserve the story motifs: blue dashboard, “green (investigate)” safety indicator, fictional SAGE Complex, and “Clean Water, Louder Banjos.” Their use must remain clearly fictional.

**Acceptance.** The same seed and operator actions yield the same state and shift report; changing one meaningful control produces an explainable response; all three scenarios can be completed or failed; the release boots and runs as a QNX native program on the ICON emulator. Any physical hardware claim needs its own run.

**Later scope.** Distributed instructor/operator roles over ARCNET, speech/banjo timing, scenario disks, period-style manuals and packaging, and a LEXICLOUD hosted edition.

## SPEC 06 — Wasi River OS/86: Rust bare-metal operating system

**Goal.** Boot an independent operating system on the emulated ICON 80186 hardware, with portable kernel and application logic written in Rust and no QNX runtime. This is the explicit Rust requirement from the conversation.

**Architecture constraints.** Freestanding `no_std` Rust source; isolated unsafe hardware operations; minimal reset/interrupt assembly where unavoidable; 16-bit real-mode addressing and segmented memory; valid 80186 instructions only. No DOS, BIOS, QNX, or modern runtime dependency in the running kernel. A Rust source tree alone does not satisfy native execution.

**Boot proof.** Identify the exact ROM or network-boot image format, load address, entry `CS:IP`, required register and memory state, and how the emulator supplies the image. First execute a tiny Rust-authored binary and draw `WASI RIVER OS/86` directly to the display. A custom ROM and an existing LEXICON boot service are candidate delivery methods, not selected implementations.

**Kernel milestones and acceptance.**

| Stage | Required demonstration |
| --- | --- |
| M0 Boot | Reach a Rust-defined entry point after hardware reset or documented ROM handoff. |
| M1 Console | Draw the boot banner and diagnostic text without QNX. |
| M2 Interrupts | Service timer and keyboard interrupts with repeatable tests. |
| M3 Memory | Allocate and free segmented memory while preserving guard invariants. |
| M4 Scheduler | Run at least two native tasks and recover from a bounded task fault where hardware allows. |
| M5 IPC | Exchange typed messages between tasks with defined ownership and timeout behavior. |
| M6 Shell | Implement a small `SHOW SYSTEM`/`SHOW PROCESS` command environment. |
| M7–M9 | Add graphics/trackball, storage, and two-node ARCNET messaging in that order after earlier stages pass. |
| M10+ | Port the treatment simulator, then explore cluster services and original hardware. |

**Reality check.** Real-mode 80186 hardware has no modern memory protection, so “microkernel” refers to service organization and message passing, not enforced process isolation. The QNX-inspired/VMS-inspired style and subsystem names (`WRKERN`, `WRIPC`, `WRDCL`, etc.) are design proposals. The assistant in the source conversation had not compiled or booted this OS.

## SPEC 07 — WRUST/86 compiler and binary qualification

**Goal.** Provide a qualified path from Rust source to native 80186 machine code; this is a prerequisite for SPEC 06.

**Investigation gates.** First make a minimal Rust program compile, link, and execute on the emulator. Evaluate candidate routes such as Rust-to-C with a 16-bit compiler or a dedicated 80186 backend against the same probes. A translation through C must be generated output only; maintain the requirement that authored portable OS logic is Rust. Do not commit to a route before a bootable proof.

**Required probes.** 16-bit arithmetic; lowered 32-bit arithmetic; calls and stack frames; references; structs/enums; arrays/slices; segmented addressing; volatile framebuffer writes; port I/O; interrupt entry/exit; task context switching; static linking. Every binary must be disassembled or otherwise checked for instructions newer than the 80186 and tested under the emulator.

**Acceptance.** The first toolchain milestone produces a reproducible native executable from Rust source that writes to the ICON display, passes an instruction-set audit, and runs without a proprietary guest OS. Later probes gate later kernel features. Current feasibility is unproven.

## Suggested delivery order and decisions still needed

1. **Baseline:** SPEC 01, including media and rights inventory.
2. **Two independent prototypes:** SPEC 03's native QNX “hello world” and SPEC 07's Rust-to-80186 proof. These establish whether the application and OS tracks are technically viable.
3. **Visible application:** SPEC 04 graphics demo, then SPEC 05's deterministic three-scenario vertical slice.
4. **Bare-metal OS:** SPEC 06 milestones, gated by SPEC 07.
5. **Hosted cluster:** SPEC 02 after a local multi-node baseline and a rights review.

**Product decisions to settle before implementation:** whether the native QNX simulator must also be Rust; which legally usable ROM, QNX, and SDK images are available; which first target is ICON Classic versus ICON2; and whether the first public deliverable is the QNX simulator, the Rust boot proof, or the hosted lab. These choices do not block writing or reviewing the specifications.
