# Research gap v2 — study protocol

**Version:** candidate v0.6, 19 December 2026. v0.1 was drafted on 18 December and revised after two independent adversarial review passes. v0.4 applied specification Amendment 1, v0.5 applied Amendment 2 together with the concept-level decisions in §14, and v0.6 aligns wording with MAIN (§15).

**Status:** CANDIDATE for G1 scientific review. **Not frozen.** This protocol authorizes no execution, treatment, RELEASE or checkpoint deserialization. It does not alter accepted evidence or frozen artifacts.

**Governed by:**
- MAIN as revised on 18 December 2026 (Sections 3 and 11);
- [`docs/research-gap-v2.md`](research-gap-v2.md) (the specification).

"D1–D7" and "claim rules" below refer to the specification.

**Project title:** *Rule-Layer Maintenance in Hybrid Neural–Rule Network Intrusion Detection under Concept Drift*.

**What this document is.** The concrete study design required by specification §6. It must be frozen, and its hash registered, before any v2 treatment outcome exists.

**What it is not.** It is not an increment to, or a release of, the frozen Stage-10A design. It reuses Stage-10A artifacts only where §11 says so.

---

## 1. Study in one paragraph

For each scenario and seed, the study does four things:
- trains one detector;
- distils one rule layer;
- runs one adaptive neural trajectory over a time-ordered flow stream with delayed labels;
- seals that trajectory.

On the sealed trajectory it scores a family of rule-layer arms. They differ only in how the rule layer is maintained:
- not at all (neural-only);
- frozen;
- at drift-signal events;
- on a fixed schedule;
- with operator groups disabled.

Every maintained arm uses one common evidence rule (§5.4), so arms differ only in *when* the operator runs and *which* transitions it may publish. Arms are compared within seed. There are five scenarios: four controlled CIC-IDS2017 streams and one independent dataset. Seeds are disjoint per scenario. The number of seeds is fixed by a pre-registered blinded re-estimation (§8.5).

## 2. Terms

- **Neural trajectory (Phase A).** For one scenario and seed, everything the detector does over the stream: predictions, its supervised error monitor, label maturation, replay selection and neural updates. It is computed once, without any rule layer, and sealed. Every rule-layer arm reads it and no arm can change it.
- **Rule-layer arm (Phase B).** A rule-layer policy applied read-only to a sealed trajectory.
- **Hybrid score.** On rows covered by a resolved active rule ("rows decided with rule authority"), the score is λ·neural + (1 − λ)·symbolic. Elsewhere it is the neural probability.
- **Boundary.** The evaluator-only index where the scenario's controlled change begins. It is never an input to any detector, scheduler, updater or operator.
- **Pre region / post region.** The rows before the boundary, and the rows at or after it. In SC3 the post region starts at the start of the ramp.
- **Opportunity.** One invocation of the rule-maintenance operator. Each arm has a cap of 4 per stream.
- **Transaction.** An opened opportunity whose candidate generation and validation run under §5.4. It ends in one of three ways:
  - *completed* (validation finished, transitions published);
  - *superseded* (a new neural checkpoint was published before validation finished; nothing is published);
  - *censored* (the stream ended first).

## 3. Operator groups (complete mapping)

The accepted lifecycle protocol (`D_SYMBOLIC_LIFECYCLE_PROTOCOL.md`) defines states and transitions but no groups. This protocol defines four groups and maps every transition and side effect to exactly one of them. Candidate generation, validation and bootstrap evaluation **run in every maintained arm**, whatever the flags. The flags only control which transitions may be *published*. Evidence is therefore identical across knockouts.

| Group | Transitions and side effects published only when the group is on | Lifecycle § |
|---|---|---|
| **G_add — integration and re-evaluation** | `new_addition`; `refined` together with its paired `refined_predecessor` (one atomic replacement); `merge_consolidation` together with the `merged` inputs (atomic); cross-class replacement in which the candidate dominates and the incumbent becomes demoted (atomic); publication of an `unresolved_cross_class_conflict` relation, which changes abstention; every outcome of existing-existing re-evaluation, whether same-class consolidation, a cross-class demotion or a conflict relation | 15.1–15.3, 16.1–16.3, 17, 18 |
| **G_wd — failure withdrawal** | Demotion of an active incumbent after a failed completed validation; retirement after the second consecutive failure (`retired`, `retired_failed`). The failure can be `quality_failed` or `evidence_insufficient` | 13.2, 13.4, 13.6 |
| **G_re — reactivation** | `demoted → active` and `retired → active` (`reactivated`), including when an exact semantic match reappears | 13.3, 13.5, 14 |
| **G_cr — confidence refresh** | Updating a retained rule's confidence score at completed opportunities | 11, 13.1 |

- **Completeness.** If the implementation publishes any effect not listed in this table, that is a V2-G2a failure. It is not resolved by assigning the effect to a group after the fact.
- **The operator acts on the published state only.** It never acts on a shadow state with all groups on. Consequences:
  - A failed completed validation whose demotion cannot be published (G_wd off) is logged as `withdrawal_suppressed`, and the rule's failure streak does not advance.
  - Reactivation applies only to rules that are demoted or retired in the published state.
  - Synthetic coalition fixtures in V2-G2a test these rules for every coalition.
- **Atomic replacements stay whole.** A replacement inside G_add includes withdrawal of the incumbent. It is not split across groups, because a successor rule published while its predecessor stays active is not a valid rule-base state under the accepted operator.
- **All groups off is F.** It publishes nothing, which is identical to F. The accepted lifecycle §23 confirms that F has "no confidence refresh". V2-G2a must prove this identity on every synthetic fixture.
- **All groups on is M-drift.**
- **Reactivation depends on other groups.** G_re can act only on rules demoted or retired in the published state. That happens through G_wd, or through an atomic G_add replacement or re-evaluation. Coalitions with G_re but without either are structurally equal to the same coalition without G_re. This is reported as a structural property, not as a finding.
- **Four groups.** The accepted operator has a fourth publishable effect, confidence refresh. Without it the identity "all groups off = F" fails. Four groups and 14 knockout arms were adopted by specification Amendment 1 (D-1, 18 December 2026).

## 4. Arms

Every arm in this section runs on the same Phase-A trajectory per scenario and seed (D1).

