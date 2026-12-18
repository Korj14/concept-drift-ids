# Stage 10A — CURRENT_STATE_AND_RESUME

**Role:** HOT, sole changing-state authority. **Updated:** 18 December 2026. **Branch:** `stage10a-governance`. **Active phase:** v2 study design, step V2-0. The concept level is closed (research gap v2 with Amendments 1–2, in MAIN and the specification). The v2 study protocol is candidate v0.5, awaiting independent G1 review; it is not frozen. The pre-v2 phase ("prospective R/S scientific freeze and integrated G2 execution readiness") is superseded for planning; its artifacts stay frozen. **Stage-10A treatment execution: HOLD. No v2 execution is authorized.** No original neural checkpoint deserialization, real C/D/D-periodic treatment, Phase-C outcome access, or scientific RELEASE is authorized. Do not claim scientific progress from synthetic CI tests.

## Research gap v2 adopted (18 December 2026)
[`RESEARCH_GAP_V2_GOVERNING_SPECIFICATION_2026_12_18.md`](RESEARCH_GAP_V2_GOVERNING_SPECIFICATION_2026_12_18.md) is now the governing research gap and research-question set.
- It was adopted by the user's adjudication after an adversarial defense-panel review and literature rounds 5–6 (`LITERATURE_WATCH.md`, 18 December 2026).
- It supersedes the unadopted v1 proposal of 16 December 2026. MAIN and the Reconciled plan were revised on 18 December 2026 to carry it; their new hashes are in `GOVERNING_SOURCES.md`.
- The user has stated that the implementation may be redone and that the project title has changed. Project title: *Rule-Layer Maintenance in Hybrid Neural–Rule Network Intrusion Detection under Concept Drift*.
- **Consequence for the plan:** the next scientific step is the v2 study protocol under the specification's §6, now drafted as candidate v0.5 (`V2_STUDY_PROTOCOL.md`). It is not a release of the frozen Stage-10A design.
- The frozen 10A protocol, manifest and accepted prerequisites stay frozen artifacts. Their reuse must be decided explicitly in that protocol.
- Treatment HOLD and every G3 prohibition are unchanged.

## Authority and precedence
MAIN doctrine (revised 18 December 2026 to research gap v2; detail in the v2 specification) > reconciled implementation plan including post-Stage-9 §R/§V > frozen Stage-10+ master v1.1 > frozen Stage-10A GoldenEye protocol + manifest > accepted Stage-8/9/9.5 evidence > this current-state snapshot > WARM reviews > COLD history. Higher-authority frozen treatment definitions cannot be changed through this state document. A material authority conflict is an explicit stop and scientific adjudication, not a silent blend. Superseded checkpoints and rejected candidates are historical evidence, not active state. The former long HOT snapshot is preserved in `archive/stage10a/STAGE10A_CURRENT_STATE_PRE_COMPACTION_2026_11_01.md` (COLD, **non-governing**).

