# Study protocol

**Version:** draft v0.7, 19 December 2026. **Status:** DRAFT. It is not complete, not independently reviewed and not frozen. §14 lists what is still to be specified.
**Governed by:** [`research-gap.md`](research-gap.md). "D1–D7", "Amendment 1" and "Amendment 2" refer to it.

**What this document is.** The concrete study design required by the research gap. It must be complete, independently reviewed and frozen before any experiment runs.

**What changed in v0.7.** v0.1–v0.6 (18–19 December 2026) leaned on documents and results from the project's earlier work, which is now archived and not used (decision log, 19 December 2026). v0.7 removes those dependencies:
- every rule that used to be cited from an earlier document is either stated here or listed in §14 as still to be specified;
- every number that came from earlier results is removed or listed in §14.

No design choice was changed.

---

## 1. Study in one paragraph

For each scenario and seed, the study:
- trains one detector;
- distils one rule layer;
- runs one adaptive neural trajectory over a time-ordered flow stream with delayed labels;
- records that trajectory and fixes it.

On the fixed trajectory it scores a family of rule-layer arms, which differ only in how the rule layer is maintained:
- not at all (neural-only);
- frozen;
- at drift-signal events;
- on a fixed schedule;
- with operator groups disabled.

Every maintained arm uses one common evidence rule (§5.4), so arms differ only in *when* the operator runs and *which* transitions it may publish. Arms are compared within seed. There are five scenarios: four controlled CIC-IDS2017 streams and one independent dataset. Seeds are disjoint per scenario, and their number is fixed by a pre-registered blinded re-estimation (§8.5).

## 2. Terms

- **Neural trajectory (Phase A).** For one scenario and seed: everything the detector does over the stream. That is its predictions, its supervised error monitor, label maturation, replay selection and neural updates. It is computed once, without any rule layer, and then fixed. Every rule-layer arm reads it, and no arm can change it.
- **Rule-layer arm (Phase B).** A rule-layer policy applied read-only to a fixed trajectory.
- **Hybrid score.** On rows covered by a resolved active rule ("rows decided with rule authority"), the score is λ·neural + (1 − λ)·symbolic. Elsewhere it is the neural probability.
- **Boundary.** The evaluator-only index where the scenario's controlled change begins. It is never an input to any detector, scheduler, updater or operator.
- **Pre and post region.** The rows before the boundary, and the rows at or after it. For a gradual shift, the post region starts at the start of the ramp.
- **Opportunity.** One invocation of the rule-maintenance operator. Each arm has a cap of 4 per stream.
- **Transaction.** An opened opportunity whose candidate generation and validation run under §5.4. It ends in one of three ways:
  - *completed:* validation finished and transitions were published;
  - *superseded:* a new neural checkpoint took effect before validation finished, and nothing was published;
  - *censored:* the stream ended first.

## 3. Operator groups (complete mapping)

**What the flags control.** This protocol defines four groups and maps every transition and side effect of the lifecycle operator to exactly one of them. Candidate generation, validation and bootstrap evaluation **run in every maintained arm**, whatever the flags. The flags control only which transitions may be *published*, so evidence is identical across knockouts.

| Group | Transitions and side effects published only when the group is on |
|---|---|
| **G_add: integration and re-evaluation** | `new_addition`; `refined` with its paired `refined_predecessor` (one atomic replacement); `merge_consolidation` with the `merged` inputs (atomic); cross-class replacement in which the candidate dominates and the incumbent is demoted (atomic); publication of an `unresolved_cross_class_conflict` relation, which changes abstention; every outcome of re-evaluating existing rules against each other: same-class consolidation, cross-class demotion or a conflict relation |
| **G_wd: failure withdrawal** | Demotion of an active incumbent after a failed completed validation; retirement after the second consecutive failure (`retired`, `retired_failed`). The failure can be `quality_failed` or `evidence_insufficient` |
| **G_re: reactivation** | `demoted → active` and `retired → active` (`reactivated`), including when an exact semantic match reappears |
| **G_cr: confidence refresh** | Updating a retained rule's confidence score at completed opportunities |

- **Completeness.** If the implementation publishes any effect not in this table, the implementation-stage tests fail. The failure is not resolved by assigning the effect to a group after the fact.
- **The operator acts on the published state only.** It never acts on a shadow state with all groups on. Consequences:
  - A failed completed validation whose demotion cannot be published (G_wd off) is logged as `withdrawal_suppressed`, and the rule's failure streak does not advance.
  - Reactivation applies only to rules that are demoted or retired in the published state.
  - Synthetic coalition fixtures test these rules for every coalition.