| Arm | Rule layer | Opportunities open at | Role |
|---|---|---|---|
| **N** | none (λ = 1) | — | Neural-only reference |
| **F** | R0, frozen | — | Frozen-rule comparator; the empty coalition |
| **M-drift** | R0, all groups | Events of the shared supervised neural-error monitor, which also trigger neural updates | Primary maintained arm; the full coalition |
| **M-per** | R0, all groups | Four logical clocks equally spaced over the stream, the accepted schedule (`D_TRIGGER_ABLATION_PROTOCOL.md` §5) | Primary schedule comparator, budget-matched to M-drift: the same cap of 4 opportunities and the same evidence rule (§5.4) |
| **M-lag** | R0, all groups | Each *opened* M-drift opportunity's clock plus 10,000 rows. M-lag therefore opens exactly as many opportunities as M-drift | Secondary: separates timing by the drift signal from immediacy after a neural update |
| **M-lf** | R0, all groups | Events of the label-free input-shift monitor (§5.3), which does not trigger neural updates | Secondary trigger-signal contrast (D2) |
| **K-{S}** | R0, groups S on | as M-drift | The 14 non-empty proper subsets S of {G_add, G_wd, G_re, G_cr}; RQ2 |

- **What the M-drift − M-per contrast measures.** It contrasts maintenance timed by the shared supervised drift signal with maintenance on a fixed schedule, under one evidence rule (§5.4).
- **M-drift is synchronised with neural updates.** The specification (§5.1) says the M-drift signal is the one that triggers the neural updates. An M-drift advantage is therefore reported as an advantage of *maintenance timed with detector updates by the supervised signal*. It is not attributed to drift detection as such.
- **M-lag and M-lf are descriptive only.** They describe how the effect changes when the timing is shifted, or when the signal type is changed. No causal attribution rule rests on them.
- **The budget is matched by cap and evidence rule; realised counts are reported, not forced equal.** Opened, completed, superseded and censored transactions are reported per arm. A sensitivity analysis restricted to seeds in which M-drift and M-per completed the same number of transactions is reported descriptively.

## 5. Shared design

### 5.1 Detector, preprocessing and rule layer

- **Preprocessing.** CIC-IDS2017 scenarios reuse the accepted training-only preprocessing state (core hash `4527f772…`). SC5 fits its own state on its own training partition.
- **Detector B1.** The accepted System-A architecture: MLP, 77 inputs, 128→64, ReLU, dropout 0.10. It is trained per seed on the accepted training partition under the System-A protocol's training settings. The threshold maximises development MCC under the accepted tie-break.
- **Rule layer R0, provenance P1.** The accepted R0.v2 procedure: a depth-4 surrogate of the seed's detector decision, followed by the accepted extraction and gate. It is distilled again for each seed.
- **Fusion.** λ = 0.5 for the primary analysis. For each λ the threshold is selected on development data before the stream.

### 5.2 Neural adaptation (Phase A, shared)

The accepted mechanism is inherited from `C_D_NEURAL_ADAPTATION_PROTOCOL.md`, `C_D_DRIFT_MONITOR_PROTOCOL.md` and `C_D_STREAM_TIME_CONTRACT.md`:
- test-then-update;
- label latency of 5,000 rows;
- ADWIN (δ = 0.002, clock 32) on neural-only delayed hard error;
- the accepted replay, anchor, optimizer and update budget.

One change is made. The accepted replay and anchor RNG seeds are fixed constants (anchor 20261008; online reservoir 20261009; replay 20261010 + event id). In v2 they are derived from the study seed instead, as SHA-256 of `"v2:<scenario>:<seed>:<stream>"` truncated to 64 bits. Seed-to-seed variation therefore includes replay sampling. The reproduction mode (§10) keeps the accepted constants.

A difference in the neural trajectory between any two arms is a Class-A defect.

### 5.3 Label-free input-shift monitor (M-lf only)

- **Statistic.** For each arriving row, compute the squared Mahalanobis distance of its preprocessed features. The mean and a Ledoit–Wolf shrinkage covariance are fitted on the **training** partition.
- **Transform.** Map the distance through its empirical CDF on the **development** partition, which was held out from that fit. The result lies in [0, 1] and is approximately uniform when there is no shift.
- **Detector.** ADWIN (δ = 0.002, clock 32) on the transformed value. ADWIN resets after each detection.
- **Inputs.** It uses only arrived inputs and no labels. It is identical across arms and never triggers neural updates.
- **Disarm rule (applies to every triggered arm, M-drift included).** A detection while a transaction is pending is logged and does not consume a slot.
  - This **departs from the accepted M-drift semantics**. Under trigger-ablation §3, a pending-transaction skip consumed a slot, and the slots were the first four confirmed detector events.
  - It is applied uniformly so that no triggered arm loses budget to its own pending work.
  - The departure is listed in §13, and reproduction mode keeps the accepted rule.
- **Expected firing.** It is expected to fire on benign-source shifts (SC1, SC3) and on attack bursts. Both are part of what it measures.

### 5.4 Common evidence rule (every maintained arm)

Every maintained arm uses the accepted **periodic-arm** rule (`D_TRIGGER_ABLATION_PROTOCOL.md` §§6–8), whatever opens its opportunities. At an opportunity clock t:
1. **Ordering.**
   - Prediction t is committed.
   - Labels due at t are released.
   - All shared detector and neural control-plane actions caused by clock t complete.
   - The opportunity is opened **last**.
2. **Snapshot.** The checkpoint captured is the one **effective for prediction t + 1**. This includes a neural child whose publication was caused by the same clock-t event (stream-time contract, Step 10). An M-drift opportunity therefore operates on the newly adapted detector. It does not operate on the parent checkpoint that is about to be replaced.
3. **Generation evidence.** The most recent 10,000 rows whose labels matured by t.
   - If fewer than 10,000 exist, the opportunity is `insufficient_generation_rows`.
   - It consumes its slot and publishes nothing, as in the accepted rule.
4. **Validation evidence.** The next 10,000 rows predicted by the snapshot checkpoint, with labels used as they mature.
   - Fidelity uses the **stored** deployed decisions for those rows (lifecycle §8). It never uses re-scored decisions.
5. **Supersession.** If a different neural checkpoint becomes effective before those 10,000 rows have been predicted, the transaction is superseded: nothing is published, and the slot is spent.

