# Study protocol

**Version:** draft v0.8, 22 December 2026. **Status:** DRAFT. It is complete except for SC5, and it is neither independently reviewed nor frozen. §14 records how each open item was settled and what remains.
**Governed by:** [`research-gap.md`](research-gap.md). "D1–D7" and "Amendment 1" to "Amendment 3" refer to it.

**What this document is.** The concrete study design required by the research gap. It must be complete, independently reviewed and frozen before any experiment runs.

**What changed in v0.8.** The 31 items left open in v0.7 are settled, prepared for the reviewer, or (for SC5) reduced to a selection against fixed criteria. Five more were found on the way (items 32–36). No outcome, detector or rule was computed; the only data used were row counts and feature distributions of the raw CIC-IDS2017 files. §15 lists the changes.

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

Every maintained arm uses one common evidence rule (§5.4), so arms differ only in *when* the operator runs and *which* transitions it may publish. Arms are compared within seed. There are five scenarios: four constructed CIC-IDS2017 streams and one independent dataset. Seeds are disjoint per scenario, and their number is fixed by a pre-registered blinded re-estimation (§8.5).

## 2. Terms

- **Neural trajectory (Phase A).** For one scenario and seed: everything the detector does over the stream. That is its predictions, its supervised error monitor, label maturation, replay selection and neural updates. It is computed once, without any rule layer, and then fixed. Every rule-layer arm reads it, and no arm can change it.
- **Rule-layer arm (Phase B).** A rule-layer policy applied read-only to a fixed trajectory.
- **Hybrid score.** On rows covered by a resolved active rule ("rows decided with rule authority"), the score is λ·neural + (1 − λ)·symbolic, with the symbolic score of §5.6. Elsewhere it is the neural probability.
- **Boundary.** The evaluator-only index where the scenario's controlled change begins. It is never an input to any detector, scheduler, updater or operator.
- **Pre and post region.** The rows before the boundary, and the rows at or after it. For a gradual shift, the post region starts at the start of the ramp.
- **Opportunity.** One invocation of the rule-maintenance operator. Each arm has a cap of 4 per stream.
- **Transaction.** An opened opportunity whose candidate generation and validation run under §5.4. It ends in one of three ways:
  - *completed:* validation finished and transitions were published;
  - *superseded:* a new neural checkpoint took effect before all validation rows had been predicted, and nothing was published;
  - *censored:* the stream ended first.

## 3. Operator groups (complete mapping)

**What the flags control.** This protocol defines four groups and maps every transition and side effect of the lifecycle operator to exactly one of them. Candidate generation and validation **run in every maintained arm**, whatever the flags. The flags control only which transitions may be *published*, so evidence is identical across knockouts.

| Group | Transitions and side effects published only when the group is on |
|---|---|
| **G_add: integration and re-evaluation** | `new_addition`; `refined` with its paired `refined_predecessor` (one atomic replacement); `merge_consolidation` with the `merged` inputs (atomic); cross-class replacement in which the candidate dominates and the incumbent is demoted (atomic); the `unresolved_cross_class_conflict` record, whose overlap rows abstain (§5.6); every outcome of re-evaluating existing rules against each other: same-class consolidation, cross-class demotion or a conflict relation |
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
| **M-per** | R0, all groups | Four clocks, T/6 rows apart in a stream of T rows. The first is drawn per seed, uniformly from T/6 to T/3 (in SC1–SC4: 20,000 rows apart, the first between rows 20,000 and 39,999) | Primary schedule comparator, budget-matched to M-drift: the same cap of 4 opportunities and the same evidence rule (§5.4) |
| **M-lag** | R0, all groups | Each *opened* M-drift opportunity's clock plus 10,000 rows, so M-lag opens exactly as many opportunities as M-drift | Secondary: separates timing by the drift signal from immediacy after a neural update |
| **M-lf** | R0, all groups | Events of the label-free input-shift monitor (§5.3), which does not trigger neural updates | Secondary trigger-signal contrast (D2) |
| **K-{S}** | R0, groups S on | as M-drift | The 14 non-empty proper subsets S of {G_add, G_wd, G_re, G_cr}; RQ2 |

- **What M-drift − M-per measures.** Maintenance timed by the shared supervised drift signal against maintenance on a fixed schedule, under one evidence rule.
- **Why the schedule's phase is random.** Fixed clocks could happen to fall just after the boundary, which would flatter the schedule, or just before it, which would harm it. With a random phase, the distance from the boundary to the next clock is spread evenly over a full interval, and Δ₃ averages over it. The price is more seed-to-seed variation in Δ₃.
- **M-drift is synchronised with neural updates.** The M-drift signal is the one that triggers neural updates. An M-drift advantage is therefore reported as an advantage of *maintenance timed with detector updates by the supervised signal*, not of drift detection as such.
- **M-lag and M-lf are descriptive only.** No causal attribution rests on them.
- **The budget is matched by cap and evidence rule.** Realised counts are reported, not forced equal: opened, completed, superseded and censored transactions per arm. A sensitivity analysis restricted to seeds in which M-drift and M-per completed the same number of transactions is reported descriptively.

## 5. Shared design

### 5.1 Detector, preprocessing and rule layer

**Features.** The CIC-IDS2017 files hold 78 feature columns. Ten are removed, leaving **68**:
- `Destination Port`. It identifies a service, and SC1 and SC3 are built by withholding one;
- the second copy of `Fwd Header Length`;
- the eight columns that are constant in all eight files: `Bwd PSH Flags`, `Bwd URG Flags` and the six `Avg … Bulk` columns.