- **Atomic replacements stay whole.** A replacement inside G_add includes withdrawal of the incumbent. It is not split across groups, because a successor rule published while its predecessor stays active is not a valid rule-base state.
- **All groups off is F.** It publishes nothing, which is identical to F; F has no confidence refresh. The synthetic tests must prove this identity on every fixture.
- **All groups on is M-drift.**
- **Reactivation depends on other groups.** G_re can act only on rules demoted or retired in the published state, which happens through G_wd or through an atomic G_add replacement or re-evaluation. A coalition with G_re but without either is structurally equal to the same coalition without G_re. This is reported as a structural property, not as a finding.

## 4. Arms

Every arm runs on the same Phase-A trajectory per scenario and seed (D1).

| Arm | Rule layer | Opportunities open at | Role |
|---|---|---|---|
| **N** | none (λ = 1) | — | Neural-only reference |
| **F** | R0, frozen | — | Frozen-rule comparator; the empty coalition |
| **M-drift** | R0, all groups | Events of the shared supervised neural-error monitor, which also trigger neural updates | Primary maintained arm; the full coalition |
| **M-per** | R0, all groups | Four logical clocks equally spaced over the stream | Primary schedule comparator, budget-matched to M-drift: the same cap of 4 opportunities and the same evidence rule (§5.4) |
| **M-lag** | R0, all groups | Each *opened* M-drift opportunity's clock plus 10,000 rows, so M-lag opens exactly as many opportunities as M-drift | Secondary: separates timing by the drift signal from immediacy after a neural update |
| **M-lf** | R0, all groups | Events of the label-free input-shift monitor (§5.3), which does not trigger neural updates | Secondary trigger-signal contrast (D2) |
| **K-{S}** | R0, groups S on | as M-drift | The 14 non-empty proper subsets S of {G_add, G_wd, G_re, G_cr}; RQ2 |

- **What M-drift − M-per measures.** Maintenance timed by the shared supervised drift signal against maintenance on a fixed schedule, under one evidence rule.
- **M-drift is synchronised with neural updates.** The M-drift signal is the one that triggers neural updates. An M-drift advantage is therefore reported as an advantage of *maintenance timed with detector updates by the supervised signal*, not of drift detection as such.
- **M-lag and M-lf are descriptive only.** No causal attribution rests on them.
- **The budget is matched by cap and evidence rule.** Realised counts are reported, not forced equal: opened, completed, superseded and censored transactions per arm. A sensitivity analysis restricted to seeds in which M-drift and M-per completed the same number of transactions is reported descriptively.

## 5. Shared design

### 5.1 Detector, preprocessing and rule layer

- **Preprocessing** is fitted on each scenario's training partition only.
- **Detector B1** is an MLP with two hidden layers of 128 and 64 units, ReLU and dropout 0.10, with one input per flow feature. It is trained per seed on the training partition. The threshold maximises development MCC. Training settings and the tie-break: §14.
- **Rule layer R0 (provenance P1)** is distilled per seed. A depth-4 surrogate tree is fitted to the detector's decisions; rules are extracted from it and pass the acceptance gate of §5.4. Extraction details: §14.
- **Fusion.** λ = 0.5 for the primary analysis. For each λ, the threshold is selected on development data before the stream.

### 5.2 Neural adaptation (Phase A, shared)

- Test-then-update.
- Label latency of 5,000 rows.
- **Drift monitor:** ADWIN (δ = 0.002, checked every 32 rows) on the neural-only delayed hard error. A detection triggers a neural update.
- **Replay and anchor sampling:** their RNG seeds are derived from the study seed, as SHA-256 of `"v2:<scenario>:<seed>:<stream>"` truncated to 64 bits. Seed-to-seed variation therefore includes replay sampling.
- The replay buffer, anchor set, optimizer and update budget: §14.

A difference in the neural trajectory between any two arms is a critical defect.

### 5.3 Label-free input-shift monitor (M-lf only)

- **Statistic.** For each arriving row, the squared Mahalanobis distance of its preprocessed features. The mean and a Ledoit–Wolf shrinkage covariance are fitted on the **training** partition.
- **Transform.** The distance is mapped through its empirical CDF on the **development** partition, which was held out from that fit. The result lies in [0, 1], and is approximately uniform when there is no shift.
- **Detector.** ADWIN (δ = 0.002, checked every 32 rows) on the transformed value. ADWIN resets after each detection.
- **Inputs.** Only arrived inputs, no labels. It is identical across arms and never triggers neural updates.
- **Disarm rule (every triggered arm, M-drift included).** A detection while a transaction is pending is logged and does not consume a slot, so no triggered arm loses budget to its own pending work.
- **Expected firing.** Benign-source shifts and attack bursts. Both are part of what it measures.

### 5.4 Common evidence rule (every maintained arm)

Every maintained arm uses one evidence rule, whatever opens its opportunities. At an opportunity clock t:
1. **Ordering.**
   - Prediction t is committed.
   - Labels due at t are released.
   - All shared detector and neural actions caused by clock t complete.
   - The opportunity is opened **last**.