6. **Gate.** The full accepted gate (lifecycle §9–10):
   - point precision ≥ 0.80, and Wilson95 lower bound of precision ≥ 0.80;
   - point fidelity ≥ 0.90, and Wilson95 lower bound of fidelity ≥ 0.90;
   - at least 25 covered rows; support ≥ 0.001;
   - bootstrap full-gate persistence ≥ 0.90;
   - complexity ≤ 4.
7. **Incumbents.** These follow lifecycle §13, subject to §3 under knockouts. A first failed completed validation demotes the rule, which removes it from fusion. A second consecutive failure retires it. Re-validation can reactivate it.

This rule replaces the accepted M-drift evidence construction (lifecycle §4), which generated candidates from the window that produced the neural checkpoint. The accepted construction gave the drift arm and the scheduled arm different evidence. In v2 every maintained arm uses the same construction, so the arm contrasts are not confounded by evidence rules. Supersession risk is part of timing, and it is reported as such.

The accepted construction is kept only in reproduction mode (§10).

### 5.5 Seeds and units

- **Disjoint seed blocks per scenario:**
  - SC1: 1000–1119
  - SC2: 2000–2119
  - SC3: 3000–3119
  - SC4: 4000–4119
  - SC5: 5000–5119

  Each block is used in ascending order. The first n₀ = 40 are always run, and §8.5 fixes how many more.
- **What a seed controls.** Detector initialisation, dropout, minibatch order, surrogate fitting, attribution and bootstrap sampling, and replay/anchor sampling (§5.2). The data stream is fixed per scenario.
- **Scope of inference.** Inference is **conditional on each fixed stream**. Seed-level intervals describe algorithmic variability on that stream. They are not a sampling distribution over environments.
- **Shared structure.** SC1–SC4 share the training partition and, for SC1–SC3, identical pre-region rows. Their scenario estimates are therefore not independent environments. This limits the synthesis (§8.4).

## 6. Factor modules (D2)

**Design.** Factors are varied one at a time from the primary configuration. Interactions are not estimated. Each factor runs on all five scenarios, on the first 10 seeds of each block.

**Analysis.** Results are estimation-only: effect sizes with 95% intervals, and no confirmatory tests. The minimum of 10 seeds is not chosen by power, and is stated as such.

| Factor | Levels (primary first) | What changes | Arms |
|---|---|---|---|
| Trigger signal | supervised error; label-free input shift; schedule | Phase B only | M-drift, M-lf, M-per (core arms, so all seeds) |
| Rule provenance | P1 distilled; **P2 label-induced** | Phase B only | F′, M-drift′, M-per′ (P2); and M-drift°, M-per° (P1 with both fidelity criteria removed from the gate). The provenance contrast is P2 against P1°, so origin is not confounded with the gate |
| Authority weight | λ = 0.5; 0.7; 0.9 | Re-scoring only, with the threshold re-selected on development data | F, M-drift, M-per (all seeds) |
| Validation gate | on; accept-all | Phase B only | M-drift^acc, M-per^acc |
| Label latency | 5,000; 0; 10,000 rows (the accepted sensitivity levels) | New Phase A per level | N, F, M-drift, M-per |
| Evidence horizon (master obligation 8) | generation and validation windows of 10,000; 5,000; 15,000 rows | Phase B only | M-drift, M-per |
| Detector capacity | B1 MLP; **B2 FT-Transformer** | New Phase A; R0 re-distilled from B2 | N, F, M-drift, M-per |

**P2 is independent of the detector.**
- The initial rules are a depth-4 tree fitted to training labels on the 12 features with the highest mutual information with the training label.
- The P2 gate drops both fidelity criteria and keeps every other criterion.
- Maintained P2 arms generate candidates by fitting the same tree to matured labels on the same 12 features.
- No SHAP value, detector output or fidelity criterion enters P2 generation or acceptance. Fidelity is still *measured* as an outcome.

**Accept-all.** Every structurally valid candidate is published. Withdrawal of incumbents still applies.

**B2** is an FT-Transformer (Gorishniy et al., NeurIPS 2021). Each feature is embedded as a token and processed with self-attention. That is a materially different inductive bias from the MLP, as master obligation 13 requires. Configuration, the published default:
- 3 blocks, token dimension 192, 8 attention heads;
- feed-forward factor 4/3; attention dropout 0.2, feed-forward dropout 0.1, residual dropout 0;
- trained with the same training budget and early-stopping rule as B1;
- adapted with B1's adaptation hyperparameters.

**Explainer.** P1 extraction and maintenance use SHAP. For B2 they use GradientExplainer, because DeepExplainer does not support attention layers. Everything else is identical to B1: sample sizes, seeds and feature selection. The change of explainer is part of the capacity contrast and is declared as such.

**Compute fallback.** If synthetic timing at V2-3 shows that B2 is infeasible, B2 becomes the tabular residual MLP: 3 blocks, width 256, batch normalisation, dropout 0.10. This is decided before RELEASE and recorded. Master obligation 13 is then declared unmet, and no architecture claim beyond the MLP family is made.

**SC5.** Latency levels are expressed in SC5's own time units in its scenario protocol.

## 7. Outcomes (D6)

Every outcome is computed per scenario, seed and arm.
- **Windows.** Non-overlapping windows of 5,000 rows that never cross the boundary. The final, shorter window of each region is kept and flagged, and window means are row-weighted.

**Detection:**
- MCC of the hybrid decision, over the pre and post regions and per window;
- PR-AUC, computed as average precision of the hybrid score;
- the secondary set: F1, FPR, precision and recall.

**Explanation:**
- coverage: the share of rows decided with rule authority;
- MCSC as defined in `STATISTICAL_ANALYSIS_PLAN.md` (E2), with all its components;
- churn and compatibility between successive published rule-layer versions (Fard et al. 2016; Bansal et al. 2019).

**Staleness (RQ1).** Computed per rule and per window, for the rules active in that arm. In F these are all R0 rules, throughout.
- **Evidence rows.** Both quantities use the same rows: the rows the rule covered in window w.
- **Validity `V_r(w)`.** The one-sided Wilson95 lower bound of class precision on those rows, using only labels that have matured by the end of window w + 1. Rows whose labels have not matured are excluded and counted.
- **Fidelity `F_r(w)`.** The one-sided Wilson95 lower bound of agreement with the neural decision deployed at each row.
- **States:**
  - *valid*: V ≥ 0.80. *Invalid*: the Wilson95 upper bound is below 0.80. Otherwise the validity state is *indeterminate*.
  - *faithful* and *unfaithful*: the same construction against 0.90.
  - With fewer than 25 covered rows, the state is NA.