**Preprocessing.** Each feature x becomes sign(x)·ln(1 + |x|), is standardised with the mean and standard deviation of the scenario's **training** partition, and is clipped to [−10, 10]. A feature that is constant in training becomes 0. The value −1 in the `Init_Win` columns means "not present" and is kept. Rules are reported in original units, because the transform is monotone.

**Detector B1** is an MLP with two hidden layers of 128 and 64 units, ReLU and dropout 0.10. Training, per seed:
- binary cross-entropy without class weights; AdamW, learning rate 0.001, weight decay 0.0001, batch size 512;
- at most 50 epochs; stop after 5 epochs without a lower development loss; keep the checkpoint with the lowest.

**One threshold τ for every arm.** τ maximises the development MCC of the *neural-only* detector over the grid 0.01, 0.02, …, 0.99. Ties go to the value nearest 0.5, then to the lower one. A row is called an attack if its score is at least τ. N and every hybrid use this τ at every λ. They therefore decide identically on every row that no rule covers, and H1 and H5 contain no threshold effect. A sensitivity analysis re-selects the threshold for each λ on development data.

**Rule layer R0 (provenance P1)** is distilled per seed:
1. *Feature selection.* Mean absolute SHAP value (GradientExplainer) of the detector's logit, over 1,000 training rows against 100 background training rows. Both samples are drawn at random with half their rows from each detector decision, as far as available. The 12 highest-ranked features are kept.
2. *Surrogate.* A decision tree (Gini, depth at most 4, at least 50 rows per leaf) is fitted on those 12 features to the detector's **decisions** on the training partition.
3. *Rules.* Each leaf is one rule: the conditions from root to leaf, with repeated bounds on one feature reduced to the tightest, and the leaf's majority decision as its class.
4. *Acceptance.* Rules must pass the gate of §5.4 on the development partition. If none passes, R0 is empty, the seed is kept, and this is reported.

**Fusion.** λ = 0.5 for the primary analysis. The symbolic score is defined in §5.6.

### 5.2 Neural adaptation (Phase A, shared)

- **Test-then-update,** with a label latency L of 5,000 rows.
- **Drift monitor:** ADWIN (δ = 0.002, checked every 32 rows) on the hard error of the neural-only decision, as its label arrives. Only a detected *rise* in error counts. The monitor is reset at each update, and then reads only rows predicted by the current checkpoint.
- **Cooldown.** No update may follow another within max(L, 1,000) rows, since the new checkpoint has no labelled predictions before then. There is no other cap on updates; their number is reported.
- **An update** continues training all layers of the current checkpoint for 500 steps: AdamW with a fresh state, learning rate 0.0003, weight decay 0.0001, dropout on. Each batch of 256 holds 128 rows from the most recent 10,000 matured rows (**replay**) and 128 from a fixed random sample of 10,000 training rows (**anchor set**), drawn with replacement. With fewer than 2,000 matured rows there is no update. τ and the preprocessing do not change.
- **Timing.** The new checkpoint takes effect for the next prediction. Training time is measured but does not delay the stream.
- **Sampling seeds** are derived from the study seed, as SHA-256 of `"v2:<scenario>:<seed>:<stream>"` truncated to 64 bits. Seed-to-seed variation therefore includes replay sampling.

These settings are conventional values. They were not tuned and will not be tuned on any scenario. Synthetic tests only show that the mechanism works.

A difference in the neural trajectory between any two arms is a critical defect.

### 5.3 Label-free input-shift monitor (M-lf only)

- **Statistic.** For each arriving row, the squared Mahalanobis distance of its preprocessed features. The mean and a Ledoit–Wolf shrinkage covariance are fitted on the **training** partition.
- **Transform.** The distance is mapped through its empirical CDF on the **development** partition, which was held out from that fit. The result lies in [0, 1], and is approximately uniform when there is no shift.
- **Detector.** ADWIN (δ = 0.002, checked every 32 rows) on the transformed value. ADWIN resets after each detection.
- **Inputs.** Only arrived inputs, no labels. It is identical across arms and never triggers neural updates.
- **Disarm rule (every triggered arm, M-drift included).** A detection while a transaction is pending, or before the generation window of §5.4 has matured, is logged and does not consume a slot. No triggered arm loses budget to its own pending work or to a detection it could not act on.
- **Expected firing.** Benign-source shifts and attack bursts. Both are part of what it measures.

### 5.4 Common evidence rule (every maintained arm)

Every maintained arm uses one evidence rule, whatever opens its opportunities. At an opportunity clock t:
1. **Ordering.**
   - Prediction t is committed.
   - Labels due at t are released.
   - All shared detector and neural actions caused by clock t complete.
   - The opportunity is opened **last**.
2. **Snapshot.** The checkpoint captured is the one **effective for prediction t + 1**. This includes a neural update caused by the same clock-t event, so an M-drift opportunity works on the newly adapted detector.
3. **Generation evidence.** The most recent 10,000 rows whose labels have matured by t. No opportunity opens before that many exist (§5.3); the fixed clocks of M-per all fall later.
4. **Validation evidence.** The next 10,000 rows predicted by the snapshot checkpoint, with labels used as they mature. Fidelity uses the decisions actually deployed and **stored** for those rows, never re-scored decisions.
5. **Supersession.** If a different neural checkpoint takes effect before those 10,000 rows have been predicted, the transaction is superseded: nothing is published, and the slot is spent. A checkpoint change after the last validation row has been predicted, while its labels mature, does not supersede. It is logged, because the published rules were then checked against the previous checkpoint.
6. **Gate.** A rule passes if, on the validation evidence:
   - it covers at least 25 rows;
   - the one-sided Wilson 95% lower bound of its precision is at least its **class bar**: 0.80 for an attack rule, and 1 − 0.2π for a benign rule, where π is the attack share of the training partition (**0.98** at π = 0.10);
   - the one-sided Wilson 95% lower bound of its fidelity is at least 0.90;
   - it has at most 4 conditions.

   *Why the bars differ.* At 10% attacks, a benign rule that covers every row is already 90% precise. A bar of 0.80 would accept it, and would never call a benign rule stale. The benign bar allows a rule at most one fifth of the attack share found in traffic as a whole.

   *What the bounds imply.* With a perfect record, an attack rule needs 25 rows and a benign rule 133. The separate point estimates, the support criterion and the bootstrap criterion of v0.7 are dropped: the first two never bind, and the third tested the same uncertainty twice.