## Accepted invariants / completed prerequisites
- Stage 9.5 technical acceptance closed, latest closure `cdc4b5eaea7e337802f93563b708b89f3025c3d8`. Do not reopen immutable Stage-8/9 outcomes or original methods.
- Frozen original Wednesday CSV: SHA-256 `893c27dc968bf7a8adef1689f90be55ca4a4dc3088fb63d6ff247ac56856df2a`, 225,166,395 bytes. **Original-source byte/row receipt accepted**: `results/audits/stage10a_original_source_receipt_601516ff_2026_10_31.json`; [run 41143214495](https://github.com/Korj14/concept-drift-ids/actions/runs/41143214495).
- GoldenEye source-order pseudo-chronological stream: 138,530 rows, 77 original fitted features; 69,260 pre / 69,270 post, 11 Heartbleed excluded. Boundary 69,260 only visible to offline evaluator. Fixed 5,000 logical-row label latency, 133,530 within-stream matured labels, 5,000 censored. Paired seeds 0–4. No natural production-drift claim.
- **All five original System-A checkpoint and R0.v2 source-byte identities accepted** at Python 3.11.9: `results/audits/stage10a_original_checkpoint_source_only_receipt_41156553037.json`; [run 41156553037](https://github.com/Korj14/concept-drift-ids/actions/runs/41156553037). Do not regenerate, overwrite, or deserialize for treatment before RELEASE.
- **Current physical checkpoint availability lead, NOT a new byte-identity acceptance:** connected Dropbox root contains `/seed_0.pt` through `/seed_4.pt`, each 76,105 bytes, metadata rechecked 13 December 2026. Compare actual bytes against accepted five frozen SHA-256s again on the approved execution host. Do not publish checkpoint binaries or temporary links; consumed `STAGE10A_ORIGINAL_CHECKPOINT_LINKS_JSON` secret requires user-side cleanup.
- S10-04 independent-environment selection criteria are frozen. Stage-11 external second-dataset experiment remains a later environmental-claim obligation, **not a prerequisite for starting Stage-10A GoldenEye**.

## Work needed for the GoldenEye comparison

**Goal (v2, from 18 December 2026)** — Run the v2 study in [`V2_STUDY_PROTOCOL.md`](V2_STUDY_PROTOCOL.md). It answers RQ1–RQ5 of the v2 specification on shared adaptive neural trajectories. Unfavourable results are preserved.

**Pre-v2 goal (context only)** — Estimate whether drift-triggered symbolic maintenance improves detection and explanation quality over frozen symbolic rules and periodic maintenance, on identical neural trajectories.

**v2 study protocol (18 December 2026)** — [`V2_STUDY_PROTOCOL.md`](V2_STUDY_PROTOCOL.md), candidate v0.5. It was drafted, then revised after two independent adversarial review passes. Every finding was checked against the files before it was acted on. Its three declared departures from the specification were adjudicated on 18 December 2026, as specification Amendment 1 and MAIN Section 11.8: four operator groups (adopted); the RQ1 primary as a difference-in-differences (adopted); a single-group RQ2 primary (rejected, with Shapley values kept and a conjunctive claim rule added). Amendment 2 (specification §12, MAIN §11.9) then fixed the study's scope and definitions: drift terminology, label assumption, threat model, task and rule class, transparency and time. The protocol pre-registers an outcome-to-claim map (§8.7). The concept level is now closed; only G1's technical review items remain open (protocol §14). It is **not frozen** and authorizes nothing.

**Next action (from 18 December 2026):**
1. **V2-G1.** Independent G1 review of the candidate, including the eight open items in its §14. Then freeze it, with a hash and a JSON manifest.
2. **V2-1.** SC5 second-dataset selection from source facts only, under the frozen S10-04 criteria. Then the SC5 scenario protocol.
3. **V2-2.** v2 harness implementation and its synthetic acceptance tests (V2-G2a).

Steps 2 and 3 need no outcomes and may run in parallel with G1. Execution needs V2-G3, an explicit RELEASE. The V2-G2b reproduction run needs its own scoped RELEASE, because it deserializes the historical checkpoints. The paragraph below describes the pre-v2 next action and stays as context for G2 engineering, which remains useful whatever is reused.

**Pre-v2 next action** — Obtain independent review of the proposed methods and controller evidence. Bind the reviewed worker adapters to the execution host before any real use. Resolve findings only where they affect validity, isolation or reproducibility. Keep unrelated work off the five-seed comparison path.

1. **G1 — scientific review.** Review [S v0.2](STAGE10A_RS_S_METHOD_FREEZE_CANDIDATE_V0_2_2026_11_01.md) and its [updated registry](data/manifests/stage10a_s_method_review_candidate_v0_2.json) against plan §R and prior art. The registry specifies confirmation timing, H5 selection, withdrawal and bootstrap choices for signoff. WD reports lifecycle status only. Earlier [flow-based IDS work](https://kobra.uni-kassel.de/server/api/core/bitstreams/9ed4826f-106f-4431-8a88-522f09e7bf39/content#page=175) already used rule expiry. Scope claims to independent confirmation and matched voting histories. Freeze the reviewed choices before treatment. R and E1/E2/E3 stay unchanged.
2. **G2 — host review.** [Original source isolation](https://github.com/Korj14/concept-drift-ids/actions/runs/49115858906) and [controller checks](https://github.com/Korj14/concept-drift-ids/actions/runs/49126593821) cover distinct inputs. [Controller 03ea6a93](https://github.com/Korj14/concept-drift-ids/blob/03ea6a93b515dc9a879680ffd94b3ae6b1e723b4/tools/stage10/stage10a_controller.py) verified worker exit, update replay, read-only handoff, controller-supplied initial rule identity and seven retained arm results on one synthetic seed (43,000 predictions, 38,000 grants). Simulated scheduling checked all five Phase A seals before Phase B and retention after seed or arm failure. A separate full-window synthetic test verified first periodic votes at 57,708. The launcher is disposable-only. The original checkpoint, training anchor and R0 worker adapters, private durable result storage and separate evaluator access still need execution-host integration and independent acceptance. No original checkpoint was deserialized.

## Execution and analysis

**G3:** Real Stage-10A treatment execution is prohibited by frozen master `stage10_execution_permitted=false` and Stage-10A manifest `stage10_treatment_execution_authorized=false` until a separate explicit versioned, scoped scientific RELEASE after G1/G2 review. Do not mutate frozen original flags by implication.

**G4 (after authorized evidence generation, before outcome acceptance):** independently verify all five real shared neural/control trajectories, immutable six Phase-A evidence streams, replay/update/checkpoint ancestry, per-clock label maturity, three read-only matched arms, all failures and evaluator-only boundary; then separately unblind and apply frozen paired E1/E2/E3 Holm analysis. Such run evidence cannot be demanded before execution.

Make the scoped release decision once G1 and G2 are ready. After authorization, run one shared Phase A per seed and all frozen read-only comparisons. Preserve failures without replacing seeds. Report paired detection and explanation results with uncertainty, including null and negative findings.