2. **Snapshot.** The checkpoint captured is the one **effective for prediction t + 1**. This includes a neural update caused by the same clock-t event, so an M-drift opportunity works on the newly adapted detector.
3. **Generation evidence.** The most recent 10,000 rows whose labels have matured by t. If fewer exist, the opportunity is `insufficient_generation_rows`: it consumes its slot and publishes nothing.
4. **Validation evidence.** The next 10,000 rows predicted by the snapshot checkpoint, with labels used as they mature. Fidelity uses the decisions actually deployed and **stored** for those rows, never re-scored decisions.
5. **Supersession.** If a different neural checkpoint takes effect before those 10,000 rows have been predicted, the transaction is superseded: nothing is published, and the slot is spent.
6. **Gate.**
   - point precision ≥ 0.80, and Wilson95 lower bound of precision ≥ 0.80;
   - point fidelity ≥ 0.90, and Wilson95 lower bound of fidelity ≥ 0.90;
   - at least 25 covered rows, and support ≥ 0.001;
   - bootstrap full-gate persistence ≥ 0.90;
   - at most 4 conditions.
7. **Incumbents** (subject to §3 under knockouts):
   - a first failed completed validation demotes the rule, which removes it from fusion;
   - a second consecutive failure retires it;
   - re-validation can reactivate it.

Because every maintained arm uses the same construction, the arm contrasts are not confounded by evidence rules. Supersession risk is part of timing, and is reported as such.

### 5.5 Seeds and units

- **Disjoint seed blocks per scenario:**
  - SC1: 1000–1119
  - SC2: 2000–2119
  - SC3: 3000–3119
  - SC4: 4000–4119
  - SC5: 5000–5119

  Each block is used in ascending order. The first n₀ = 40 are always run, and §8.5 fixes how many more.
- **What a seed controls:** detector initialisation, dropout, minibatch order, surrogate fitting, attribution and bootstrap sampling, and replay and anchor sampling. The data stream is fixed per scenario.
- **Scope of inference.** Inference is **conditional on each fixed stream**. Seed-level intervals describe algorithmic variability on that stream. They are not a sampling distribution over environments.
- **Shared structure.** If SC1–SC4 share their training partition or pre-region rows, their estimates are not independent environments. This limits the synthesis (§8.4).

## 6. Factor modules (D2)

**Design.** Each factor is varied one at a time from the primary configuration; interactions are not estimated. Each factor runs on all five scenarios, on the first 10 seeds of each block.

**Analysis.** Estimation only: effect sizes with 95% intervals, and no confirmatory tests. The 10 seeds are not chosen by power, and this is stated.

| Factor | Levels (primary first) | What changes | Arms |
|---|---|---|---|
| Trigger signal | supervised error; label-free input shift; schedule | Phase B only | M-drift, M-lf, M-per (core arms, so all seeds) |
| Rule provenance | P1 distilled; **P2 label-induced** | Phase B only | F′, M-drift′ and M-per′ (P2); M-drift° and M-per° (P1 with both fidelity criteria removed from the gate). The provenance contrast is P2 against P1°, so origin is not confounded with the gate |
| Authority weight | λ = 0.5; 0.7; 0.9 | Re-scoring only, with the threshold re-selected on development data | F, M-drift, M-per (all seeds) |
| Validation gate | on; accept-all | Phase B only | M-drift^acc, M-per^acc |
| Label latency | 5,000; 0; 10,000 rows | A new Phase A per level | N, F, M-drift, M-per |
| Evidence horizon | generation and validation windows of 10,000; 5,000; 15,000 rows | Phase B only | M-drift, M-per |
| Detector capacity | B1 MLP; **B2 FT-Transformer** | A new Phase A; R0 re-distilled from B2 | N, F, M-drift, M-per |

**P2 is independent of the detector:**
- The initial rules come from a depth-4 tree fitted to training labels on the 12 features with the highest mutual information with the training label.
- The P2 gate drops both fidelity criteria and keeps every other criterion.
- Maintained P2 arms generate candidates by fitting the same tree to matured labels on the same 12 features.
- No SHAP value, detector output or fidelity criterion enters P2 generation or acceptance. Fidelity is still *measured* as an outcome.

**Accept-all.** Every structurally valid candidate is published. Withdrawal of incumbents still applies.

**B2** is an FT-Transformer (Gorishniy et al., NeurIPS 2021). Each feature is embedded as a token and processed with self-attention, a materially different inductive bias from the MLP. Its configuration is the published default:
- 3 blocks, token dimension 192, 8 attention heads;
- feed-forward factor 4/3; attention dropout 0.2, feed-forward dropout 0.1, residual dropout 0;
- the same training budget and early-stopping rule as B1;
- B1's adaptation settings.