7. **Incumbents** (subject to §3 under knockouts):
   - a first failed completed validation demotes the rule, which removes it from fusion;
   - a second consecutive failure retires it;
   - re-validation can reactivate it (§5.6).

Because every maintained arm uses the same construction, the arm contrasts are not confounded by evidence rules. Supersession risk is part of timing, and is reported as such.

### 5.5 Seeds and units

- **Disjoint seed blocks per scenario:** SC1 1000–1119, SC2 2000–2119, SC3 3000–3119, SC4 4000–4119, SC5 5000–5119. Each block is used in ascending order. The first n₀ = 40 are always run, and §8.5 fixes how many more.
- **What a seed controls:** detector initialisation, dropout, minibatch order, surrogate fitting, attribution sampling, replay and anchor sampling, and the phase of the M-per clocks. The data stream is fixed per scenario.
- **Scope of inference.** Inference is **conditional on each fixed stream**. Seed-level intervals describe algorithmic variability on that stream. They are not a sampling distribution over environments.
- **Shared structure.** SC1–SC4 share no row, and each takes its benign traffic from a different capture day (§11). They still share one network, one capture week, one flow extractor and two attack families, so they are not independent environments. This limits the synthesis (§8.4).

### 5.6 Lifecycle operator

**States.** A rule is *active* (it takes part in fusion), *demoted* (out of fusion after one failure) or *retired* (out after two consecutive failures). Demoted and retired rules keep their identity and are still evaluated at every completed validation.

**Candidates.** At an opportunity, steps 1–3 of §5.1 are repeated with the captured checkpoint on the generation evidence. A leaf becomes a candidate if it covers at least 25 generation rows, with point precision at or above its class bar and point fidelity of at least 0.90.

**Comparing rules.** The overlap J of two rules is the Jaccard index of the validation rows they cover. Two rules of one class are the **same rule** if J ≥ 0.95, and **related** if 0.50 ≤ J < 0.95.

**Processing order at a completed validation.** Every rule and candidate is first put through the gate. An incumbent's failure is `quality_failed` if the Wilson upper bound of precision is below its class bar, or that of fidelity is below 0.90; otherwise it is `evidence_insufficient`. Then:
1. **Candidates** that passed, in descending order of the lower bound of precision, then coverage, then rule text:
   - *same rule as an active rule:* discarded, and the incumbent is kept;
   - *same rule as a demoted or retired rule:* treated as that rule's reactivation (step 4), never as an addition;
   - *related to an active rule:* replaces it (`refined`) if the incumbent failed or the candidate's lower bound of precision is higher; otherwise discarded. With several related incumbents, the one with the largest J is compared;
   - *opposite class, J ≥ 0.50 with an active rule that failed:* added, and that rule demoted, as one step;
   - *otherwise:* added (`new_addition`).
2. **Existing pairs.** If at least 95% of the rows of one active rule are covered by another of the same class, and both passed, the smaller is merged into the larger. In an active pair of opposite classes with J ≥ 0.50 where one passed and one failed, the failed rule is demoted.
3. **Withdrawal.** Every remaining active rule that failed is demoted. A demoted rule that fails again is retired.
4. **Reactivation.** A demoted or retired rule that passed becomes active and its failure streak is cleared, unless the same rule is already active.
5. **Confidence refresh** of every retained active rule.

Each step publishes only if its group is on (§3). Steps 1 and 2 belong to G_add, 3 to G_wd, 4 to G_re and 5 to G_cr.

**Conflict.** If active rules of both classes cover a row, the rule layer abstains and the detector decides. A pair of opposite-class active rules that share validation rows is recorded as `unresolved_cross_class_conflict`.

**Confidence.** A rule's confidence c is its one-sided Wilson 95% lower bound of precision at its last publication or refresh: on development rows for R0, on validation rows afterwards. If several active rules of one class cover a row, the highest c is used.

**Symbolic score.** Let u = (c − 0.5) / 0.5, limited to [0, 1]. The symbolic score is τ + (1 − τ)·u for an attack rule and τ − τ·u for a benign rule. It always lies on the rule's own side of τ, so:
- when the rule and the detector agree, the fused decision is theirs, whatever c is;
- a confidence refresh can change a decision only where rule and detector disagree.

## 6. Factor modules (D2)

**Design.** Each factor is varied one at a time from the primary configuration; interactions are not estimated. Each factor runs on all five scenarios, on the first 10 seeds of each block.

**Analysis.** Estimation only: effect sizes with 95% intervals, and no confirmatory tests. The 10 seeds are not chosen by power, and this is stated.