- **Derived measures:**
  - occupancy of the four determinate states, plus the indeterminate and NA shares;
  - time to the first invalid state;
  - the share of rule-authority decisions made by invalid rules;
  - withdrawal lag: the number of rows from a rule's first invalid window to the publication that withdraws it;
  - withdrawals classified by reason: quality failure, evidence insufficiency, atomic replacement or merge.

**Trigger and lifecycle:**
- detector events and their timing relative to the boundary (for the evaluator only);
- transactions by outcome (completed, superseded, censored);
- every lifecycle transition, with its group;
- rule-layer versions.

**Cost.** Wall-clock and CPU time per phase and arm, and the number of candidate evaluations.

**Run failure.** A crash, an integrity breach or missing output is a *run failure*. A censored or superseded transaction is a lifecycle event, not a failure.

## 8. Analysis plan

### 8.1 Estimands and confirmatory hypotheses

The seed is the unit. Windows, rules, transactions and bootstrap draws are never treated as replicates. Each estimand is the mean over seeds of a within-seed difference.

**Family A: detection (MCC)**

| H | RQ | Estimand | Test | Registered prior |
|---|---|---|---|---|
| **H1** | RQ1 | **Cost of staleness**: Δ₁ = [MCC(N) − MCC(F)]_post − [MCC(N) − MCC(F)]_pre (difference-in-differences) | one-sided, Δ₁ > 0 | positive (pilot +0.037) |
| **H2** | RQ2 | **Shapley attribution**: Δ₂ = φ(G_wd) − φ(G_add), the exact four-player Shapley values of post-region MCC | two-sided | positive (withdrawal dominance) |
| **H3** | RQ3 | **Timing**: Δ₃ = MCC(M-drift) − MCC(M-per), post region | equivalence within ±0.03 (TOST) | equivalence |
| **H5** | RQ5 | **Sign of maintained rule authority**: Δ₅ = MCC(M-drift) − MCC(N), post region | two-sided | uncertain (pilot −0.012) |

**Family B: explanation (MCSC)**

| H | RQ | Estimand | Test |
|---|---|---|---|
| **H2m** | RQ2 | φ_MCSC(G_wd) − φ_MCSC(G_add), post region | two-sided |
| **H3m** | RQ3 | MCSC(M-drift) − MCSC(M-per), post region | equivalence within ±0.05 (TOST) |

**Why H1 is a difference-in-differences.** In the pilot, N − F was already +0.034 in the pre region, about half of the post-region value of +0.071. Post-region N − F therefore mixes the cost of fusing *fresh* rules with the cost of *stale* rules. The total post-region N − F is reported beside H1 as "cost of rule authority", and only the DiD may be called the cost of staleness.

**H2 uses Shapley values, with a conjunctive claim rule** (specification Amendment 1, D-3 rejected). Shapley values use all 16 coalitions, so the primary estimand uses the whole knockout design. Shapley's equal division of an interaction is the standard fair-attribution rule. Because G_re acts only after G_wd or G_add (§3), however, it can tilt credit toward withdrawal. So **withdrawal dominance** is claimed (for MCC, and likewise for MCSC with H2m) only if all three of these hold:
1. H2 rejects with Δ₂ > 0;
2. the **single-group contrast** MCC(K-{G_wd}) − MCC(K-{G_add}) has a positive point estimate, and its 95% interval is not entirely below 0. Each of these arms adds one group to F, with the other groups off;
3. φ(G_wd) has the largest point estimate of the four groups.

If H2 rejects but condition 2 or 3 fails, the result is reported as "withdrawal receives more Shapley credit than addition, but not robustly".

**Margins.**
- **The 0.03 MCC margin for H3 is a judgement.** It is half the pilot effect of maintenance itself (M-drift − F, +0.060), and of the same order as the neural-only detector's between-seed SD of post-region MCC (0.026). Both anchors come from the hypothesis-generating pilot and do not derive the margin. G1 is asked to confirm it (§14).
- **The 0.05 MCSC margin for H3m** is five percentage points of class-balanced correct rule coverage. It is a judgement; G1 is asked to confirm it (§14).
- **Secondary ratio.** Δ₃ divided by the same scenario's M-drift − F effect is reported. It shows whether equivalence is trivial in scenarios where maintenance itself is worth little.

**RQ4** is estimation-only. For each arm A and seed, it uses the per-window differences against F: ΔMCC_w and Δcoverage_w. Results reported:
- their post-region means;
- the area between the per-window MCC trajectories of A and F, as the row-weighted sum of ΔMCC_w;
- the same area for coverage;
- a joint 95% bootstrap region over seeds.

No ratio of the two is reported, because coverage differences near zero make it unstable.

**RQ5 moderator prior** ("surrogate rules help only on valid-but-unfaithful rows"). Its estimand is estimation-only. Each rule's state is classified from window w − 1 evidence, and the rows that rule decides in window w are then scored. This prevents the state from being selected on the outcome being scored. The estimand is the per-seed MCC difference of M-drift − N on rows decided by rules that were valid but unfaithful in w − 1, compared with the same difference on rows decided by rules in other states. Results are reported with intervals, and by provenance (P1, P2).

### 8.2 Tests and multiplicity

- **Primary test.** A paired t-test on seed-level differences, with t-intervals. Equivalence uses two one-sided tests (TOST) with a 90% interval.
- **Robustness.** A sign-flip randomisation test (100,000 flips, fixed RNG seed) and a 20%-trimmed mean are reported alongside.
- **Multiplicity.**
  - Holm at familywise α = 0.05, separately within Family A and within Family B, per scenario.
  - The two families are separate claims about different endpoints. Across both, the familywise error rate is at most 0.10, and this is stated wherever results are reported.
  - No gatekeeping: every hypothesis is tested whatever the others show.
- **H3 and H3m each have four outcomes, assigned in this order of precedence:**
  1. *equivalent*: TOST rejects. If the 95% interval also excludes 0, the result is reported as "equivalent, with a difference smaller than the margin".
  2. *superior*: TOST does not reject, and the 95% interval lies above 0.
  3. *inferior*: TOST does not reject, and the 95% interval lies below 0.
  4. *inconclusive*: none of these.

  A superior or inferior result is a finding, not a failure of the test.