**Explainer.** P1 extraction and maintenance use SHAP. For B2 they use GradientExplainer, because DeepExplainer does not support attention layers. Sample sizes, seeds and feature selection are otherwise identical to B1. The change of explainer is part of the capacity contrast and is declared as such.

**Compute fallback.** If timing on synthetic data shows that B2 is infeasible, B2 becomes a tabular residual MLP: 3 blocks, width 256, batch normalisation, dropout 0.10. This is decided before the experiments and recorded. No architecture claim beyond the MLP family is then made.

**Independent dataset.** Its latency levels are expressed in its own time units, in its scenario specification.

## 7. Outcomes (D6)

Every outcome is computed per scenario, seed and arm.
- **Windows.** Non-overlapping windows of 5,000 rows that never cross the boundary. The final, shorter window of each region is kept and flagged. Window means are row-weighted.

**Detection:**
- MCC of the hybrid decision, over the pre and post regions and per window;
- PR-AUC, computed as average precision of the hybrid score;
- the secondary set: F1, FPR, precision and recall.

**Explanation:**
- **Coverage:** the share of rows decided with rule authority.
- **MCSC (macro correct symbolic coverage).** For class c, correct symbolic coverage is the share of true class-c rows that receive a resolved, correct symbolic prediction. Uncovered, conflict-abstained and symbolically wrong rows count as zero. MCSC is the unweighted mean over the benign and attack classes. Its components are always reported, so MCSC cannot hide whether a change came from benign or attack coverage, from correctness, or from abstention.
- **Churn and compatibility** between successive published rule-layer versions (Fard et al. 2016; Bansal et al. 2019).

**Staleness (RQ1).** Computed per rule and per window, for the rules active in that arm. In F, these are all the R0 rules throughout.
- **Evidence rows:** both quantities use the rows the rule covered in window w.
- **Validity `V_r(w)`:** the one-sided Wilson95 lower bound of class precision on those rows. It uses only labels matured by the end of window w + 1. Rows whose labels have not matured are excluded and counted.
- **Fidelity `F_r(w)`:** the one-sided Wilson95 lower bound of agreement with the neural decision deployed at each row.
- **States:**
  - *valid* if V ≥ 0.80; *invalid* if the Wilson95 upper bound is below 0.80; otherwise *indeterminate*;
  - *faithful* and *unfaithful* by the same construction, against 0.90;
  - NA with fewer than 25 covered rows.
- **Derived measures:**
  - occupancy of the four determinate states, plus the indeterminate and NA shares;
  - time to the first invalid state;
  - the share of rule-authority decisions made by invalid rules;
  - withdrawal lag: rows from a rule's first invalid window to the publication that withdraws it;
  - withdrawals classified by reason (quality failure, evidence insufficiency, atomic replacement, merge).

**Trigger and lifecycle:**
- detector events and their timing relative to the boundary (evaluator only);
- transactions by outcome (completed, superseded, censored);
- every lifecycle transition, with its group;
- rule-layer versions.

**Cost.** Wall-clock and CPU time per phase and arm, and the number of candidate evaluations.

**Run failure.** A crash, an integrity breach or missing output is a *run failure*. A censored or superseded transaction is a lifecycle event, not a failure.

## 8. Analysis plan

### 8.1 Estimands and confirmatory hypotheses

The seed is the unit; windows, rules, transactions and bootstrap draws are never treated as replicates. Each estimand is the mean over seeds of a within-seed difference.

**Family A: detection (MCC)**

| H | RQ | Estimand | Test | Expected direction |
|---|---|---|---|---|
| **H1** | RQ1 | **Cost of staleness:** Δ₁ = [MCC(N) − MCC(F)]_post − [MCC(N) − MCC(F)]_pre | one-sided, Δ₁ > 0 (§14) | positive |
| **H2** | RQ2 | **Shapley attribution:** Δ₂ = φ(G_wd) − φ(G_add), the exact four-player Shapley values of post-region MCC | two-sided | none registered |
| **H3** | RQ3 | **Timing:** Δ₃ = MCC(M-drift) − MCC(M-per), post region | equivalence within ±0.03 (TOST) | equivalence |
| **H5** | RQ5 | **Sign of maintained rule authority:** Δ₅ = MCC(M-drift) − MCC(N), post region | two-sided | uncertain |

**Family B: explanation (MCSC)**

| H | RQ | Estimand | Test |
|---|---|---|---|
| **H2m** | RQ2 | φ_MCSC(G_wd) − φ_MCSC(G_add), post region | two-sided |
| **H3m** | RQ3 | MCSC(M-drift) − MCSC(M-per), post region | equivalence within ±0.05 (TOST) |