| Factor | Levels (primary first) | What changes | Arms |
|---|---|---|---|
| Trigger signal | supervised error; label-free input shift; schedule | Phase B only | M-drift, M-lf, M-per (core arms, so all seeds) |
| Rule provenance | P1 distilled; **P2 label-induced** | Phase B only | F′, M-drift′ and M-per′ (P2); M-drift° and M-per° (P1 with both fidelity criteria removed from the gate). The provenance contrast is P2 against P1°, so origin is not confounded with the gate |
| Authority weight | λ = 0.5; 0.7; 0.9 | Re-scoring only, with the same τ (§5.1) | F, M-drift, M-per (all seeds) |
| Validation gate | on; accept-all | Phase B only | M-drift^acc, M-per^acc |
| Label latency | 5,000; 0; 10,000 rows | A new Phase A per level | N, F, M-drift, M-per |
| Evidence horizon | generation and validation windows of 10,000; 5,000; 15,000 rows | Phase B only | M-drift, M-per |
| Detector capacity | B1 MLP; **B2 FT-Transformer** | A new Phase A; R0 re-distilled from B2 | N, F, M-drift, M-per |

**P2 is independent of the detector:**
- The initial rules come from a depth-4 tree fitted to training labels on the 12 features with the highest mutual information with the training label.
- The P2 gate drops both fidelity criteria and keeps every other criterion.
- Maintained P2 arms generate candidates by fitting the same tree to matured labels on the same 12 features.
- No SHAP value, detector output or fidelity criterion enters P2 generation or acceptance. Fidelity is still *measured* as an outcome.

**Accept-all.** Every candidate is published without passing the gate. Withdrawal of incumbents still applies.

**B2** is an FT-Transformer (Gorishniy et al., NeurIPS 2021). Each feature is embedded as a token and processed with self-attention, a materially different inductive bias from the MLP. Its configuration is the published default:
- 3 blocks, token dimension 192, 8 attention heads;
- feed-forward factor 4/3; attention dropout 0.2, feed-forward dropout 0.1, residual dropout 0;
- the same training budget and early-stopping rule as B1;
- B1's adaptation settings.

**Explainer.** P1 extraction and maintenance use GradientExplainer for both B1 and B2, with the same sample sizes, so the capacity contrast contains no change of explainer.

**Compute fallback.** If timing on synthetic data shows that B2 is infeasible, B2 becomes a tabular residual MLP: 3 blocks, width 256, batch normalisation, dropout 0.10. This is decided before the experiments and recorded. No architecture claim beyond the MLP family is then made.

**Independent dataset.** Its latency levels are expressed in its own time units, in its scenario specification (§11.3).

## 7. Outcomes (D6)

Every outcome is computed per scenario, seed and arm.
- **Windows.** Non-overlapping windows of 5,000 rows that never cross the boundary. A shorter final window of a region is kept and flagged. Window means are row-weighted.
- **Undefined scores.** If a window or region holds only one true class, its MCC and MCSC are NA; it is left out of window means and counted. If both classes occur but only one is predicted, MCC is 0. In SC1–SC4 every window holds both classes.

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
- **Validity `V_r(w)`:** the one-sided Wilson95 lower bound of class precision on those rows. It uses the labels of *all* those rows, and is dated to the row at which the last of them has matured: L rows after the end of w (Amendment 3). It is an evaluator measure; no arm reads it.
- **Fidelity `F_r(w)`:** the one-sided Wilson95 lower bound of agreement with the neural decision deployed at each row.
- **States:**
  - *valid* if V is at least the rule's class bar (§5.4: 0.80 attack, 0.98 benign in SC1–SC4); *invalid* if the one-sided Wilson95 upper bound is below it; otherwise *indeterminate*;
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
| **H1** | RQ1 | **Cost of staleness:** Δ₁ = [MCC(N) − MCC(F)]_post − [MCC(N) − MCC(F)]_pre | two-sided | positive |
| **HR** | RQ2 | **Recovery:** Δ_R = MCC(M-drift) − MCC(F), post region | two-sided | positive |
| **H2** | RQ2 | **Shapley attribution:** Δ₂ = φ(G_wd) − φ(G_add), the exact four-player Shapley values of post-region MCC | two-sided | none registered |
| **H3** | RQ3 | **Timing:** Δ₃ = MCC(M-drift) − MCC(M-per), post region | equivalence within ±0.03 (TOST) | equivalence |
| **H5** | RQ5 | **Sign of maintained rule authority:** Δ₅ = MCC(M-drift) − MCC(N), post region | two-sided | uncertain |

**Family B: explanation (MCSC)**

| H | RQ | Estimand | Test |
|---|---|---|---|
| **H2m** | RQ2 | φ_MCSC(G_wd) − φ_MCSC(G_add), post region | two-sided; expected negative, partly by construction (below) |
| **H3m** | RQ3 | MCSC(M-drift) − MCSC(M-per), post region | equivalence within ±0.05 (TOST) |

**Why H1 is a difference-in-differences.** Fusing rules can cost detection before any shift. Post-region N − F therefore mixes the cost of fusing *fresh* rules with the cost of *stale* rules. The total post-region N − F is reported beside H1 as the "cost of rule authority", and only the difference-in-differences may be called the cost of staleness.

**Why H1 is two-sided.** A negative Δ₁ would mean that rule authority became *less* costly after the shift. That is possible and would be reported, so it is not ruled out in advance.

**Why HR is a hypothesis.** The claim map speaks of maintenance *recovering* the cost, and RQ2 divides up exactly this quantity: the four Shapley values add up to Δ_R. Whether there is anything to divide needs a test of its own.

**H2 uses Shapley values, with a conjunctive claim rule** (Amendment 1). Shapley values use all 16 coalitions, so the primary estimand uses the whole knockout design. Because G_re acts only after G_wd or G_add (§3), Shapley credit can tilt toward withdrawal. So **withdrawal dominance** in MCC is claimed only if all four of these hold:
1. HR rejects with Δ_R > 0;
2. H2 rejects with Δ₂ > 0;
3. the single-group contrast MCC(K-{G_wd}) − MCC(K-{G_add}) is positive (its 95% interval is reported beside it);
4. φ(G_wd) has the largest point estimate of the four groups.