- **Always reported.** Effect sizes and intervals are reported for every estimand.

### 8.3 Secondary contrasts

These are estimation-only, with intervals and no claims based on p-values:
- the same estimands on PR-AUC;
- total post-region N − F;
- M-lag − M-drift, M-lf − M-drift and M-lf − M-per;
- exact four-player Shapley values, with interactions, for MCC and MCSC. These are reported with the caveat that Shapley credit moves part of G_re's conditional effect to the groups it depends on, G_wd and G_add;
- the single-group contrasts v({g}) − v(∅) for each group, and v({G_wd}) − v({G_add}) (also used in the H2 claim rule);
- full-context effects v(all) − v(all∖g);
- all factor contrasts (§6);
- the completed-transaction-matched sensitivity (§4);
- the Δ₃ ratio (§8.1);
- the row-strata decomposition, as a consistency check only. Its retained stratum is zero by construction and is never reported as a finding.

### 8.4 Programme-level synthesis (D4)

**Model.** For each confirmatory estimand, a random-effects meta-analysis across the confirmatory scenarios. Each scenario contributes its seed-mean difference and standard error. Settings:
- REML for τ²;
- the Hartung–Knapp–Sidik–Jonkman interval with the modification that the scale factor q is replaced by max(1, q), on t with k − 1 degrees of freedom;
- τ² and I² are always reported. A 95% prediction interval is reported only when k ≥ 4. It then uses t on k − 2 df, which is wide, and that is stated. For k < 4 it is suppressed as uninformative.

**Which scenarios are pooled.**
- **Primary synthesis: SC2–SC4, plus SC5 only if comparable.** SC5 is comparable if its scenario protocol defines a reference split giving pre and post regions comparable to SC2–SC4's. Otherwise SC5 is reported separately and not pooled.
- **Sensitivity syntheses:**
  - adding SC1;
  - leaving out each scenario in turn.

**Interpretation.** SC1–SC4 share the training partition and some pre-region rows (§5.5). The random-effects estimate is therefore a summary across *these streams*. It is not an estimate for a population of environments. Only SC5 bears on environmental generality.

**Claims of a consistent direction (H1, H2, H5, H2m)** require all four of:
1. the HKSJ 95% interval excludes 0;
2. the point estimate has the same sign in every pooled scenario, or in all but one when k ≥ 4;
3. no pooled scenario has a 95% interval entirely of the opposite sign;
4. for a claim beyond CIC-IDS2017, SC5 also has the same sign. Without SC5, the claim is limited to CIC-IDS2017 streams.

**Claims of equivalence (H3, H3m)** require all three of:
1. the HKSJ 90% interval lies within the margin;
2. every pooled scenario's 90% interval lies within twice the margin;
3. no pooled scenario is classified *superior* or *inferior* under the §8.2 precedence.

**Otherwise** results are reported per scenario as heterogeneous. Per-scenario results always come first.

### 8.5 Seed count: blinded sample-size re-estimation

**Pilot.** Accepted Stage-8/9 SC1 results for 5 seeds. These are unblinded exploratory evidence, used only for planning:

| Contrast | Mean | SD |
|---|---:|---:|
| N − F, post region | +0.071 | 0.031 |
| N − F, difference-in-differences (H1) | +0.037 | 0.016 |
| M-drift − N, post region (H5) | −0.012 | 0.038 |
| M-drift − M-per, post region (H3) | −0.006 | 0.062 |

The SD for H3 is uncertain. With 4 df its 80% upper confidence limit is about 0.096.

**H3 power (TOST, margin 0.03, α = 0.0125 = the worst Holm level in Family A; Monte Carlo).** Each cell gives power at a true mean of 0 / at the pilot mean of −0.006:

| SD | n = 40 | n = 60 | n = 80 | n = 100 |
|---|---|---|---|---|
| 0.040 | 0.98 / 0.93 | 1.00 / 0.99 | 1.00 / 1.00 | 1.00 / 1.00 |
| 0.062 | 0.55 / 0.47 | 0.84 / 0.74 | 0.96 / 0.89 | 0.99 / 0.94 |
| 0.080 | 0.13 / 0.12 | 0.43 / 0.38 | 0.73 / 0.64 | 0.85 / 0.73 |
| 0.096 | 0.01 / 0.01 | 0.12 / 0.11 | 0.41 / 0.36 | 0.56 / 0.50 |

No fixed n is adequate across the plausible range of SDs. The seed count is therefore set by a **blinded re-estimation**, pre-registered here:

1. Run seeds n₀ = 40 of each scenario's block, all arms.
2. Automated evaluator code computes, per scenario, the *blinded* one-sample second moment of the H3 differences about zero, s²_b = Σd²/(n₀ − 1). This is the Kieser & Friede (2003) lumped variance. It is never smaller than the true variance, so using it is conservative.
   - The code outputs only n_final.
   - It outputs no mean, no SD and no test result.
   - Nobody views the differences.
3. n_final is the smallest multiple of 10 that gives 0.80 TOST power at a true mean of 0, margin 0.03, α = 0.0125 and SD = s_b, bounded to [40, 120].
4. Run seeds up to n_final in that scenario's block. If even 120 does not reach 0.80, H3 for that scenario is declared underpowered *before unblinding*, and its result is reported with that label.
5. The rule is not changed after step 2. The small amount of information carried by n_final is acknowledged.

**Other hypotheses at n = 40:**
- **H1** (pilot dz ≈ 2.3) has power near 1.
- **H5** at the pilot effect −0.012 (SD 0.038) has power of about 0.5. A null H5 is therefore a likely outcome and is not evidence of no effect. The interval is the result.
- **H2 and H2m** have no pilot, so their power is unknown and is stated as such.

### 8.6 Missing and failed runs

- Every run is retained.
- A failed seed is never replaced or redrawn.
- A seed with any failed arm is excluded from every within-seed contrast, and the exclusion is reported.
- If more than 10% of a scenario's seeds fail, that scenario's confirmatory tests are void. It is reported descriptively only and is excluded from the synthesis.

### 8.7 Outcome-to-claim map (pre-registered)