**Why H1 is a difference-in-differences.** Fusing rules can cost detection before any shift. Post-region N − F therefore mixes the cost of fusing *fresh* rules with the cost of *stale* rules. The total post-region N − F is reported beside H1 as the "cost of rule authority", and only the difference-in-differences may be called the cost of staleness.

**H2 uses Shapley values, with a conjunctive claim rule** (Amendment 1). Shapley values use all 16 coalitions, so the primary estimand uses the whole knockout design. Because G_re acts only after G_wd or G_add (§3), Shapley credit can tilt toward withdrawal. So **withdrawal dominance** is claimed (for MCC, and likewise for MCSC with H2m) only if all three of these hold:
1. H2 rejects with Δ₂ > 0;
2. the single-group contrast MCC(K-{G_wd}) − MCC(K-{G_add}) has a positive point estimate, and its 95% interval is not entirely below 0;
3. φ(G_wd) has the largest point estimate of the four groups.

If H2 rejects but condition 2 or 3 fails, the result is reported as "withdrawal receives more Shapley credit than addition, but not robustly".

**Margins.** The ±0.03 MCC margin for H3 and the ±0.05 MCSC margin for H3m (five percentage points of class-balanced correct rule coverage) are judgements. Their justification is open (§14). A secondary ratio is reported: Δ₃ divided by the same scenario's M-drift − F effect. It shows whether equivalence is trivial in scenarios where maintenance itself is worth little.

**RQ4** is estimation-only. For each arm A and seed, it uses the per-window differences against F, ΔMCC_w and Δcoverage_w:
- their post-region means;
- the area between the per-window MCC trajectories of A and F, as the row-weighted sum of ΔMCC_w;
- the same area for coverage;
- a joint 95% bootstrap region over seeds.

No ratio of the two is reported, because coverage differences near zero make it unstable.

**RQ5 moderator** ("surrogate rules help only on valid-but-unfaithful rows"). Estimation-only:
- each rule's state is classified from window w − 1 evidence, and the rows that rule decides in window w are then scored, so the state is not selected on the outcome being scored;
- the estimand is the per-seed MCC difference M-drift − N on rows decided by rules that were valid but unfaithful in w − 1, compared with the same difference on rows decided by rules in other states;
- reported with intervals, and by provenance (P1, P2).

### 8.2 Tests and multiplicity

- **Primary test.** A paired t-test on seed-level differences, with t-intervals. Equivalence uses two one-sided tests (TOST) with a 90% interval.
- **Robustness.** A sign-flip randomisation test (100,000 flips, fixed RNG seed) and a 20%-trimmed mean, reported alongside.
- **Multiplicity:**
  - Holm at familywise α = 0.05, separately within Family A and within Family B, per scenario.
  - The two families are separate claims about different endpoints. The familywise error rate across both is at most 0.10, and this is stated wherever results are reported.
  - No gatekeeping: every hypothesis is tested whatever the others show.
- **H3 and H3m each have four outcomes**, assigned in this order of precedence:
  1. *equivalent:* TOST rejects. If the 95% interval also excludes 0, the result is "equivalent, with a difference smaller than the margin";
  2. *superior:* TOST does not reject, and the 95% interval lies above 0;
  3. *inferior:* TOST does not reject, and the 95% interval lies below 0;
  4. *inconclusive:* none of these.

  A superior or inferior result is a finding, not a failure of the test.
- **Always reported:** effect sizes and intervals for every estimand.

### 8.3 Secondary contrasts

Estimation-only, with intervals and no claims based on p-values:
- the same estimands on PR-AUC;
- the total post-region N − F;
- M-lag − M-drift, M-lf − M-drift and M-lf − M-per;
- exact four-player Shapley values, with interactions, for MCC and MCSC. They are reported with the caveat that Shapley credit moves part of G_re's conditional effect to the groups it depends on;
- the single-group contrasts v({g}) − v(∅) for each group, and v({G_wd}) − v({G_add});
- full-context effects v(all) − v(all∖g);
- all factor contrasts (§6);
- the completed-transaction-matched sensitivity (§4);
- the Δ₃ ratio (§8.1).

### 8.4 Programme-level synthesis (D4)

**Model.** For each confirmatory estimand, a random-effects meta-analysis across the confirmatory scenarios. Each scenario contributes its seed-mean difference and standard error.
- REML for τ².
- The Hartung–Knapp–Sidik–Jonkman interval, with the scale factor q replaced by max(1, q), on t with k − 1 degrees of freedom.
- τ² and I² are always reported. A 95% prediction interval is reported only when k ≥ 4; it then uses t on k − 2 df, which is wide, and this is stated.

**Pooled scenarios:**
- **Primary synthesis:** SC2–SC4, plus SC5 if its scenario specification defines pre and post regions comparable to theirs. Otherwise SC5 is reported separately and not pooled.
- **Sensitivity syntheses:** adding SC1, and leaving out each scenario in turn.