**Addition dominance** is claimed by the same rule with G_add and G_wd exchanged and Δ₂ < 0. The words "**most of the recovery**" need one thing more: the 95% interval of φ(G) − ½Δ_R lies above 0 for the leading group. If H2 rejects but condition 1, 3 or 4 fails, the result is reported as "[group] receives more Shapley credit than [the other], but not robustly".

**H2m carries no dominance claim.** Withdrawing a rule cannot raise MCSC, except by ending a conflict, because the rows it gives back carry no symbolic decision. A negative H2m is therefore partly true by construction. It is reported as the explanation cost of withdrawal set against the gain from addition.

**Margins.** Both are judgements about the smallest difference worth acting on, made before any outcome.
- *±0.03 MCC.* At 10% attacks, for detectors with recall 0.80–0.95 and a false-positive rate of 0.5–2%, a loss of 0.03 MCC equals about 5 points of recall, or a rise of about 0.7 points in the false-positive rate. Missing a quarter of all attacks, the size of the constructed change in SC2 and SC4, costs about 0.14.
- *±0.05 MCSC* is five percentage points of class-balanced correct rule coverage, or ten points in one class alone.

A secondary ratio is reported: Δ₃ divided by the same scenario's Δ_R. It shows whether equivalence is trivial in scenarios where maintenance itself is worth little.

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

*What is true by definition.* With a common τ and the score of §5.6, a rule changes a decision only where it disagrees with the detector. A rule can therefore improve a decision only on a row where it is unfaithful and right. *What is empirical* is whether rules that were valid but unfaithful in one window still do more good than harm in the next, how large the net effect is, and how often this state occurs.

### 8.2 Tests and multiplicity

- **Primary test.** A paired t-test on seed-level differences, with 95% t-intervals. Equivalence uses two one-sided tests (TOST); its p-value is the larger of the two. Beside the 95% interval, the interval that matches the test is reported: 1 − 2α′, where α′ is the Holm level at which that hypothesis was tested (98% at α′ = 0.01).
- **Robustness.** A sign-flip randomisation test (100,000 flips, fixed RNG seed) and a 20%-trimmed mean, reported alongside.
- **Multiplicity:**
  - Holm at familywise α = 0.05, separately within Family A (five hypotheses, strictest level 0.01) and within Family B (two, strictest level 0.025), per scenario.
  - The two families are separate claims about different endpoints. The familywise error rate across both is at most 0.10, and this is stated wherever results are reported.
  - No gatekeeping: every hypothesis is tested whatever the others show.
- **H3 and H3m each have four outcomes**, assigned in this order of precedence:
  1. *equivalent:* TOST rejects at its Holm level. This means that no difference as large as the margin exists. If the 95% interval also excludes 0, the result reads "equivalent within the margin, with a small difference";
  2. *superior:* TOST does not reject, and the 99% interval (H3) or 97.5% interval (H3m) lies above 0;
  3. *inferior:* the same, below 0;
  4. *inconclusive:* none of these.

  These intervals use the strictest level of the family, so the difference side adds no unadjusted test. A superior or inferior result is a finding, not a failure of the test.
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
- the Δ₃ ratio (§8.1);
- F, M-drift and M-per with the threshold re-selected for each λ (§5.1).

### 8.4 Programme-level synthesis (D4)

**Model.** For each confirmatory estimand, a random-effects meta-analysis across the confirmatory scenarios. Each scenario contributes its seed-mean difference and standard error.
- REML for τ².
- The Hartung–Knapp–Sidik–Jonkman interval, with the scale factor q replaced by max(1, q), on t with k − 1 degrees of freedom.
- τ² and I² are always reported. A 95% prediction interval is reported only when k ≥ 4; it then uses t on k − 2 df, which is wide, and this is stated.

**Pooled scenarios:**
- **Primary synthesis:** SC2–SC4, plus SC5 if its scenario specification defines pre and post regions comparable to theirs. Otherwise SC5 is reported separately and not pooled.
- **Sensitivity syntheses:** adding SC1, and leaving out each scenario in turn.

**Interpretation.** The CIC-IDS2017 scenarios share a network, a capture week and two attack families (§5.5). The random-effects estimate is therefore a summary across *these streams*, not an estimate for a population of environments. Only SC5 bears on environmental generality.

**Multiplicity.** Synthesis intervals are not adjusted across estimands. With three or four scenarios, adjusted intervals would be too wide to be of use. The consistency conditions below are the safeguard, and "not adjusted" is stated with every synthesis result.

**Claims of a consistent direction (H1, HR, H2, H5, H2m)** require all four of:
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
2. Automated evaluator code computes, per scenario, the second moment of the H3 differences about zero: s²_b = Σd²/(n₀ − 1).
   - It is never smaller than the *sample* variance of the same differences. It can still fall below the true variance by chance, so it is cautious but not guaranteed to be conservative.
   - The idea follows blinded re-estimation with a one-sample variance (Kieser & Friede 2003). It is not their estimator, since it is applied to paired differences and the code must know which arm is which. What is blinded is every person and every other program.
   - The code outputs only n_final: no mean, no SD and no test result.
   - Nobody views the differences.
3. n_final is the smallest multiple of 10 that gives 0.80 TOST power at a true mean of 0, margin 0.03, α = 0.01 (the strictest Holm level in Family A) and SD = s_b. It is bounded to [40, 120].
4. Seeds are run up to n_final in that scenario's block. If even 120 does not reach 0.80, H3 for that scenario is declared underpowered *before unblinding*, and its result is reported with that label.
5. The rule is not changed after step 2. The small amount of information carried by n_final is acknowledged.

