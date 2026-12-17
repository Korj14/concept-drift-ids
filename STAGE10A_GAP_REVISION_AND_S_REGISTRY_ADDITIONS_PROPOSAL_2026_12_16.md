# Proposal: revision of the governing research gap and G1 registry additions

> **SUPERSEDED 18 December 2026** by [`RESEARCH_GAP_V2_GOVERNING_SPECIFICATION_2026_12_18.md`](RESEARCH_GAP_V2_GOVERNING_SPECIFICATION_2026_12_18.md), which corrects this proposal's errors (its §5 lists them). This text is retained unchanged below as the historical proposal.

**Status:** PROPOSAL FOR SCIENTIFIC ADJUDICATION. Not adopted, not reviewed, not frozen. Confers no authority and no execution permission.
**Date:** 16 December 2026.
**Authority:** none until accepted. A change to the gap wording is a revision of MAIN (priority 1) under the `GOVERNING_SOURCES.md` update rule. The registry additions in §6 are proposals for the G1 scientific review of S v0.2, and they must be frozen before any Phase A starts.
**Basis:** the literature watch entries of 15 and 15–16 December 2026 and accepted Stage 8/9 evidence. No Stage-10 outcome was accessed.

What this proposal does **not** change:
- R, E1/E2/E3, the frozen GoldenEye protocol v1 and its manifest;
- the accepted Stage 3–9.5 evidence and the interpretations of that evidence;
- any frozen artifact, threshold, seed, schedule or information-timing rule.

---

## 1. Why revise