**Interpretation.** The CIC-IDS2017 scenarios may share training data and pre-region rows (§5.5). The random-effects estimate is therefore a summary across *these streams*, not an estimate for a population of environments. Only SC5 bears on environmental generality.

**Claims of a consistent direction (H1, H2, H5, H2m)** require all four of:
1. the HKSJ 95% interval excludes 0;
2. the point estimate has the same sign in every pooled scenario, or in all but one when k ≥ 4;
3. no pooled scenario has a 95% interval entirely of the opposite sign;
4. for a claim beyond CIC-IDS2017, SC5 also has the same sign. Without SC5, the claim is limited to CIC-IDS2017 streams.

**Claims of equivalence (H3, H3m)** require all three of:
1. the HKSJ 90% interval lies within the margin;
2. every pooled scenario's 90% interval lies within twice the margin;
3. no pooled scenario is classified *superior* or *inferior* under §8.2.

**Otherwise** results are reported per scenario, as heterogeneous. Per-scenario results always come first.

### 8.5 Seed count: blinded sample-size re-estimation

No pilot data are used. The seed count is set by a blinded re-estimation, pre-registered here:
1. Run seeds n₀ = 40 of each scenario's block, all arms.
2. Automated evaluator code computes, per scenario, the *blinded* one-sample second moment of the H3 differences about zero: s²_b = Σd²/(n₀ − 1). This is the Kieser & Friede (2003) lumped variance. It is never smaller than the true variance, so using it is conservative.
   - The code outputs only n_final: no mean, no SD and no test result.
   - Nobody views the differences.
3. n_final is the smallest multiple of 10 that gives 0.80 TOST power at a true mean of 0, margin 0.03, α = 0.0125 (the strictest Holm level in Family A) and SD = s_b. It is bounded to [40, 120].
4. Seeds are run up to n_final in that scenario's block. If even 120 does not reach 0.80, H3 for that scenario is declared underpowered *before unblinding*, and its result is reported with that label.
5. The rule is not changed after step 2. The small amount of information carried by n_final is acknowledged.

The power of H1, H2, H5 and the Family-B hypotheses at n = 40 is unknown and stated as such. The re-estimation's type-I error and power are simulated on synthetic data before the design is frozen.

### 8.6 Missing and failed runs

- Every run is retained. A failed seed is never replaced or redrawn.
- A seed with any failed arm is excluded from every within-seed contrast, and the exclusion is reported.
- If more than 10% of a scenario's seeds fail, its confirmatory tests are void. It is then reported descriptively and excluded from the synthesis.

### 8.7 Outcome-to-claim map (pre-registered)

This map fixes, before any outcome exists, what the manuscript says for each pattern of results (Amendment 2, S7). It applies at the synthesis level when the §8.4 criteria are met, and per scenario otherwise. RQ1 and RQ2 lead in every pattern.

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

**Scope qualifiers:**
- If scenarios disagree, there is no general headline. Each scenario's pattern is reported, and the heterogeneity is the result.
- If SC5 is absent or disagrees, every headline carries "on CIC-IDS2017 streams".
- Every headline carries the scope of Amendment 2: delayed complete labels, non-adversarial drift, binary flow detection, and transparency as rule coverage.

## 9. Information timing and integrity (D5, D7)

**Information timing:**
- No detector, scheduler, updater, operator or threshold uses the boundary, future labels or future rows.
- Preprocessing, detector training, R0 and thresholds use training and development data only.
- Phase A is fixed before Phase B begins, and Phase B is read-only.

**Blinding:**
- No outcome is computed or viewed until the design is frozen and the analysis code is frozen.
- Experiment outcomes stay sealed until the verification step has passed. The single exception is the automated n_final computation (§8.5).

**Analysis code** is frozen before the experiments. It is first tested on synthetic streams, including a null construction in which every arm is a copy of one arm, and a planted-effect construction.

**Reporting.** Figures and reports are generated from the recorded evidence only. Null, inferior and heterogeneous results are reported with equal prominence.

## 10. Stages

The project runs in stages, one after another. [`status.md`](status.md) shows which steps are done.

| Stage | Content | Complete when |
|---|---|---|
| 2. Design | This protocol completed (§14); scenario specifications SC1–SC5; independent review; freeze | The protocol and scenario specifications are complete, independently reviewed, and frozen with a recorded hash |
| 3. Implementation | The harness: Phase A and B, group flags, the common evidence rule, M-per, M-lag and M-lf, P2, B2, analysis code, blinded re-estimation | The synthetic tests pass. They show Phase-A/B isolation, that all-off equals F and all-on equals M-drift, the coalition identities, that publishing any unmapped effect fails, the null and planted-effect analysis tests, and the simulated operating characteristics of the re-estimation |
| 4. Compute planning | Compute budget from synthetic timing only | A recorded plan. If it is infeasible, reduce in this order: (1) the λ levels re-scored; (2) factor-module seeds, never below 10; (3) n_max, never below 40. No D2 factor may be dropped |
| 5. Experiments | Seeds 1–40 for every scenario and arm; blinded re-estimation; remaining seeds; everything recorded | All runs recorded, failures included |
| 6. Verification | Integrity, isolation and completeness checked before any outcome is read | A verification record |
| 7. Analysis and write-up | Exactly as §8 | The manuscript |