**Why 40, and why 120.** With 40 seeds, equivalence can be shown with power 0.80 if the seed-to-seed SD of the difference is at most 0.051; with 120 seeds, 0.090. A two-sided test at the strictest level of 0.01 detects a standardised effect of 0.56 at 40 seeds and 0.32 at 120. These are calculations, not findings; the actual SDs are unknown.

**Preliminary simulation of the rule** (22 December 2026; normally distributed differences; 12,000 repetitions per cell; simulation error about 0.001 at 0.01). It is repeated with the frozen analysis code in Stage 3.

| True SD | False equivalence at a true difference of 0.03 (nominal 0.010) | Power at a true difference of 0 | Mean seeds (difference 0) | Labelled underpowered (difference 0) |
|---|---|---|---|---|
| 0.04 | 0.011 | 0.98 | 40 | 0% |
| 0.05 | 0.010 | 0.91 | 46 | 0% |
| 0.06 | 0.013 | 0.88 | 61 | 0% |
| 0.08 | 0.010 | 0.84 | 100 | 15% |
| 0.10 | 0.010 | 0.64 | 118 | 83% |

The highest error rate, 0.013, is slightly above nominal, and this is stated with the results.

### 8.6 Missing and failed runs

- Every run is retained. A failed seed is never replaced or redrawn.
- A seed with any failed arm is excluded from every within-seed contrast, and the exclusion is reported.
- If more than 10% of a scenario's seeds fail, its confirmatory tests are void. It is then reported descriptively and excluded from the synthesis.

### 8.7 Outcome-to-claim map (pre-registered)

This map fixes, before any outcome exists, what the manuscript says for each pattern of results (Amendment 2, S7). It applies at the synthesis level when the §8.4 criteria are met, and per scenario otherwise. RQ1 and RQ2 lead in every pattern.

"Positive", "negative" and "not shown" refer to the Holm-adjusted test per scenario, or to the claim rule of §8.4 at the synthesis level. A raw interval never decides a pattern.

**Core pattern (RQ1, recovery and RQ5)**

| Pattern | Headline |
|---|---|
| **A.** H1 positive; HR positive; H5 not negative | "A rule layer sharing authority with an adaptive detector goes stale at a measurable cost. Maintenance recovers at least part of that cost, keeping a rule-based account for a stated share of decisions at no detectable detection loss against the detector alone." If H5 is not shown, its interval is given in the same sentence, because "no detectable loss" is not proof of no loss. |
| **B.** H1 positive; HR positive; H5 negative | "Stale rule authority costs detection. Maintenance reduces the cost but does not remove it. Rule authority has a residual price, and RQ4 quantifies the trade it buys." This is the cautionary result; it is reported as the finding, not hidden. |
| **C.** H1 not positive | "Under these drifts, rule-layer staleness did not measurably cost detection beyond the cost of fusion itself." If H1 is negative: "rule authority cost less after the shift than before it". RQ2 is reported without any recovery claim. The contribution narrows to the RQ1 staleness trajectories, RQ4 and the RQ5 sign. |
| **D.** H1 positive; HR not shown | "Stale rule authority costs detection, and this maintenance did not measurably recover it." RQ2 is reported as estimated, with no dominance wording. |
| **E.** H1 positive; HR negative | "Stale rule authority costs detection, and maintaining the rules made detection worse." RQ2 then shows which operator group did the harm. |

In patterns D and E, the H5 result is reported beside the headline.

**Overlays**

| Overlay | Wording |
|---|---|
| **RQ2**, withdrawal dominance, with the "most" condition met (§8.1) | "Most of the recovery comes from withdrawing stale rules and handing their rows back to the adaptive detector, not from learning new rules." |
| **RQ2**, withdrawal dominance only | "Withdrawing stale rules contributed the largest share of the recovery." |
| **RQ2**, addition dominance | The same two wordings, for learning new rules. This agrees with prior ablations. |
| **RQ2**, neither | Attribution is reported as estimated. No dominance wording. |
| **RQ3**, equivalent | "Timing rule maintenance by the supervised drift signal gave no benefit as large as 0.03 MCC over a fixed schedule, in line with much of the model-retraining literature." |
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
| SC2 | Class-conditional shift of one attack family (DoS GoldenEye) | Confirmatory |
| SC3 | Gradual covariate shift of the benign source; post region from the start of the ramp | Confirmatory |
| SC4 | Introduction of an unseen attack family (FTP-Patator) | Confirmatory |
| SC5 | Natural drift, in an independent dataset with natural temporal order | Confirmatory; the only environmental replication |

### 11.1 SC1–SC4: common construction

**These are constructed streams.** Rows are real CIC-IDS2017 flows, but their order is built. The files used here carry no timestamps, and a constructed order makes the designed change the only systematic one. The price is that bursts and natural slow changes are absent. Only SC5 has natural order.

**Source.** The eight CSV files of the `MachineLearningCVE` release, fixed by SHA-256 when the scenarios are built. In order:
1. remove rows with a non-finite value or a negative flow duration;
2. compare rows on all feature columns except `Destination Port`. Keep the first of identical rows, in file order from Monday to Friday, and remove every row whose feature values occur under both a benign and an attack label;
3. for the service split, remove benign rows whose features occur both with and without port 443.

**Partitions.** Every scenario has 200,000 rows and exactly 10% attacks in each partition:

| Partition | Rows | Attacks |
|---|---|---|
| Training | 60,000 | 6,000 |
| Development | 20,000 | 2,000 |
| Stream, pre region (rows 0–39,999) | 40,000 | 4,000 |
| Stream, post region (rows 40,000–119,999) | 80,000 | 8,000 |