This map fixes, before any outcome exists, what the manuscript says for each pattern of results (specification §12, S7). It applies at the synthesis level when the claim criteria of §8.4 are met, and otherwise per scenario. RQ1 and RQ2 lead in every pattern.

**Core pattern (RQ1, recovery and RQ5)**

| Pattern | Headline |
|---|---|
| **A.** H1 positive; M-drift − F > 0; H5 interval includes 0 or lies above it | "A rule layer sharing authority with an adaptive detector goes stale at a measurable cost. Maintenance recovers that cost, keeping a rule-based account for a stated share of decisions at no detectable detection loss against the detector alone." |
| **B.** H1 positive; M-drift − F > 0; H5 interval below 0 | "Stale rule authority costs detection. Maintenance reduces the cost but does not remove it. Rule authority has a residual price, and RQ4 quantifies the trade it buys." This is the cautionary result; it is reported as the finding, not hidden. |
| **C.** H1 not positive | "Under these drifts, rule-layer staleness did not measurably cost detection beyond the cost of fusion itself." RQ2 is reported without any recovery claim. The contribution narrows to the RQ1 staleness trajectories, RQ4 and the RQ5 sign. |

**Overlays**

| Overlay | Wording |
|---|---|
| **RQ2**, withdrawal dominance confirmed (§8.1 rule) | "Most of the recovery comes from withdrawing stale rules and handing their rows back to the adaptive detector, not from learning new rules." |
| **RQ2**, not confirmed | Attribution is reported as estimated. No dominance wording. |
| **RQ3**, equivalent | "Timing rule maintenance by the supervised drift signal gave no benefit over a fixed schedule, mirroring the model-retraining literature." |
| **RQ3**, superior | "Maintenance timed with detector updates by the supervised signal outperformed a fixed schedule." No attribution to drift detection as such. |
| **RQ3**, inferior | "A fixed schedule outperformed signal-timed maintenance." |
| **RQ3**, inconclusive | "The study could not distinguish the two within ±0.03 MCC." |

**Scope qualifiers**
- If scenarios disagree, there is no general headline. Each scenario's pattern is reported, and the heterogeneity is the result.
- If SC5 is absent or disagrees, every headline carries "on CIC-IDS2017 streams".
- Every headline carries the scope of specification §12: delayed complete labels, non-adversarial drift, binary flow detection and transparency as rule coverage.

## 9. Information timing and integrity (D5, D7)

**Information timing:**
- No detector, scheduler, updater, operator or threshold uses the boundary, future labels or future rows.
- Preprocessing, detector training, R0 and thresholds use training and development data only.
- Phase A is sealed before Phase B begins, and Phase B is read-only.

**Blinding:**
- No v2 treatment outcome is computed or viewed before RELEASE, on any scenario, including SC1. The only exception is the scoped reproduction run (§10), whose outcomes are already accepted.
- After RELEASE, outcomes stay sealed until V2-G4. The single exception is the automated n_final computation (§8.5).

**Analysis code:**
- It is frozen and hashed before RELEASE.
- Beforehand it is tested on synthetic streams, including a null construction in which every arm is a copy of one arm, and a planted-effect construction.

**Reporting:** figures and reports are generated from sealed evidence only. Null, inferior and heterogeneous results are reported with equal prominence.

## 10. Path to execution and gates

| Step | Content | Gate |
|---|---|---|
| V2-0 | This protocol; adversarial reviews; revisions | **V2-G1**: independent G1 passes; protocol frozen with a hash and a JSON manifest |
| V2-1 | SC5 selection from source facts only (§12); SC5 scenario protocol | SC5 protocol frozen before any v2 outcome |
| V2-2 | Implementation of the v2 harness: Phase A/B, groups and flags, the common evidence rule, M-per/M-lag/M-lf, P2, B2, analysis code, blinded re-estimation | **V2-G2a**: synthetic tests pass. They must show Phase-A/B isolation, that all-off equals F and all-on equals M-drift, the coalition identities, and the null and planted-effect analysis tests |
| V2-2b | Reproduction run | **V2-G2b** (below) |
| V2-3 | Compute budget from **synthetic** timing only | If infeasible, reduce in this order, before RELEASE, with a record:
1. the λ levels re-scored;
2. factor-module seeds, but never below 10;
3. n_max, but never below 40.

No D2 factor may be dropped by this protocol. Dropping one breaches specification D2 and requires a specification-level adjudication by the project owner |
| V2-4 | RELEASE | **V2-G3**: an explicit versioned RELEASE by the project owner, recorded in the resume |
| V2-5 | Execution of seeds 1–40 for all scenarios and arms; blinded re-estimation; remaining seeds; everything sealed | — |
| V2-6 | Verification | **V2-G4**: integrity, isolation and completeness verified before any outcome is read |
| V2-7 | Analysis exactly as §8; reporting | — |

**Reproduction gate V2-G2b.**
- **Mode.** The v2 harness runs in *reproduction mode*: the accepted evidence construction (lifecycle §4), the accepted RNG constants and the accepted trigger semantics.
- **Inputs.** SC1, the historical seed-0–4 checkpoints and R0.v2.
- **Pass criterion.** With all groups on, it must reproduce the accepted Stage-8 per-seed post-region MCC for C, D-drift and D-periodic, and the accepted λ = 1 equality, within 1 × 10⁻⁹ absolute.
- **Permission needed.** This run deserializes the historical checkpoints. The resume forbids that "for treatment before RELEASE". The run therefore needs its own **scoped reproduction RELEASE** from the project owner, limited to SC1 and seeds 0–4. Its outcomes are already accepted and unblinded, so it exposes no v2 outcome. This protocol does not grant that RELEASE.
- **Scope.** V2-G2b verifies reproduction mode only. The v2 production path, meaning the common evidence rule, the disarm rule and seed-derived RNG, is verified only by the synthetic tests of V2-G2a. Its correctness on real data rests on those tests.
- **Simulation before freeze.** V2-G2a also simulates the operating characteristics of the blinded re-estimation (§8.5): type-I error at the margin, and power across the SD grid.
- **Fallback.** If the RELEASE is not granted, or the bytes are unavailable on the execution host, V2-G2b runs against an independently reconstructed synthetic fixture. G1 must accept that substitution.

## 11. Reuse of Stage-10A artifacts (specification §7)