## 11. Scenarios (D3)

| ID | Mechanism label (Amendment 2) | Role |
|---|---|---|
| SC1 | Sudden covariate shift of the benign source | Hypothesis-generating: reported in full, pooled only in sensitivity analyses |
| SC2 | Class-conditional shift of one attack family (candidate: DoS GoldenEye) | Confirmatory |
| SC3 | Gradual covariate shift of the benign source; post region from the start of the ramp | Confirmatory |
| SC4 | Introduction of an unseen attack family (candidate: Bot) | Confirmatory |
| SC5 | Natural drift, in an independent dataset with natural temporal order | Confirmatory; the only environmental replication |

- **SC1–SC4 are pseudo-chronological CIC-IDS2017 streams.** Each needs its own scenario specification (§14).
- **Corrected CIC-IDS2017 variants** may be added only as labelled sensitivity analyses.

**SC5 selection:**
1. **Criteria first.** Selection criteria are written and frozen before any candidate is chosen (§14).
2. **Candidates.** At least three are assessed from source facts: CSE-CIC-IDS2018, UNSW-NB15, and a NetFlow dataset from a production network. Published label-error audits are part of the assessment.
3. **No outcomes in selection.** No detector is trained and no arm is scored.
4. **Rule.** The eligible candidate with the strongest independent-environment provenance is chosen. On a tie, the one with the least distortive feature mapping wins. Rejections are kept with their reasons.
5. **Scenario specification.** It covers the natural time-order split, latency in SC5's own time units, SC5's own M-per schedule, and either comparable pre and post regions or a declaration that SC5 is analysed separately.
6. **If no candidate is eligible,** dropping SC5 changes D3 and needs the owner's decision. The environmental claim then narrows.

## 12. Claim boundaries

- Every claim rule of the research gap (§2) applies, and so does the scope of Amendment 2.
- **Within CIC-IDS2017:** SC1–SC4 results describe fixed pseudo-chronological CIC-IDS2017 streams. They are not natural production drift.
- **Generality:** no claim holds across environments without SC5.
- **Architecture:** no claim of architecture invariance holds beyond B1 and B2.
- **Analyst usefulness:** nothing is claimed.
- **RQ3:** an *equivalent* or *schedule-favouring* result is presented as the rule-layer counterpart of the model-retraining literature. An M-drift advantage is described as an advantage of maintenance timed with detector updates by the supervised signal (§4).

## 13. Decisions already taken

These were decided on 18 December 2026 and remain in force (see the decision log):
- **Four operator groups:** adopted (Amendment 1, D-1).
- **RQ1 as a difference-in-differences:** adopted (D-2).
- **Single-group RQ2 primary:** rejected; Shapley values stay primary, with the conjunctive claim rule (D-3).
- **Two endpoint families,** MCC and MCSC, with Holm within each and the familywise error across both (at most 0.10) stated with every result.
- **B2 is the FT-Transformer,** with the residual-MLP fallback.
- **An evidence-horizon factor** with windows of 5,000, 10,000 and 15,000 rows.
- **No within-seed bootstrap inference,** and no operational or deployment claim.

## 14. Still to be specified

These must be completed before the design review. Items 1–8 were previously taken from documents of the archived earlier work and must now be written here.

**Mechanism details:**
1. The **lifecycle operator** in full: rule states, transition conditions, conflict resolution and abstention, merge and refinement rules, and the reactivation match rule.
2. **R0 extraction:** how rules are read off the surrogate tree, and the SHAP sample sizes and feature selection.
3. **B1 training:** optimizer, learning rate, batch size, epochs, early stopping, and the threshold tie-break.
4. **Neural adaptation:** replay buffer, anchor set, optimizer, update budget, and what exactly a neural update trains.
5. **M-per clock placement:** the exact positions of the four equally spaced clocks.
6. **Scenario specifications for SC1–SC4:** confirmation of the attack families named in §11, source files, row selection, construction of the shift, boundary position, partitions (training, development, stream), and prevalence handling.
7. **SC5 selection criteria and selection,** then its scenario specification. An earlier assessment, which selected UGR'16, is on the `archive` branch (`docs/records/v2/`) and may be used as input, but it must be redone against the new criteria.
8. **Preprocessing:** the exact steps and the feature set per scenario.