**Order.** The stream is filled in blocks of 2,000 rows, each with exactly 200 attacks and the family and service shares given below. Positions within a block are random. Prevalence is therefore near-constant in every window.

**Selection.** Each source pool is sorted by the SHA-256 of its name and the row's feature values, and rows are taken from the top without replacement. DoS Hulk and DDoS rows are dealt to SC1, SC2, SC3 and SC4 in turn. No row appears twice, within or across scenarios.

**Why the post region has 80,000 rows.** At a latency of 5,000, a rule built and validated only on post-boundary rows can be published 30,000 rows after the boundary at the earliest, and an old rule can be withdrawn on such evidence after 15,000. At least 50,000 rows then remain to show the effect. The last M-per transaction completes by row 120,000, the end of the stream, at every latency and horizon level of §6.

### 11.2 SC1–SC4: the designed changes

| ID | Benign source | Attacks before the boundary | What changes at row 40,000 |
|---|---|---|---|
| SC1 | Monday | DoS Hulk 50%, DDoS 50% | Benign flows to port 443 (HTTPS), absent from training, development and the pre region, become 25% of benign traffic at once |
| SC2 | Wednesday | DoS Hulk 37.5%, DDoS 37.5%, *short* DoS GoldenEye 25% | The GoldenEye flows become *long* ones: the family is split at its median flow duration (11,588,797 µs) |
| SC3 | Tuesday | DoS Hulk 50%, DDoS 50% | As SC1, but the HTTPS share rises linearly from 0 to 25% over 30,000 rows (rows 40,000–69,999) and then stays |
| SC4 | Thursday | DoS Hulk 50%, DDoS 50% | FTP-Patator, absent before, becomes 25% of attacks; Hulk and DDoS fall to 37.5% each |

In SC2 and SC4 the benign mix is drawn from the day as it is, without a service split.

**Supply after cleaning** (counted 22 December 2026):

| Pool | Available | Most needed |
|---|---|---|
| Benign without HTTPS: Monday; Tuesday | 326,609; 287,981 | 162,000; about 165,000 |
| Benign HTTPS: Monday; Tuesday | 131,514; 91,389 | 18,000; about 15,000 |
| Benign, all services: Wednesday; Thursday | 379,437; 331,631 | 180,000 each |
| DoS Hulk; DDoS | 172,712; 128,011 | 36,500 each over SC1–SC4 |
| GoldenEye, short; long | 5,143; 5,143 | 3,000; 2,000 |
| FTP-Patator | 5,931 | 2,000 |

**Why these choices.** They rest on row counts and feature distributions only. No detector was trained.
- *HTTPS, not another day.* Changing only the day hardly changes benign traffic: the median Kolmogorov–Smirnov distance over the features was 0.03 to 0.07 in samples. Adding HTTPS at its natural share (29% on Monday, 24% on Tuesday) gives 0.14 and 0.12.
- *GoldenEye by duration.* The halves differ clearly (median distance 0.45). They were made by selecting on one feature, so this is a constructed shift, not an observed change in attacker behaviour.
- *FTP-Patator, not Bot.* Bot has 1,412 usable rows and PortScan 1,850; 2,000 are needed. FTP-Patator is the largest remaining family, and it is a password-guessing attack, unlike the two flooding attacks in training.

**Limits stated in advance:**
- *No recurring drift.* No scenario returns to an earlier state, so G_re can act mainly on rules withdrawn by a borderline failure. A small reactivation effect here says nothing about recurring drift.
- *Label errors* are known in CIC-IDS2017. Corrected variants may be added only as labelled sensitivity analyses.
- *Removing duplicates* removes most PortScan rows and many Hulk rows. The streams do not reproduce the dataset's traffic volumes.

### 11.3 SC5: selection criteria

These criteria are fixed by the commit that adds this section, before any candidate is assessed against them. *Declared:* an archived assessment of 19 December 2026 had selected UGR'16, so its author, Claude, knew that result when writing them. The reviewer is asked to check that they do not favour it.

**Eligibility (all required, judged from source facts):**
1. Public, with terms that permit research use.
2. Captured on a different network from CIC-IDS2017.
3. Flow records, or packet captures from which flows can be computed, with at least 10 usable features that need neither the label nor later flows.
4. A benign or attack label for each flow, with a documented labelling method.
5. Timestamps that give a natural order, over at least 7 calendar days.
6. After cleaning, at least 200,000 rows in natural order that can be split into training, development and stream, with both classes in each and at least 1% attacks in training and stream.
7. No published audit that shows its labels or features to be unusable for benign-versus-attack detection. Known errors are listed.

**Ranking of eligible candidates:**
1. *Provenance:* real production traffic, before a testbed of another institution, before a testbed by the makers of CIC-IDS2017.
2. *On a tie:* fewer changes needed to map its features to the design.
3. *Then:* the longer time span.

**Procedure:**
1. At least three candidates are assessed: CSE-CIC-IDS2018, UNSW-NB15, and at least one flow dataset from a production network.
2. No detector is trained and no arm is scored.
3. Rejections are kept with their reasons.
4. The scenario specification then covers the time-order split, the feature set, prevalence, latency in SC5's own time units, the M-per clocks, and either comparable pre and post regions or a declaration that SC5 is analysed separately.
5. If no candidate is eligible, dropping SC5 changes D3 and needs the owner's decision. The environmental claim then narrows.

## 12. Claim boundaries

- Every claim rule of the research gap (§2) applies, and so does the scope of Amendment 2.
- **Within CIC-IDS2017:** SC1–SC4 results describe fixed, constructed streams of CIC-IDS2017 flows. They are not natural production drift.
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