The 15–16 December novelty checks (`LITERATURE_WATCH.md`, PR #22 and PR #24) left the current gap **partly closed as worded**.

- **"Whether a drift event can serve as the gate"** is answered at design level:
  - DeepSense, Visman, and in part Young and Ji;
  - at the flow level, by in-network work: Xavier et al. 2024, Saqib et al. 2025, EuroP4 '26, and LUCID on its abstract.
- **"Validated and versioned" lifecycles** are occupied:
  - RuleGuild;
  - EuroP4 '26, which has validation, staging and rollback;
  - CN122496333B, which has validation, versions and rollback;
  - and rule expiry already appears in earlier flow-based work (see the resume, G1 note).
- **What remains open** is the strict form of the matched comparator: one shared adaptive neural trajectory, frozen vs drift-triggered vs budget-matched periodic rule maintenance, delayed labels, and per-window rule and explanation quality.

The remaining gap supports a paper, but a narrow one. Its contribution is a single controlled ablation, and it reads as positive only if D-drift beats C. The accepted evidence already makes that outcome uncertain:
- Stage 8 E1 had Holm p = 0.094.
- The Stage 8 mechanism audit found that the gain does not depend on the drift trigger. Periodic maintenance was at least as competitive.
- MCSC fell for D-drift relative to C in 4 of 5 seeds.
- Under the neural-only control, D-drift moves toward the neural-only stream without exceeding it.

Under the current wording, these results read as a weak or failed contribution. Under the proposed wording they are findings. That is the main reason for the revision. It moves the contribution from the mechanism, which is occupied, to the phenomenon, which is unexamined: how symbolic authority goes stale in a hybrid detector, what that costs, which maintenance operations recover value, and at what price in explanation.

## 2. Proposed gap wording

**Current (MAIN; mirrored in `RESEARCH_DOCTRINE.md`):**

> Prior work has separately demonstrated concept-drift-aware adaptation of predictive IDS models; online or continuous adaptation of fuzzy, belief-rule, and other interpretable intrusion detectors; neuro-symbolic intrusion detection; CTI/context-driven symbolic updates; and, very recently, drift-triggered re-mining of symbolic knowledge for SOC alert triage. However, insufficient controlled evidence exists at the flow-level NIDS layer on whether an explicit statistical concept-drift event can serve as the endogenous gate for a validated and versioned symbolic rule-evolution lifecycle, and whether that symbolic evolution contributes measurable value beyond an otherwise matched adaptive system while preserving longitudinal explanation quality.

**Proposed:**

> Prior work has separately demonstrated concept-drift-aware adaptation of predictive IDS models; online and evolving fuzzy, belief-rule and other interpretable intrusion detectors; neuro-symbolic intrusion detection; CTI/context-driven symbolic updates; validated, versioned and rollback-capable rule lifecycles; and drift- or alarm-triggered re-mining or regeneration of symbolic knowledge, including for SOC alert triage and for rule tables in programmable data planes. However, insufficient controlled evidence exists at the flow-level NIDS layer on four questions. How does the symbolic layer of a hybrid neural–symbolic detector go stale under concept drift, and what does stale symbolic authority cost relative to the adaptive neural component? Which lifecycle operations (addition, refinement, demotion, retirement, reactivation) account for any value that symbolic maintenance recovers? Does a drift event add value over budget-matched periodic maintenance as the signal governing those operations when labels arrive late? And does maintenance preserve, trade off or degrade longitudinal explanation quality? Each question is to be assessed against a shared adaptive neural trajectory, a frozen-rule comparator and a budget-matched periodic comparator.

Notes on the wording:
- The first sentence now concedes what rounds 1–4 found. It names lifecycles and data-plane regeneration explicitly, so a reviewer cannot raise them as unacknowledged prior art.
- The matched comparator becomes the **method** (the last sentence) instead of the claim.
- Each question has an answer whatever the outcome. A null or negative result on one question is still a finding, so the paper no longer depends on D-drift beating C.
- The wording keeps "insufficient controlled evidence". It makes no "first" claim, and the prohibitions on broad novelty claims stand unchanged.
- The third question is phrased as "does a drift event add value over periodic maintenance". It does not presuppose that the drift trigger wins. The Stage 8 audit leans the other way.

## 3. Research questions and where each is answered

| RQ | Question | Evidence in the current programme | What is missing |
|---|---|---|---|
| RQ1 Staleness | Which R0 rules go stale, when, how many stay valid, and what does stale authority cost relative to the neural-only stream? | C arm vs the neural-only (lambda = 1) stream from Stage 8/9. The doctrine requires measuring staleness before claiming recovery. | S-XAI lists "staleness/recovery", but S v0.2 §4 gives **no definition** of it. 10A does not name the neural-only reference among its descriptive endpoints. → §6 items S-STALE and S-NEURAL |
| RQ2 Operators | Which lifecycle operations carry the recovered value? | Stage 8 mechanism audit v1.2 (exploratory): withdrawal ~96%, addition ~4%, retained authority 0. | Not registered for 10A, so a replication would again be post hoc. → §6 item S-DECOMP |
| RQ3 Governing signal | Does a drift event add value over a schedule at a matched budget, under delayed labels? | E3 (MCSC, D-drift − D-periodic); S-CF-D vs S-CF-P; Stage 8 audit: withdrawal is not trigger-specific. | A comparison of trigger types (input shift vs label-informed performance vs schedule) and a label-latency sweep need new treatments. → Stage 10B/C (§7) |
| RQ4 Explanation | Does maintenance preserve, trade off or degrade explanation quality? | E2 and E3 (MCSC); S-XAI triangulation; Stage 8: MCSC fell for D-drift vs C in 4 of 5 seeds. | A prespecified joint view of the accuracy–coverage trade-off, so it is not assembled after the fact. → §6 item S-FRONTIER |

## 4. What the accepted evidence already suggests (stated before 10A)

These are priors. They are **not** 10A outcomes, and they come from one scenario (`sudden_benign_v1`), with Stage 9 as same-scenario robustness only.

1. **Retirement dominates.** The Stage 8 mechanism audit is frozen, post-primary and exploratory. It attributes about 96% of the D-drift − C post-reference MCC difference to withdrawal of stale symbolic authority. Withdrawal rescues attack false negatives that the frozen rules cause. Addition contributes a small gain, mainly by suppressing benign false positives. Retained authority, about 80% of rows, contributes nothing.
2. **The value is not specific to the trigger.** In the same audit, D-periodic − C is also dominated by withdrawal.
3. **Accuracy is bought with coverage.** D-drift improved MCC and reduced MCSC relative to C in 4 of 5 seeds. That is consistent with withdrawal reducing how much of the stream the symbolic layer covers.
4. **Rules do not beat the neural model.** Under the lambda = 1 control, C sits well below the neural-only stream. D-drift moves toward it but does not exceed it.

Consequence for the eventual paper: the defensible contribution is **damage limitation and auditability, not superiority**. A frozen symbolic layer harms a hybrid detector under drift. A validated lifecycle limits that harm, mostly by retiring stale rules. The price is symbolic coverage, and the drift trigger may add little over a schedule. The revised gap makes each of these a reportable answer. Reviewers will ask why the system has rules at all. The answer has to be the audit trail and the explanations, and RQ4 is where that is shown or refuted.

## 5. Impact assessment (GOVERNING_SOURCES.md update rule, step 3)

- **Classification:** an additive diagnostic (§6) plus a later generalisation obligation (§7). It is **not** a restart-triggering defect.
- **Frozen artifacts:** none changed. E1/E2/E3 remain the only confirmatory family for 10A.
- **Accepted evidence:** the Stage 8/9 interpretations are unchanged. The revision only makes their bounded readings central rather than incidental.
- **Timing:** acceptable only because no Stage-10A treatment has run and G1 is still open. After any Phase A starts, the §6 additions could not be registered prospectively, and the revision would become post-hoc reframing.

## 6. Proposed G1 registry additions (to S v0.2, as v0.3)

All four items are **descriptive and diagnostic**. They have no p-values and form no new confirmatory family. They are computed read-only from the same sealed per-seed trajectories and arms. They are evaluator-side where they use the boundary or matured labels. They use only inherited thresholds; no new tuning is allowed. All four are reported in full for every seed, including failures.

### S-STALE: definition of symbolic staleness (fills the gap in S-XAI §4)
- **Unit:** each R0 rule r × each evaluator window w, using only labels mature at w.
- **Rule validity at w:** the Wilson lower bound of r's class-correctness on its covered rows in w, compared with the **inherited** acceptance threshold that R0 passed at freeze.
  - *valid* if the bound is at or above the threshold;
  - *stale* if it is below;
  - *insufficient* if covered rows fall below the inherited minimum support (NA, not stale).
- **Report:**
  - the number of R0 rules valid, stale and insufficient per window, split by class;
  - time to first stale for each rule;
  - the share of covered rows decided by stale rules;
  - for the D arms: whether and when each stale rule was demoted or retired (withdrawal lag in rows and windows), and any rule withdrawn while still valid (false withdrawal).
- **Purpose:** RQ1, and the doctrine's requirement to report rules that remain valid as well as rules that degrade.

### S-DECOMP: prespecified replication of the Stage 8 operator decomposition
- **Method:** the frozen Stage 8 mechanism audit v1.2 method, applied unchanged. That means Shapley attribution of the post-regime MCC difference and of net corrected decisions across the strata withdrawal / addition / retained authority / no-authority. The method's identity is pinned by its config manifest hash.
- **Contrasts:**
  - D-drift − C and D-periodic − C (R arms);
  - S-CF-D − C and S-CF-P − C.
- **Prespecified descriptive expectation (for the reviewer to accept or revise):** "withdrawal-dominant" means withdrawal is the largest positive stratum contribution in at least 4 of the seeds with a positive total difference. Seeds with a total difference ≤ 0 report raw stratum contributions without shares. Any other pattern is reported as **non-replication**, with no re-analysis.
- **Purpose:** turns the Stage 8 exploratory finding into a prospectively stated replication test for RQ2.

### S-NEURAL: neural-only reference (lambda = 1) on the shared trajectory
- The neural decision on the same sealed stream, with no fusion. Report its per-window and post-regime MCC, attack-class recall and FNR beside C, D-drift and D-periodic.
- If the 10A "mandatory descriptive supporting endpoints" already include the Stage 8/9 neural-only control, this item is a cross-reference only.
- **Purpose:** RQ1, the cost of stale authority relative to the neural component, and the "why rules" question.

### S-FRONTIER: joint accuracy and explanation view
- **Per seed:**
  - the pairs (ΔMCC, ΔMCSC) for D-drift − C, D-periodic − C and D-drift − D-periodic;
  - attack-class recall beside attack-class correct coverage;
  - S-XAI fidelity and conflict/abstention at the same windows.
- No composite score and no aggregation into a single index.
- **Purpose:** RQ4. The trade-off is shown in a form fixed before outcomes, so it cannot be curated afterwards.

## 7. Later obligations (outside 10A; each needs its own versioned protocol)

- **Stage 10B/C, RQ3:** a trigger-signal arm with the same maintenance operator and matched budget. The signals compared:
  - an input-distribution drift detector (current);
  - a label-informed performance monitor on matured labels;
  - a schedule.

  Plus a label-latency sweep, for example the current 5,000 rows and at least one shorter and one longer latency. Pacheco & Pedroso 2026 (covariate-vs-concept anti-correlation), Solozobov (benign-shift alarms), Dasari and Yang & Mathioudakis 2026 (periodic matching or beating triggered retraining) are the threats this design must engage.
- **Stages 10B/C and 11, external validity:** replicate S-STALE and S-DECOMP across further drift types, and in at least one dataset with natural long-term temporal drift. Kyoto 2006+ and MAWILab are candidates; their suitability for flow-level labelling is unverified.
- **The breadth of the final claims** must match the replication actually obtained, in line with the doctrine.

## 8. Claims under the revised gap

**Allowed if the evidence supports them:**
- a measured staleness profile of a frozen symbolic layer under drift;
- operator-level attribution of the value of maintenance, with its replication status;
- the drift-vs-periodic result, including a null;
- the accuracy–coverage trade-off of maintenance.

**Still prohibited:**
- "first adaptive / rule-evolving / drift-aware / neuro-symbolic IDS";
- any claim that the lifecycle mechanism (drift gate, validation, versioning, rollback, expiry) is novel;
- any claim that evolved rules beat the adaptive neural model, unless 10A and later stages show it;
- any claim that the drift trigger is the source of value, unless E3, RQ3 and S-DECOMP show it.

## 9. Adoption procedure (if accepted)

1. The designated G1 reviewer and the user accept, revise or reject §2 and §6.
2. The user revises the gap section of the MAIN docx.
3. Record the new SHA-256 and size in `GOVERNING_SOURCES.md`. Also register the already-current 71,456-byte plan, whose registration still lags (recorded in `docs/source-versions.md` on `stage10a-migration-integration`). Then update `METHODOLOGY_LEDGER.md` and the experimental-control register, and mirror the exact wording in `RESEARCH_DOCTRINE.md`. Do this on one governance topic branch, through one PR.
4. Issue the S registration candidate v0.3, with S-STALE, S-DECOMP, S-NEURAL and S-FRONTIER, for G1 freeze.
5. Add a short `LITERATURE_WATCH.md` note recording that the revision responds to the 15–16 December findings, and add a `docs/history.md` row.
6. Complete all of the above **before any Stage-10A Phase A**.

## 10. Residual risks

- **Young & Ji (CommNet 2025) and LUCID (SECON 2026)** are unread. Their full texts could occupy RQ3, or the strict comparator, in their own setting. The search-phase reopening conditions in PR #24 still apply.
- **Retirement as a mechanism is not new:** rule expiry appears in earlier flow-based work, and Asad et al. 2024 observed rulesets aging. RQ2's novelty rests on **attribution under a matched adaptive control**, not on the operation itself. The paper must cite both.
- **10A may not replicate the withdrawal-dominance prior** on GoldenEye. S-DECOMP is written so that a non-replication is a reportable result.
- **Reviewers may read the results as "the rules hurt".** §4 makes that reading explicit in advance. The answer has to come from RQ4, explanations and the audit trail. If RQ4 also comes out negative, the honest conclusion is a cautionary one about hybrid symbolic layers under drift. That is still publishable, but it calls for a different framing and possibly a different target journal.

## 11. Amendment 1 (16 December 2026): LUCID full text

This section is appended; the text above stays as merged in PR #25. The LUCID full text (IEEE SECON 2026) was read after this proposal was merged. See the 16 December 2026 addendum in `LITERATURE_WATCH.md`. The amendment changes the citations and framing below. It does not change the proposed wording in §2 or the registry items in §6.

- **§1 concessions.** "LUCID on its abstract" is replaced by "LUCID, read in full". LUCID performs label-free, drift-gated regeneration of a decision-tree classifier for in-network IoT device classification. It is not flow-level NIDS, and it has no rule-level editing, validation or versioning. It remains inside the existing concession, "drift- or alarm-triggered … regeneration of symbolic knowledge … for rule tables in programmable data planes".
- **§3 RQ1 (staleness).** LUCID's anchor-versus-non-anchor accuracy during drift events (0.93 versus 0.60) is an aggregate precursor. It shows that some rules stay valid while others degrade. It gives no per-rule staleness profile and does not measure what stale authority costs a separate detector. Cite it as a precursor; the S-STALE rationale is unchanged.
- **§3 RQ3 and §4 item 2 (governing signal).** LUCID is the clearest published case of drift-triggered regeneration exceeding periodic regeneration at an equal update count. It counts against the Stage 8 lean recorded in §4 item 2. Its result is model-level, from single runs, outside intrusion detection, with immediate labels and with thresholds tuned on the test timeline. RQ3 must therefore be presented as unsettled, with LUCID on one side and Dasari, Yang & Mathioudakis 2026 and the Stage 8 audit on the other. It is open in the hybrid, separate-rule-layer, delayed-label setting, not open in general.
- **§10 residual risks.** LUCID is resolved. The search-phase reopening conditions recorded in PR #24 are not met (condition (b) only in weak form). Young and Ji (CommNet 2025) remains the only pending full text.