| Artifact | Decision |
|---|---|
| Original CIC-IDS2017 source receipts | **Reused** |
| Stage-10A/B/C stream definitions and frozen row identities | **Reused** as SC2/SC3/SC4 without change |
| Stage-8 `cicids2017_sudden_benign_v1` scenario | **Reused** as SC1 (the hypothesis-generating scenario) |
| Accepted preprocessing state `4527f772…` | **Reused** for SC1–SC4 |
| System-A architecture; R0.v2 procedure; lifecycle operator | **Reused** as B1, P1 and the operator. Group flags and the common evidence rule are added. Accepted behaviour is verified by V2-G2b in reproduction mode |
| Historical System-A checkpoints (seeds 0–4) and R0.v2 rules | **Not reused** for v2 estimands. Used only in V2-G2b |
| Stage-10A controller, Phase-A join, handoff, escrow and reporting components | **Candidates.** Reused only if they pass V2-G2a; decided at V2-2 |
| Stage-10A five-seed E1/E2/E3 family, R/S registry and the 19-field 10A record | **Not reused.** They stay frozen artifacts, on HOLD |

## 12. Scenarios and second-dataset selection (D3)

| ID | Scenario | Role |
|---|---|---|
| SC1 | Sudden covariate shift of the benign source (Stage-8 primary) | Hypothesis-generating: reported in full, pooled only in sensitivity |
| SC2 | Class-conditional attack shift within one family, DoS GoldenEye (10A definition) | Confirmatory |
| SC3 | Gradual covariate shift of the benign source (10B definition); post region from ramp start | Confirmatory |
| SC4 | Introduction of an unseen attack family, Bot (10C definition) | Confirmatory |
| SC5 | Independent dataset with natural temporal order (natural drift) | Confirmatory; the only environmental replication |

SC1–SC4 are pseudo-chronological CIC-IDS2017 streams. Corrected CIC-IDS2017 variants may only be added as labelled sensitivity analyses.

**SC5 selection** follows the frozen S10-04 criteria and is completed and frozen before any v2 treatment outcome exists.
1. **Candidates.** At minimum, three are assessed from source facts:
   - **CSE-CIC-IDS2018.** Same feature semantics. Its weakness is that it comes from the same producing institute.
   - **UNSW-NB15.** Different producer and features. The claim narrows to "same design, different feature semantics".
   - **One NetFlow dataset from a production network.** Its label provenance must be assessed explicitly.

   Published label-error audits are part of the assessment.
2. **No outcomes in selection.** No detector is trained and no arm is scored during selection.
3. **Selection rule.** First, the eligible candidate with the strongest independent-environment provenance. On a tie, the one with the least distortive feature mapping. Rejections are kept with their reasons.
4. **SC5 scenario protocol.** It covers all 19 master pre-outcome fields, including:
   - the split on the natural time order;
   - latency in SC5's own time units;
   - SC5's own fixed schedule for M-per, derived as in trigger-ablation §5 from SC5's stream length;
   - either a reference split giving comparable pre and post regions, or a declaration that SC5 is analysed separately (§8.4).
5. **If no candidate is eligible,** dropping SC5 breaches specification D3 (MAIN §11.4) and requires a specification-level adjudication by the project owner. Only if that adjudication allows it is SC5 dropped; the environmental claim then narrows, and the Q1 target in specification §8 is reassessed.

## 13. Relation to the master protocol v1.1 and claim boundaries

**Master v1.1** governs the frozen Stage-10 programme. This study adopts these master rules:
- the paired seed as the causal unit;
- separate reporting before pooling;
- outcome-blind selection;
- the claim boundaries;
- preservation of failures.