**Justifications to supply, because earlier pilot numbers are no longer used:**

9. The one-sided H1 test (otherwise make it two-sided).
10. The 0.03 MCC and 0.05 MCSC equivalence margins.
11. The starting seed count n₀ = 40.

**For the independent reviewer:**

12. The four-group mapping in §3, including the atomic treatment of replacements and the assignment of existing-rule re-evaluation to G_add.
13. The blinded re-estimation rule, its bounds of 40 and 120, and what n_final reveals.
14. The common evidence rule (§5.4).
15. Whether D4's "seeds chosen by power" covers the 10-seed factor modules. This draft reads it as applying to the confirmatory families only.
16. Whether to keep Amendment 1. Changing it needs a recorded amendment.

**Found while writing the thesis (22 December 2026):**

17. The outcome-to-claim map does not name the case where H1 is positive but M-drift − F is not above 0. The map must cover it before the design is frozen.
18. **Different thresholds for N and the hybrid arms.** The threshold is selected separately for each λ (§5.1), so N and a hybrid can decide differently on rows that no rule covers. H1 and H5 then contain a threshold effect as well as a rule effect. Decide how to remove or report it. Contrasts between rule-layer arms at the same λ are not affected.
19. **Wilson bounds in the gate (§5.4, step 6): one-sided or two-sided?** §7 says one-sided for the staleness measures; §5.4 does not say. With a two-sided 95% interval, no rule covering 25 to 34 rows can reach 0.90, even with a perfect record. Also state what the bootstrap resamples: if it resamples validation rows, a rule needs about 32 covered rows to keep 25 of them in 90% of resamples.
20. **No recurring drift in SC1–SC4.** Reactivation (G_re) may have little opportunity to act. Add a recurring segment, or state the limit in advance.
21. **Length of the post region.** At a latency of 5,000 rows, rules generated and validated only on post-boundary evidence can be published about 30,000 rows after the boundary at the earliest. Withdrawing an existing rule on such evidence takes about 15,000 to 20,000. The scenario specifications must allow for this.
22. **RQ5 moderator expectation.** With a common threshold, a rule can only improve a decision where it disagrees with the detector and is right. That part is true by definition. State which part of the expectation is empirical.
23. **RQ2 wording in the map (§8.7).** The three-part rule shows that withdrawal has the largest share, not "most of the recovery". Either add a requirement that its Shapley value exceeds half of M-drift − F, or change the wording. Require a shown recovery. Name the outcome for H2 rejected with Δ₂ < 0; §8.1 and §8.7 do not.
24. **When validity is evaluated (§7).** Labels "matured by the end of window w + 1" leave no row of window w at the 10,000-row latency level, so every rule would be NA. Tie the evaluation time to the latency. The research gap (§4) says "matured by window w"; the difference needs a recorded amendment.
25. **Criteria in the map (§8.7).** State how "M-drift − F > 0" is judged (for example, a 95% interval above 0). Use the Holm-adjusted H5 result, not the raw interval. Word "equivalent" as no benefit as large as the margin, since a difference smaller than the margin can still exclude 0.
26. **Symbolic score.** Specify how the confidences of several covering rules are aggregated. Decide whether a refreshed confidence may push a rule's score across the threshold; if so, a rule and a detector that agree can produce the opposite decision.
27. **Undefined scores.** State how MCC and MCSC are computed in a window with only one true class or one predicted class.
28. **Blinded variance (§8.5, step 2).** s²_b is never smaller than the *sample* variance of the differences. It can be smaller than the true variance, so "conservative" is too strong. Check also whether the quantity may be named after Kieser & Friede (2003), since it is applied here to paired differences.
29. **Equivalence intervals (§8.2, §8.4).** A 90% interval matches a TOST at α = 0.05. H3 and H3m are tested at Holm-adjusted levels. Make the intervals match the tests.
30. **Withdrawal-dominance rule (§8.1).** The clause "its 95% interval is not entirely below 0" is always true when the point estimate is positive. Drop it or strengthen it.
31. **Superseded transactions.** §2 says "before validation finished"; §5.4 says before the 10,000 validation rows have been predicted. Choose one.

## 15. Revision record

- **v0.1–v0.6 (18–19 December 2026).** Drafted by Claude. Revised after two adversarial review passes by separate Claude review agents (21 and 11 findings), and after Amendments 1 and 2. These were not independent human reviews.
- **v0.7 (19 December 2026).** All dependencies on the archived earlier work removed: cited rules are either stated here or listed in §14, and pilot numbers are removed. The release and reproduction gates are replaced by the stage plan in §10. No design choice changed.
- **v0.7, additions of 22 December 2026.** Items 17–31 added to §14, found while writing the thesis. No design choice changed.