## 14. Open items: how each was settled

All decisions below were taken by Claude on 22 December 2026, on the owner's instruction to resume Stage 2. None has been checked by an independent person.

| # | Item | Settled as | Where |
|---|---|---|---|
| 1 | Lifecycle operator | Written in full | §5.6 |
| 2 | R0 extraction | Written in full; the same explainer for both detectors | §5.1 |
| 3 | B1 training | Written in full | §5.1 |
| 4 | Neural adaptation | 500 steps, half recent rows and half training rows; cooldown of one latency | §5.2 |
| 5 | M-per clocks | T/6 apart, with a random phase per seed | §4 |
| 6 | SC1–SC4 specifications | Written; Bot replaced by FTP-Patator | §11.1–11.2 |
| 7 | SC5 | **Criteria fixed; selection and specification still open** | §11.3 |
| 8 | Preprocessing and features | 68 features, signed log, standardised on training data | §5.1 |
| 9 | One-sided H1 | Made two-sided | §8.1 |
| 10 | Margins | Kept, now justified in recall and false-positive terms | §8.1 |
| 11 | n₀ = 40 | Kept, now justified by what 40 seeds can detect | §8.5 |
| 17 | H1 positive without recovery | Patterns D and E added | §8.7 |
| 18 | Different thresholds | One threshold for every arm | §5.1 |
| 19 | Gate bounds | One-sided Wilson; bootstrap, support and point criteria dropped | §5.4 |
| 20 | No recurring drift | Stated as a limit | §11.2 |
| 21 | Post-region length | 80,000 rows | §11.1 |
| 22 | RQ5 moderator | Definitional and empirical parts separated | §8.1 |
| 23 | "Most of the recovery" | Needs more than half of a shown recovery; addition dominance named | §8.1, §8.7 |
| 24 | When validity is evaluated | On all rows of w, dated one latency later; Amendment 3 | §7 |
| 25 | Criteria in the map | Recovery is hypothesis HR; adjusted tests decide; "equivalent" reworded | §8.1, §8.7 |
| 26 | Symbolic score | Highest confidence; score always on the rule's side of the threshold | §5.6 |
| 27 | Undefined scores | Rules for NA and 0 | §7 |
| 28 | Blinded variance | Claim and naming corrected | §8.5 |
| 29 | Equivalence intervals | Matched to the Holm level | §8.2 |
| 30 | Empty clause | Removed; the sign requirement of Amendment 1 stays | §8.1 |
| 31 | Superseded | Until the validation rows have been *predicted* | §2, §5.4 |

**Found while settling them, and settled too:**

| # | Item | Settled as | Where |
|---|---|---|---|
| 32 | A precision bar of 0.80 cannot detect a stale benign rule when 90% of traffic is benign | A separate benign bar, 0.98 at 10% attacks | §5.4, §7 |
| 33 | Withdrawal cannot raise MCSC, so "withdrawal dominance in MCSC" could never be shown | H2m kept as a test, without a dominance claim | §8.1 |
| 34 | A drift signal before enough labels exist would waste one of M-drift's four slots, which cannot happen to M-per | Such signals are logged without using a slot | §5.3 |
| 35 | The v0.7 explainer differed between B1 and B2 | One explainer | §6 |
| 36 | Synthesis intervals were not said to be unadjusted | Stated | §8.4 |

**For the independent reviewer (step 2.4).** Claude's position is given so that it can be challenged:

| # | Question | Claude's position |
|---|---|---|
| 12 | Is the four-group mapping (§3, §5.6) right, with replacements atomic and re-evaluation of existing rules in G_add? | Keep. Splitting a replacement would create rule bases that no real system would publish. As a result, G_add can withdraw a rule when it replaces it |
| 13 | Is the re-estimation rule sound, with bounds 40 and 120, and what does n_final reveal? | Keep. The preliminary simulation shows an error rate of at most 0.013 at a nominal 0.010. n_final reveals roughly how large the differences are, but not their sign |
| 14 | Is the common evidence rule (§5.4) fair to both timings, and are the class bars reasonable? | Keep. The bars are judgements |
| 15 | Does D4's "seeds chosen by power" cover the 10-seed factor modules? | No; they are estimation only. Ten seeds detect only effects of about one standard deviation |
| 16 | Should Amendment 1 stay? | Yes |
| 37 | Do the SC5 criteria (§11.3) favour UGR'16? | They were written to be neutral, by an author who knew the earlier result |
| 38 | Is adding HR to Family A right? It lowers the strictest level from 0.0125 to 0.01 | Yes. The map cannot speak of recovery without testing it |

**Still to do in Stage 2:** SC5 selection and specification (item 7), the independent review, and the freeze.

## 15. Revision record

- **v0.1–v0.6 (18–19 December 2026).** Drafted by Claude. Revised after two adversarial review passes by separate Claude review agents (21 and 11 findings), and after Amendments 1 and 2. These were not independent human reviews.
- **v0.7 (19 December 2026).** All dependencies on the archived earlier work removed: cited rules are either stated here or listed in §14, and pilot numbers are removed. The release and reproduction gates are replaced by the stage plan in §10. No design choice changed.
- **v0.7, additions of 22 December 2026.** Items 17–31 added to §14, found while writing the thesis. No design choice changed.
- **v0.8 (22 December 2026).** Items 1–6, 8–11 and 17–36 settled, and the SC5 criteria fixed. These change the design: one threshold for all arms; class-specific precision bars; a simpler gate; hypothesis HR added to Family A; H1 two-sided; new claim-map patterns D and E; FTP-Patator instead of Bot; constructed streams with disjoint rows. Drafted by Claude; not independently reviewed.