It departs from master v1.1 and the accepted protocols in six places, each required by MAIN §11 or by this protocol's design:
- seeds chosen by blinded re-estimation, in new disjoint blocks (not an extension of Stage-8's n = 5 after inspection);
- the v2 arm set;
- the v2 families;
- the common evidence rule;
- the uniform disarm rule (§5.3);
- seed-derived replay RNG.

| Master obligation | Disposition |
|---|---|
| 1, 2, 3, 4 | SC2, SC3, SC4, SC5 |
| 5 Corrected-CICIDS sensitivity | Optional labelled sensitivity |
| 6 Selection assurance | Validation-gate factor |
| 7 Withdrawal / authority sensitivity | Knockouts and λ |
| 9 MCSC triangulation | Family B and the RQ4 outcomes |
| 11 Comparator clock | M-per, M-lag and M-lf |
| 13 Second backbone | B2 FT-Transformer (residual-MLP fallback, §6) |
| 14 Label-free monitor | M-lf |
| 15 Novelty refresh | Literature re-run January–February 2027 and before submission |
| 8 Evidence-horizon sensitivity | **Adopted** as a Phase-B factor (§6): windows of 5,000, 10,000 and 15,000 rows |
| 10 Bootstrap granularity | **Not adopted** (decided 18 December 2026). v2 inference is at seed level with n ≥ 40 and uses no within-seed bootstrap |
| 12 Operational stress | **Not adopted** (decided 18 December 2026). No operational or deployment claim is made (specification §12) |

**Claim boundaries:**
- All claim rules in specification §2 apply. So do the scope and definitions in specification §12: drift terminology and scenario mechanism labels; complete delayed labels; a non-adversarial threat model; binary flow classification with conjunctive rules and convex fusion; transparency as rule coverage; and logical time.
- **Within CIC-IDS2017.** SC1–SC4 results describe fixed pseudo-chronological CIC-IDS2017 streams. They are not natural production drift.
- **Generality.** No claim holds across environments without SC5.
- **Architecture.** No claim of architecture invariance holds beyond B1 and B2.
- **Analyst usefulness.** Nothing is claimed.
- **RQ3.** An *equivalent* or *schedule-favouring* result is presented as the rule-layer counterpart of the model-retraining literature. An M-drift advantage is described as an advantage of maintenance timed with detector updates by the supervised signal (§4).

## 14. Open items for G1

These are left open for the reviewer. None is decided by default.

**Departures from the governing specification: adjudicated.** Protocol v0.3 declared three departures. On 18 December 2026 Claude adjudicated them on the project owner's explicit delegation, and they are recorded as specification Amendment 1 and MAIN Section 11.8:
- **D-1, four operator groups: adopted.**
- **D-2, RQ1 primary as a difference-in-differences: adopted.**
- **D-3, single-group RQ2 primary: rejected.** Shapley values stay primary, with the conjunctive claim rule in §8.1.

G1 may still challenge these decisions. Any change would need a further recorded amendment.

**Declared for G1: seed counts in the factor modules.** MAIN §11.4 D4 asks for seeds chosen by power, at least 10 per scenario. The factor modules (§6) use 10 seeds without a power calculation, because they are estimation-only and make no confirmatory test. This protocol reads D4's power requirement as applying to the confirmatory families. G1 should confirm that reading or require a power-based count.

**Concept-level decisions (18 December 2026).** These were taken on the project owner's standing delegation, after a concept-level audit:
- **Endpoint families.** Holm runs within two separate families, MCC and MCSC. They are different constructs, detection and transparency, and their claims are always stated separately. The familywise error across both, at most 0.10, is stated with every result.
- **Margins.** 0.03 MCC and 0.05 MCSC are kept as declared judgements (§8.1).
- **B2** is the FT-Transformer, with a declared fallback (§6).
- **Master obligations.** 8 is adopted as a factor; 10 and 12 are not adopted (§13).
- **Scope and definitions** are fixed by specification §12, and **interpretation** by §8.7.

**Left for G1.** These are technical review items:
1. the four-group mapping in §3, including the atomic treatment of replacements and the assignment of §§16–17 re-evaluation to G_add;
2. the blinded re-estimation rule, its bounds of 40 and 120, and what n_final reveals;
3. the common evidence rule, which replaces the accepted M-drift evidence construction.

**Left for the project owner at V2-G2b.** A scoped RELEASE for the reproduction run, or acceptance of the synthetic-fixture substitute. This is a permission to deserialize historical checkpoints, so it is never inferred.

## 15. Revision record

**v0.1 → v0.2 (18 December 2026).** An independent adversarial review found 3 blockers, 11 major findings and 7 minor findings. Each factual claim was checked against the files before the protocol was revised. The main changes:
- **Operator groups.** A complete transition mapping, a fourth group (G_cr) and the identity "all off = F" (§3).
- **H2.** Redefined as single groups added to F (§8.1).
- **H1.** Redefined as a difference-in-differences.
- **Multiplicity.** The fixed sequence is replaced by Holm within two endpoint families, so MCSC is now confirmatory as the specification requires.
- **Seed count.** The fixed 40 is replaced by a blinded re-estimation, after the claimed power was shown to hold only at a true mean of 0 and the pilot SD's 80% upper limit.
- **Evidence rule.** A common rule for every maintained arm, so H3 isolates timing (§5.4).
- **Schedule comparator.** The count-matched schedule is dropped (k_s was 4 in every pilot seed), and M-lag is added.
- **Seeds.** Disjoint blocks per scenario, with inference stated as conditional on each stream.
- **P2.** Made independent of the detector.
- **Latency levels.** Set to the accepted 0, 5,000 and 10,000 (20,000 removed).
- **Reproduction gate.** Now requires a scoped RELEASE.
- **Compute check.** Synthetic timing only.
- **Synthesis.** Explicit claim rules for SC5 and for equivalence.
- **M-lf.** The ECDF is built on development data, and disarm rules are added.
- **Minor fixes.** Completed gate list, demotion at first failure, indeterminate states, withdrawal reasons, the HKSJ variant, outcome definitions, and departures from the master protocol recorded explicitly.

**v0.2 → v0.3 (18 December 2026).** A second review pass marked 15 of the 21 v0.1 findings resolved and 6 partly resolved, and found 11 new defects. Each was verified against the trigger-ablation protocol, the stream-time contract and the lifecycle protocol. Changes:
- **Snapshot timing (N1).** The snapshot follows trigger-ablation §6: the opportunity opens last and uses the checkpoint effective at t + 1. v0.2's wording would have superseded every M-drift transaction.
- **Operator mapping (N2, N3).** It now covers §§16–18, and the operator acts on the published state only.
- **Specification departures (N4).** D-1 to D-3 are declared for adjudication.
- **Disarm rule (N5).** The change to M-drift semantics is disclosed, and M-lag is defined on opened opportunities.
- **RQ5 moderator (N6).** Rule states come from window w − 1.
- **Provenance (N7).** The P1° arm keeps provenance and the gate unconfounded.
- **H3 outcomes (N8).** They have an order of precedence.
- **Prediction interval.** Suppressed when k < 4.
- **D2 factors (N10).** The protocol can no longer drop them.
- **Smaller items (N11).** Insufficient generation rows, the scope of V2-G2b, the SC5 schedule, and simulation of the re-estimation.
- **Margin.** It is now stated as a judgement.

**Status.** The v0.3 changes have not been through a third review pass. G1 must review the whole of v0.3 before it is frozen.

**v0.3 → v0.4 (18 December 2026).** The three declared departures were adjudicated: D-1 and D-2 adopted, D-3 rejected. The specification (Amendment 1, §11) and MAIN (Section 11.8) record the decisions.
- **H2 and H2m** return to Shapley values. The conjunctive withdrawal-dominance rule is added (§8.1).
- **Single-group contrasts** move to §8.3.
- **§3 and §14** now cite the amendment instead of asking G1 to confirm the departures.

No other design element changed. G1 must still review the whole of v0.4 before it is frozen.

**v0.4 → v0.5 (18 December 2026).** A concept-level audit found ten items used but undefined or open. They are settled as follows:
- **Scope and definitions** are fixed in specification Amendment 2 (§12) and MAIN §11.9: drift terminology and mechanism labels, labels, threat model, task and rule class, transparency, and time.
- **Outcome-to-claim map** added (§8.7).
- **B2** changed from the residual MLP to the FT-Transformer, with the residual MLP as fallback.
- **Master obligation 8** adopted as an evidence-horizon factor.
- **Open items** 2, 3, 6 and 7 decided (§14).

G1 must still review the whole of v0.5 before it is frozen.

**v0.5 → v0.6 (19 December 2026).** An alignment check against MAIN found wording that had drifted. No design choice changed:
- M-per is stated as budget-matched (same opportunity cap and evidence rule), as MAIN §3 requires;
- scenarios carry MAIN §11.9's construction-mechanism labels;
- dropping SC5 is stated as a breach of D3 needing the owner's adjudication, as dropping a D2 factor already was;
- the factor modules' unpowered seed count is declared for G1 against D4 (§14).

G1 reviews v0.6.
