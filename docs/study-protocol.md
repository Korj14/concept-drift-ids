# Study protocol

**Version:** 1.4, 25 December 2026 (version 1.0 with the dated amendments in §15). **Status:** FROZEN, **without review by an independent person**; the owner decided on 23 December 2026 that the study does without one (decision log). The hash of this file is in the decision log. Every change is a dated amendment, listed in §15 and in the decision log.
**Governed by:** [`research-gap.md`](research-gap.md). "D1–D7" and "Amendment 1" to "Amendment 10" refer to it.

**What this document is.** The concrete study design required by the research gap. It must be complete and frozen before any experiment runs. No independent person has reviewed it.

**What changed in v0.9 and v1.0.** The independent dataset is selected and specified (§11.3–11.5). Four adversarial reviews by Claude agents found flaws, which are fixed; §15 and [`design-review.md`](design-review.md) list them. No detector was trained, no rule was built and no outcome was computed. The only data used were row counts and feature values of raw files.

**What changed in v1.1.** How SC1–SC4 are built: attack flows without attacker payload are removed, SC2 changes in a different way, SC4 takes its benign traffic from other half-days, and one analysis on a corrected version of the dataset is now planned (§11.1–11.2, §15). Nothing else changed.

**What changed in v1.2.** Two scenarios are added, SC6 and SC7. They repeat the designs of SC3 and SC4 on a second dataset, the corrected CSE-CIC-IDS2018 (§11.6). The synthesis and the claim rules are extended to them (§8.4, §8.7). Arms, estimands, hypotheses, tests, margins and the seeds of SC1–SC5 are unchanged.

**What changed in v1.3.** Two comparisons are added: an arm that rebuilds the whole rule layer (M-reb, §4) and an established adaptive method (ARF, §4.1). An early check on spare rows comes before the experiments (§10.1). All three are estimation or feasibility only. Two claim rules become stricter: a wider claim of equivalence needs a scenario in which maintenance gained something (§8.4), and headlines name their data exactly (§8.7). Hypotheses, tests and margins are unchanged.

**What changed in v1.4.** The owner asked for real answers to the criticisms that were still open. Up to version 1.3, each scenario was one stream, so its intervals described the training of the detector and not the choice of the traffic. SC5, SC6 and SC7 are now repeated on eight further streams each, and no wider claim is made unless these streams confirm it (§8.4, §11.7). SC4 and SC7 are repeated with nine other new attacks (§11.8). The analysis on corrected data covers every hypothesis, with 40 seeds instead of 10 (§11.5). The tests are also adjusted over the whole study (§8.2). Everything is added or made stricter: the scenarios, estimands, hypotheses, margins and primary tests stay as they were.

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
- with operator groups disabled;
- rebuilt as a whole at drift-signal events.

Every maintained arm uses one common evidence rule (§5.4), so arms differ only in *when* the operator runs and *which* transitions it may publish. M-reb is the exception: it replaces the layer instead of maintaining it. Arms are compared within seed. There are seven scenarios: four constructed CIC-IDS2017 streams (SC1–SC4), two constructed CSE-CIC-IDS2018 streams (SC6, SC7), and one stream in natural time order from an independent dataset (SC5, APPRAISE). "Constructed scenarios" means SC1–SC4, SC6 and SC7. Seeds are disjoint per scenario, and their number is fixed by a pre-registered blinded re-estimation (§8.5).

## 2. Terms

- **Neural trajectory (Phase A).** For one scenario and seed: everything the detector does over the stream. That is its predictions, its supervised error monitor, label maturation, replay selection and neural updates. It is computed once, without any rule layer, and then fixed. Every rule-layer arm reads it, and no arm can change it.
- **Rule-layer arm (Phase B).** A rule-layer policy applied read-only to a fixed trajectory.
- **Hybrid score.** On rows covered by a resolved active rule ("rows decided with rule authority"), the score is λ·neural + (1 − λ)·symbolic, with the symbolic score of §5.6. Elsewhere it is the neural probability.
- **Boundary.** The evaluator-only index where the scenario's controlled change begins. It is never an input to any detector, scheduler, updater or operator.
- **Pre and post region.** The rows before the boundary, and the rows at or after it. For a gradual shift, the post region starts at the start of the ramp.
- **Opportunity.** One invocation of the rule-maintenance operator. Each arm has a cap of 4 per stream in the constructed scenarios and 12 in SC5, whose stream is 3.7 times as long.
- **Transaction.** An opened opportunity whose candidate generation and validation run under §5.4. It ends in one of two ways:
  - *completed:* validation finished, and the permitted transitions, if any, were published;
  - *censored:* the stream ended first.
- **Monitor event.** For the supervised monitor, a neural *update*, whether triggered by a detection or a follow-up (§5.2). For the label-free monitor, a detection or its follow-up (§5.3).
- **Recovery.** The post-region gain of a maintained arm over frozen rules, MCC(M-drift) − MCC(F). It is not the same quantity as the cost of staleness, which is a difference-in-differences (§8.1).

## 3. Operator groups (complete mapping)

**What the flags control.** This protocol defines four groups and maps every transition and side effect of the lifecycle operator to exactly one of them. Candidate generation and validation **run in every maintained arm**, whatever the flags. The flags control only which transitions may be *published*, so evidence is identical across knockouts.

| Group | Transitions and side effects published only when the group is on |
|---|---|
| **G_add: integration and re-evaluation** | `new_addition`; `refined` with its paired `refined_predecessor` (one atomic replacement); `merge_consolidation` with the `merged` inputs (atomic); cross-class replacement in which the candidate dominates and the incumbent is demoted (atomic); the `unresolved_cross_class_conflict` record, whose overlap rows abstain (§5.6); every outcome of re-evaluating existing rules against each other: same-class consolidation, cross-class demotion or a conflict relation |
| **G_wd: failure withdrawal** | Demotion of an active incumbent after a failed validation (`quality_failed`); retirement after the second consecutive failure (`retired`) |
| **G_re: reactivation** | `demoted → active` and `retired → active` (`reactivated`), subject to §5.6 |
| **G_cr: confidence refresh** | Updating a retained rule's confidence score at completed opportunities |

- **Completeness.** If the implementation publishes any effect not in this table, the implementation-stage tests fail. The failure is not resolved by assigning the effect to a group after the fact. M-reb (§4) is the one exception. It does not use the lifecycle operator, and its only published effect is `rebuilt`: the old layer out and the new one in, as one step. Any other effect in M-reb fails the tests.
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
| **M-per** | R0, all groups | As many clocks as the cap, equally spaced. With cap m and a stream of T rows, the spacing is ⌊T/(m + 2)⌋ and the first clock is drawn per seed, uniformly from one spacing up to, but not including, two. Constructed scenarios: 20,000 rows apart, first between rows 20,000 and 39,999. SC5: 31,678 rows (63 hours) apart | Primary schedule comparator, budget-matched to M-drift: the same cap and the same evidence rule (§5.4) |
| **M-lag** | R0, all groups | Each *opened* M-drift opportunity's clock plus 10,000 rows. Clocks beyond the stream are dropped and counted, so M-lag opens at most as many opportunities as M-drift | Secondary: separates timing by the drift signal from immediacy after a neural update |
| **M-lf** | R0, all groups | Events of the label-free input-shift monitor (§5.3), which does not trigger neural updates | Secondary trigger-signal contrast (D2) |
| **M-reb** | R0, then replaced as a whole | as M-drift | Secondary: does keeping and maintaining single rules do better than distilling a new layer each time? |
| **K-{S}** | R0, groups S on | as M-drift | The 14 non-empty proper subsets S of {G_add, G_wd, G_re, G_cr}; RQ2 |

- **What M-drift − M-per measures.** Maintenance timed by the shared supervised drift signal against maintenance on a fixed schedule, under one evidence rule.
- **Why the schedule's phase is random.** Fixed clocks could happen to fall just after the boundary, which would flatter the schedule, or just before it, which would harm it. With a random phase, the distance from the boundary to the next clock is spread evenly over a full interval, and Δ₃ averages over it. The price is more seed-to-seed variation in Δ₃.
- **M-drift is synchronised with neural updates.** The M-drift signal is the one that triggers neural updates. An M-drift advantage is therefore reported as an advantage of *maintenance timed with detector updates by the supervised signal*, not of drift detection as such.
- **M-lag and M-lf are descriptive only.** No causal attribution rests on them.
- **M-reb, exactly.** It has the clocks, the generation and validation evidence, the candidates (§5.6) and the gate of M-drift. Only publication differs: at a completed validation the whole active layer is dropped, and every candidate that passed the gate becomes the new layer, with its confidence from the validation evidence. There is no comparison with old rules, no merging, no reactivation and no record of failures. If no candidate passes, the layer is empty and the detector decides alone; such rebuilds are counted. The four operator groups do not apply to it, and it takes no part in RQ2.
- **The budget is matched by cap and evidence rule.** Realised counts are reported, not forced equal: opened, completed and censored transactions per arm. A sensitivity analysis restricted to seeds in which M-drift and M-per completed the same number of transactions is reported descriptively.

### 4.1 External reference: an adaptive random forest

All arms above are versions of one system. **ARF** is an established adaptive method from the literature, run on the same streams: the adaptive random forest of Gomes et al. (*Machine Learning* 106, 2017), in which each tree has its own drift detectors and is replaced when they fire. Among the adaptive learners in the reviewed intrusion-detection studies, it is one of the most used.

- **It is not an arm.** It has no rule layer and does not run on the Phase-A trajectory.
- **Implementation.** `ARFClassifier` of the Python library `river`, in the version pinned for §5.2, with every parameter at the library default (10 trees; ADWIN for warnings and for drift). Nothing is tuned.
- **Same information as the detector.** The same preprocessed features (§5.1). It learns the training partition once, in row order. In the stream it predicts row t first, and then learns the row whose label is released at t, so it has the same label latency.
- **Threshold.** By the rule of §5.1, on its own scores on the development partition, which it does not learn.
- **Seeds.** The first 10 of each block, at the primary latency. The seed controls the forest's random numbers.
- **What it shows.** Whether the neural detector, and the hybrid built on it, detect better or worse than an established method. MCC(N) − MCC(ARF), MCC(F) − MCC(ARF) and MCC(M-drift) − MCC(ARF) are reported for the pre and post regions, with 95% intervals. It is a different kind of model, so the difference says nothing about rule maintenance. No claim to beat the state of the art is made from it. The wording is fixed in §8.7.
- **A known handicap.** With late labels, a forest with drift detectors did worse than one without them in one study (Ceschin et al. 2024). This is stated beside the result.

## 5. Shared design

### 5.1 Detector, preprocessing and rule layer

**Features.** The CIC-IDS2017 files hold 78 feature columns. Ten are removed, leaving **68**:
- `Destination Port`. It identifies a service, and SC1, SC3 and SC6 are built by withholding one;
- the second copy of `Fwd Header Length`;
- the eight columns that are constant in all eight files: `Bwd PSH Flags`, `Bwd URG Flags` and the six `Avg … Bulk` columns.

SC6 and SC7 use the 68 columns of the corrected files that match these 68 (§11.6). SC5 has its own 16 (§11.5).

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
- **Drift monitor:** ADWIN on the hard error of the neural-only decision, as its label arrives.
  - *Implementation:* the ADWIN class of the Python library `river`, with δ = 0.002, a check every 32 rows, and every other parameter at the library default. The version is pinned and recorded in Stage 3.
  - *Only a rise counts:* a detection is used if the mean of the retained window is above the mean before the cut. A detected fall is ignored.
  - The monitor is reset at each update, and then reads only rows predicted by the current checkpoint.
- **Cooldown.** After an update at t, the next is possible at t + max(L, 1,000), because the new checkpoint has too few labelled predictions before then. A detection inside the cooldown triggers an update when it ends.
- **Follow-up update.** Each detection-triggered update at clock t schedules one more update at t + L + 10,000, with the same settings. If another detection-triggered update comes first, it replaces the pending follow-up with its own. A follow-up does not schedule another. If a detection and a follow-up fall on the same clock, one update is made, and it counts as detection-triggered.
  - *Why.* Right after a sudden shift, almost all matured labels are older than the shift. An update then learns little about the new traffic, and rule maintenance at the same clock has almost no new evidence. At t + L + 10,000, the latest 10,000 matured rows all come from after the detection.
- **An update** continues training all layers of the current checkpoint for 500 steps: AdamW with a fresh state, learning rate 0.0003, weight decay 0.0001, dropout on. Each batch of 256 holds 128 rows from the most recent 10,000 matured rows (**replay**) and 128 from a fixed random sample of 10,000 training rows (**anchor set**), drawn with replacement. A detection with fewer than 2,000 matured rows is discarded, with no reset and no follow-up. τ and the preprocessing do not change. The number of updates is not capped, and it is reported.

- **Timing.** The new checkpoint takes effect for the next prediction. Training time is measured but does not delay the stream.
- **Sampling seeds** are derived from the study seed, as the first 64 bits, read big-endian, of the SHA-256 of `"v2:<scenario>:<seed>:<stream>"`. The `<stream>` names are listed in the code and frozen with it in Stage 3. `<scenario>` is the scenario's name; for a further stream of §11.7 its own name, for example `SC6-wed14`; and for the corrected data (§11.5) and the versions with another new attack (§11.8) the name of the scenario, so that a seed means the same there. Seed-to-seed variation therefore includes replay sampling.

These settings are conventional values. They were not tuned and will not be tuned on any scenario. Synthetic tests only show that the mechanism works.

A difference in the neural trajectory between any two arms is a critical defect.

### 5.3 Label-free input-shift monitor (M-lf only)

- **Statistic.** For each arriving row, the squared Mahalanobis distance of its preprocessed features. The mean and a Ledoit–Wolf shrinkage covariance are fitted on the **training** partition.
- **Transform.** The distance is mapped through its empirical CDF on the **development** partition, which was held out from that fit. The result lies in [0, 1], and is approximately uniform when there is no shift.
- **Detector.** ADWIN, as in §5.2, on the transformed value. A change in either direction counts. It resets after each detection. Each detection at t schedules a follow-up opportunity at t + L + 10,000, by the rule of §5.2.
- **Inputs.** Only arrived inputs, no labels. It is identical across arms and never triggers neural updates.
- **Hold rule (every triggered arm, M-drift included).** An event that arrives while a transaction is pending, or before the generation window of §5.4 has matured, is held. At most one is held; a later one replaces it. It opens an opportunity at the first clock at which neither condition applies. A slot is used only when an opportunity opens.
- **Expected firing.** Benign-source shifts and attack bursts. Both are part of what it measures.

### 5.4 Common evidence rule (every maintained arm)

Every maintained arm uses one evidence rule, whatever opens its opportunities.
1. **Order at clock t:**
   1. prediction t is committed;
   2. labels due at t are released;
   3. the monitors are read, and any neural update is made;
   4. any transaction whose last validation label was released at t is completed, and its transitions are published;
   5. an opportunity is opened, if one is due.

   New checkpoints and published rules take effect from prediction t + 1.
2. **Snapshot.** The checkpoint captured is the one effective for prediction t + 1. An M-drift opportunity therefore works on the newly adapted detector.
3. **Generation evidence.** The most recent 10,000 rows whose labels have matured by t. No opportunity opens before that many exist; the clocks of M-per all fall later. On these rows, detector decisions are those of the captured checkpoint, re-scored.
4. **Validation evidence.** The next 10,000 rows of the stream, with labels used as they mature. Fidelity uses the **neural-only** decisions stored in Phase A for those rows, never the hybrid's and never re-scored ones.
5. **Updates during validation do not cancel a transaction.** If the detector changes while the validation rows are being predicted, their stored decisions come from two checkpoints. A rule that fits only the old one then loses fidelity and fails by the ordinary gate. Such transactions are counted. (Up to v0.8 they were cancelled. That penalised the schedule, whose clocks ignore updates, and it often left a triggered arm with nothing.)
6. **Gate.** A rule passes if, on the validation evidence:
   - it covers at least 25 rows;
   - the one-sided Wilson 95% lower bound of its precision is at least its **class bar**: 0.80 for an attack rule and **0.98** for a benign rule;
   - the one-sided Wilson 95% lower bound of its fidelity is at least 0.90;
   - it has at most 4 conditions.

   *Why the bars differ.* At 10% attacks, a benign rule that covers every row is already 90% precise. A bar of 0.80 would accept it, and would never call a benign rule stale. The benign bar allows about one fifth of the usual attack share, which is 10% in the constructed scenarios and near 9% in most hours of SC5.

   *What the bounds imply.* With a perfect record, an attack rule needs 25 rows and a benign rule 133.
7. **Failure of an incumbent** (`quality_failed`). A rule fails only if the evidence shows it to be bad: with at least 25 covered rows, the one-sided Wilson 95% *upper* bound of its precision is below its class bar, or that of its fidelity is below 0.90. These are the *invalid* and *unfaithful* states of §7. A rule that neither passes nor fails is `undecided`: its state and its failure streak do not change, and this is logged. Without this third case, a sound rule could be withdrawn simply because 10,000 rows gave it less evidence than the 20,000 development rows that admitted it.

### 5.5 Seeds and units

- **Disjoint seed blocks per scenario:** SC1 1000–1119, SC2 2000–2119, SC3 3000–3119, SC4 4000–4119, SC5 5000–5119, SC6 6000–6119, SC7 7000–7119. The early check (§10.1) uses 8000–8039 and 9000–9039. Each block is used in ascending order. The first n₀ = 40 are always run, and §8.5 fixes how many more. The further streams (§11.7) use five seeds each: those of stream k of a scenario begin at the start of its block + 200 + 10k, so SC6-wed14 has 6210–6214.
- **What a seed controls:** detector initialisation, dropout, minibatch order, surrogate fitting, attribution sampling, replay and anchor sampling, and the phase of the M-per clocks. The data stream is fixed per scenario.
- **Scope of inference.** Inference is **conditional on each fixed stream**. Seed-level intervals describe algorithmic variability on that stream. They are not a sampling distribution over environments. How much the choice of the traffic adds is estimated for SC5, SC6 and SC7 on further streams (§11.7), where the stream is the unit. SC1–SC4 cannot be repeated in this way.
- **Shared structure.** SC1–SC4 share no row, and no two of them take benign traffic from the same capture day (§11). They still share one network, one capture week, one flow extractor and two attack families, so they are not independent environments. SC6 and SC7 come from a second network and another year, but from the same makers, with the same kind of attack tools. They share two attack families with each other, and their designs with SC3 and SC4. This limits the synthesis (§8.4).

### 5.6 Lifecycle operator

**States.** A rule is *active* (it takes part in fusion), *demoted* (out of fusion after one failure, or after being replaced or merged) or *retired* (out after two consecutive failures). Demoted and retired rules keep their identity and are still evaluated at every completed validation. The two differ only as records: both are out of fusion, and both can return.

**Candidates.** At an opportunity, steps 1–3 of §5.1 are repeated with the captured checkpoint, and all samples are drawn from the generation evidence. A leaf becomes a candidate if it covers at least 25 generation rows, with point precision at or above its class bar and point fidelity of at least 0.90.

**Comparing rules.** The overlap J of two rules is the Jaccard index of the validation rows they cover (0 if neither covers any). Two rules of one class are the **same rule** if J ≥ 0.95, and **related** if 0.50 ≤ J < 0.95.

**Processing order at a completed validation.** Every rule and candidate is first put through the gate on the validation evidence, and incumbents are marked passed, failed or undecided (§5.4). Then:
1. **Candidates** that passed, in descending order of the lower bound of precision, then coverage, then rule text. Each is compared with the rule base as the previous one left it. The first line that applies is used; with several matching rules, the one with the largest J:
   - *same rule as an active rule:* discarded, unless that rule failed; then it replaces it (`refined`);
   - *related to an active rule:* replaces it (`refined`) if that rule failed or the candidate's lower bound of precision is higher; otherwise discarded;
   - *opposite class, J ≥ 0.50 with an active rule that failed:* added, and that rule demoted, as one step;
   - *otherwise:* added (`new_addition`).

   Candidates are not compared with demoted or retired rules. If the traffic calls for an old rule again and the tree finds it again, it enters as a new rule, and step 4 keeps the old copy out. G_re is therefore credited only with rules that were *not* learned again at the same opportunity. This is a structural property, stated beside every G_re result.
2. **Existing pairs.** If at least 95% of the rows of one active rule are covered by another of the same class, and both passed, the smaller is merged into the larger; with equal coverage, the later in the order of step 1 is merged. Rules added in step 1 are included. In an active pair of opposite classes with J ≥ 0.50 where one passed and one failed, the failed rule is demoted.
3. **Withdrawal.** Every remaining active rule that failed is demoted. A rule that was already demoted when the opportunity opened is retired when its failure streak reaches 2.
4. **Reactivation.** A rule that was already demoted or retired when the opportunity opened, and passed, becomes active, and its failure streak is cleared. It stays out if an active rule of its class has J ≥ 0.50 with it or covers at least 95% of its rows.
5. **Confidence refresh** of every retained active rule that covers at least 25 validation rows.

**Order within steps 2 and 4.** Rules are taken in the order of step 1, and the rule base is updated after each action.

**Failure streak.** A failure adds 1, whether it leads to demotion in step 3 or to replacement in step 1 or 2. A pass sets the streak to 0, even if the rule cannot return. An undecided result leaves it. A rule that was replaced or merged without failing has a streak of 0. With G_wd off, streaks do not advance (§3).

Each step publishes only if its group is on (§3). Steps 1 and 2 belong to G_add, 3 to G_wd, 4 to G_re and 5 to G_cr.

**Conflict.** If active rules of both classes cover a row, the rule layer abstains and the detector decides. A pair of opposite-class active rules that share validation rows is recorded as `unresolved_cross_class_conflict`.

**Confidence.** A rule's confidence c is its one-sided Wilson 95% lower bound of precision at its last publication or refresh: on development rows for R0, on validation rows afterwards. Addition, replacement and reactivation are publications and set c. A merge leaves the surviving rule's c unchanged. If several active rules of one class cover a row, the highest c is used.

**Symbolic score.** Let u = (c − 0.5) / 0.5, limited to [0, 1]. The symbolic score is τ + (1 − τ)·u for an attack rule and τ − τ·u for a benign rule. It lies on the rule's own side of τ, or at τ itself when u = 0, so:
- when the rule and the detector agree, the fused decision is theirs, whatever c is;
- a confidence refresh can change a decision only where rule and detector disagree. For benign rules that pass, c lies between 0.98 and 1, so G_cr has little room to act on them. Undecided rules, and failed rules kept because G_wd is off, can be refreshed below the bar.

## 6. Factor modules (D2)

**Design.** Each factor is varied one at a time from the primary configuration; interactions are not estimated. Each factor runs on all seven scenarios, on the first 10 seeds of each block unless the table says otherwise.

**Analysis.** Estimation only: effect sizes with 95% intervals, and no confirmatory tests. The 10 seeds are not chosen by power, and this is stated.

| Factor | Levels (primary first) | What changes | Arms |
|---|---|---|---|
| Trigger signal | supervised error; label-free input shift; schedule | Phase B only | M-drift, M-lf, M-per (core arms, so all seeds) |
| Rule provenance | P1 distilled; **P2 label-induced** | Phase B only | F′, M-drift′ and M-per′ (P2); F°, M-drift° and M-per° (P1 without any fidelity criterion: not in the gate, the candidate screen or the failure rule). The provenance contrast is P2 against P1°, so origin is not confounded with the gate |
| Authority weight | λ = 0.5; 0.7; 0.9 | Re-scoring only, with the same τ (§5.1) | F, M-drift, M-per (all seeds) |
| Validation gate | on; accept-all | Phase B only | M-drift^acc, M-per^acc |
| Label latency | 5,000; 0; 10,000 rows | A new Phase A per level | N, F, M-drift, M-per |
| Evidence horizon | generation and validation windows of 10,000; 5,000; 15,000 rows | Phase B only | M-drift, M-per |
| Detector capacity | B1 MLP; **B2 FT-Transformer** | A new Phase A; R0 re-distilled from B2 | N, F, M-drift, M-per |

**P2 is independent of the detector:**
- The initial rules come from a depth-4 tree fitted to training labels on the 12 features with the highest mutual information with the training label.
- P2 drops every fidelity criterion, as P1° does, and keeps every other criterion.
- Maintained P2 arms generate candidates by fitting the same tree to the labels of the generation evidence, on the 12 features with the highest mutual information there. P1° re-selects its features in the same way, by SHAP.
- No SHAP value, detector output or fidelity criterion enters P2 generation or acceptance. Fidelity is still *measured* as an outcome.

**Accept-all.** R0 and the timing are unchanged. Every surrogate leaf is a candidate, without a screen, and is treated as having passed. The same or a related active rule is always replaced. A candidate that covers no validation row gets c = 0.5, comes last in the order of step 1, by rule text, and is never merged in step 2. Withdrawal of incumbents still applies.

**B2** is an FT-Transformer (Gorishniy et al., NeurIPS 2021). Each feature is embedded as a token and processed with self-attention, a materially different inductive bias from the MLP. Its configuration is the published default:
- 3 blocks, token dimension 192, 8 attention heads;
- feed-forward factor 4/3; attention dropout 0.2, feed-forward dropout 0.1, residual dropout 0;
- AdamW with learning rate 0.0001 and weight decay 0.00001; batch size, maximum epochs and early stopping as for B1;
- adaptation as for B1, with learning rate 0.00003, which keeps the same ratio to the training rate.

**Explainer.** P1 extraction and maintenance use GradientExplainer for both B1 and B2, with the same sample sizes, so the capacity contrast contains no change of explainer.

**Compute fallback.** If timing on synthetic data shows that B2 is infeasible, B2 becomes a tabular residual MLP: 3 blocks, width 256, batch normalisation, dropout 0.10. This is decided before the experiments and recorded. No architecture claim beyond the MLP family is then made.

**Independent dataset.** Its latency levels are expressed in its own time units, in its scenario specification (§11.3).

## 7. Outcomes (D6)

Every outcome is computed per scenario, seed and arm.
- **Windows.** Non-overlapping windows of 5,000 rows that never cross the boundary. A shorter final window of a region is kept and flagged. Window means are row-weighted.
- **Undefined scores.** If a window or region holds only one true class, its MCC and MCSC are NA; it is left out of window means and counted. If both classes occur but only one is predicted, MCC is 0. Temporal consistency, churn and compatibility are NA when their row set is empty, and the cases are counted. Shares over rules, or over decisions made with rule authority, are NA when there are none, and are counted. In the constructed scenarios every window holds both classes.

**Detection:**
- MCC of the hybrid decision, over the pre and post regions and per window. "Post region" always means the whole of it, scored at once;
- PR-AUC, computed as average precision of the hybrid score, over the same regions and windows;
- the secondary set: F1, FPR, precision and recall.

**Explanation:**
- **Coverage:** the share of rows decided with rule authority.
- **Changed decisions:** the share of rows on which the hybrid decision differs from the neural-only one. Without it, an arm whose rules never change anything could be mistaken for a harmless one.
- **MCSC (macro correct symbolic coverage).** For class c, correct symbolic coverage is the share of true class-c rows that receive a resolved, correct symbolic prediction. Uncovered, conflict-abstained and symbolically wrong rows count as zero. MCSC is the unweighted mean over the benign and attack classes. Its components are always reported, so MCSC cannot hide whether a change came from benign or attack coverage, from correctness, or from abstention.
- **Temporal consistency.** The rows of window w + 1 are scored by the rule bases in force at the last row of w and of w + 1. Among rows to which both give a symbolic class, it is the share with the same class.
- **Churn and compatibility** compare two successive published versions of a rule layer on the 5,000 rows after the publication, or on as many as remain. *Churn* (Fard et al. 2016) is the share of rows on which the two hybrids decide differently. *Compatibility* (Bansal et al. 2019) is the share of rows decided correctly by the old version that the new one also decides correctly. For M-drift against M-reb, both are averaged over *completed transactions*; one that published nothing has churn 0 and compatibility 1.

**Staleness (RQ1).** Computed per rule and per window, for the rules active in that arm. In F, these are all the R0 rules throughout.
- **Evidence rows:** both quantities use the rows the rule covered in window w.
- **Validity `V_r(w)`:** the one-sided Wilson95 lower bound of class precision on those rows. It uses the labels of *all* those rows, and is dated to the row at which the last of them has matured: L rows after the end of w (Amendment 3). It is an evaluator measure; no arm reads it.
- **Fidelity `F_r(w)`:** the one-sided Wilson95 lower bound of agreement with the neural decision deployed at each row.
- **States:**
  - *valid* if V is at least the rule's class bar (§5.4: 0.80 attack, 0.98 benign); *invalid* if the one-sided Wilson95 upper bound is below it; otherwise *indeterminate*;
  - *faithful* and *unfaithful* by the same construction, against 0.90;
  - NA with fewer than 25 covered rows.
- **Derived measures:**
  - occupancy of the four determinate states, plus the indeterminate and NA shares;
  - time to the first invalid state;
  - the share of rule-authority decisions made by invalid rules;
  - withdrawal lag: rows from a rule's first invalid window to the publication that withdraws it;
  - false withdrawals: rules withdrawn although *valid* in the window before;
  - withdrawals classified by reason (quality failure, atomic replacement, merge, rebuild). A rule dropped by a rebuild counts as withdrawn only if no rule of its class in the new layer has J ≥ 0.95 with it (§5.6).
- **Censoring:** a rule that never becomes invalid, or is never withdrawn, is counted as censored at the end of the stream. Times are summarised by medians and by the censored share.

**Trigger and lifecycle:**
- detector events and their timing relative to the boundary (evaluator only);
- transactions by outcome (completed, censored), those that published nothing, and those during which the detector changed;
- every lifecycle transition, with its group (`rebuilt` has none);
- rule-layer versions.

**Cost.** Wall-clock and CPU time per phase and arm, and the number of candidate evaluations.

**Run failure.** A crash, an integrity breach or missing output is a *run failure*. A censored transaction is a lifecycle event, not a failure.

## 8. Analysis plan

### 8.1 Estimands and confirmatory hypotheses

The seed is the unit; windows, rules, transactions and bootstrap draws are never treated as replicates. For the further streams of §11.7, the stream is the unit (Amendment 10); their intervals can only limit a claim. Each estimand is the mean over seeds of a within-seed difference.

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

At the synthesis level, HR and H2 must each meet the claim rule of §8.4, and conditions 3 and 4 must hold for the pooled estimates and in every pooled scenario, or in all but one when k ≥ 4.

**Addition dominance** is claimed by the same rule with G_add and G_wd exchanged and Δ₂ < 0. The words "**most of the recovery**" need one thing more: the 95% interval of φ(G) − ½Δ_R lies above 0 for the leading group. At the synthesis level, this is the interval of §8.4. If H2 rejects but condition 1, 3 or 4 fails, the result is reported as "[group] receives more Shapley credit than [the other], but not robustly".

**H2m carries no dominance claim.** Withdrawing a rule cannot raise MCSC, except by ending a conflict, because the rows it gives back carry no symbolic decision. A negative H2m is therefore partly true by construction. It is reported as the explanation cost of withdrawal set against the gain from addition.

**Margins.** Both are judgements about the smallest difference worth acting on, made before any outcome.
- *±0.03 MCC.* At 10% attacks, for detectors with recall 0.80–0.95 and a false-positive rate of 0.5–2%, a loss of 0.03 MCC equals about 5 points of recall, or a rise of about 0.7 points in the false-positive rate. Missing a quarter of all attacks, the size of the constructed change in SC2 and SC4, costs about 0.14.
- *±0.05 MCSC* is five percentage points of class-balanced correct rule coverage, or ten points in one class alone.

Beside Δ₃, the gains of both maintained arms over F are always reported with their intervals. They show whether equivalence is trivial because maintenance itself is worth little.

**RQ4** is estimation-only. For each arm A and seed, it uses the per-window differences against F, ΔMCC_w and Δcoverage_w:
- their post-region means;
- the area between the per-window MCC trajectories of A and F, as the row-weighted sum of ΔMCC_w;
- the same area for coverage;
- a joint 95% bootstrap region over seeds.

No ratio of the two is reported, because coverage differences near zero make it unstable.

**RQ5 moderator** ("surrogate rules help only on valid-but-unfaithful rows"). Estimation-only:
- each rule's state is classified from window w − 1 evidence, and the rows that rule decides in window w are then scored, so the state is not selected on the outcome being scored;
- the estimand is the **net number of corrected decisions** per 1,000 rows decided by such rules: rows where the hybrid is right and N wrong, minus rows where N is right and the hybrid wrong. It is reported by true class, for rules that were valid but unfaithful in w − 1 and for rules in every other state. MCC is not used, because the rows of a valid benign rule are almost all of one class;
- a row belongs to the rule whose confidence decided it (§5.6). States without rows are reported as empty;
- reported with intervals, and by provenance (P1, P2).

*What is true by definition.* With a common τ and the score of §5.6, a rule changes a decision only where it disagrees with the detector. A rule can therefore improve a decision only on a row where it is unfaithful and right. *What is empirical* is whether rules that were valid but unfaithful in one window still do more good than harm in the next, how large the net effect is, and how often this state occurs.

### 8.2 Tests and multiplicity

- **Primary test.** A paired t-test on seed-level differences, with 95% t-intervals. Equivalence uses two one-sided tests (TOST); its p-value is the larger of the two. Beside the 95% interval, the interval that matches the test is reported. With α′ the Holm level at which the hypothesis was tested, or, for a hypothesis that Holm did not reach, the level at which it stopped, this is 1 − 2α′ for equivalence and 1 − α′ for a two-sided test (98% and 99% at α′ = 0.01).
- **Robustness.** A sign-flip randomisation test (100,000 flips, fixed RNG seed) and a 20%-trimmed mean, reported alongside.
- **Multiplicity:**
  - Holm at familywise α = 0.05, separately within Family A (five hypotheses, strictest level 0.01) and within Family B (two, strictest level 0.025), per scenario.
  - The two families are separate claims about different endpoints. For the seven hypothesis tests, the familywise error rate across both is at most 0.10.
  - The direction labels of H3 and H3m (below) are a second look at the same data, outside Holm. Counting them, the bounds are 0.06 for Family A, 0.075 for Family B and 0.135 for both. These larger figures are stated wherever results are reported.
  - *Family size is fixed* at five and two. A hypothesis that is not evaluable enters Holm with p = 1. A degenerate one enters with p = 0 if its rule rejects, and p = 1 otherwise.
  - No gatekeeping: every hypothesis is tested whatever the others show.
- **H3 and H3m each have four outcomes**, assigned in this order of precedence. "Family interval" means the 99% interval for H3 and the 97.5% interval for H3m, which match the strictest level of their family:
  1. *equivalent:* TOST rejects at its Holm level. A difference as large as the margin is then rejected at that level. If the family interval also excludes 0, the result reads "equivalent within the margin, with a small difference";
  2. *superior:* TOST does not reject, and the family interval lies above 0;
  3. *inferior:* the same, below 0;
  4. *inconclusive:* none of these.

  A superior or inferior result is a finding, not a failure of the test.
- **Seed-dependent equivalence.** *Equivalent* is reported as "equivalent on average, but seed-dependent" in either of two cases:
  - the same test on 20%-trimmed means does not reject;
  - at least one seed is an outlier: its difference is larger in absolute value than twice the margin, and lies more than four robust standard deviations (1.4826 × the median absolute deviation) from the median. The number of such seeds is reported.

  If there is no outlier, the result still says what the seeds cannot exclude. With n seeds and no outlier, up to 1 − 0.05^(1/n) of all seeds could behave differently: 7.2% at 40 seeds, 2.5% at 120 (one-sided 95% bound). A synthesis claim of equivalence names every scenario with this label.
- **Degenerate results.**
  - If every seed gives the same difference, there is no variance to test with. A two-sided test then rejects only if that constant is not 0, and TOST rejects only if it lies inside the margin. The result is labelled *degenerate* and is not pooled.
  - *Rule layer not exercised.* If, in more than half of the seeds, F decides fewer than 1% of the pre-region rows with rule authority, H1 and H5 are reported as "not evaluable: no effective initial rule layer". If M-drift built rules later, its post-region coverage and Δ₅ are reported as estimates without a test. HR, H2 and H2m are still tested, but their text says "over a detector with almost no initial rules" instead of "over frozen rules".
  - *Maintenance not exercised.* If, in more than half of the seeds, M-drift completes no transaction opened in the post region, HR, H2, H2m, H3 and H3m are reported as "not evaluable: the drift signal did not lead to maintenance". That is a finding about the signal, and it is reported as one. H5 is then reported as describing rules that were not maintained after the boundary. M-drift − M-reb is not evaluable either, and is not pooled.
  - A scenario labelled "not evaluable" gets no pattern of §8.7 for those hypotheses, and is not pooled for them.
  - *Precedence.* "Not evaluable" takes precedence over "degenerate". A degenerate result is classified from its constant value, treated as an interval of zero width. A scenario left out of a synthesis for either reason is named in it, with its value, and does not count toward the minimum of three.
- **Error rates across scenarios.** Holm works within a scenario. Over six confirmatory scenarios, the chance of at least one false claim could reach 0.81. This is stated beside every claim that rests on single scenarios. SC1 is exploratory: its tests are labelled so, and it cannot set a headline.
- **Adjustment over the whole study** (version 1.4). Holm is applied once more to all six confirmatory scenarios together: to the 30 tests of Family A, and to the 12 of Family B. The number of tests is fixed; a hypothesis that is not evaluable, or a scenario that is void or missing, enters with p = 1. Every scenario's report says which of its results also hold after this adjustment. Over these 42 tests, the chance of at least one false rejection is then at most 0.05 per family and 0.10 over both, whatever the dependence between the scenarios, provided that each single test keeps its level. For the equivalence tests §8.5 shows when it does not. Outside this adjustment are SC1, the tests on corrected data, and the labels *superior* and *inferior*, which come from an interval. It is a stricter reading beside the primary tests, which stay as they are, and it changes no outcome of §8.7. Naming the datasets on which an effect holds by Holm over all of them follows Dror et al. (*TACL* 5, 2017).

- **Always reported:** effect sizes and intervals for every estimand.

### 8.3 Secondary contrasts

Estimation-only, with intervals and no claims based on p-values:
- the same estimands on PR-AUC;
- the total post-region N − F;
- M-lag − M-drift, M-lf − M-drift and M-lf − M-per;
- **M-drift − M-reb** in post-region MCC, MCSC and coverage, with the churn and compatibility of both, per scenario and by the synthesis model of §8.4;
- N, F and M-drift against ARF (§4.1), on the seeds that ARF has;
- exact four-player Shapley values, with interactions, for MCC and MCSC. They are reported with the caveat that Shapley credit moves part of G_re's conditional effect to the groups it depends on;
- the single-group contrasts v({g}) − v(∅) for each group, and v({G_wd}) − v({G_add});
- full-context effects v(all) − v(all∖g);
- all factor contrasts (§6);
- the completed-transaction-matched sensitivity (§4);
- the corrected-data sensitivity (end of §11.5), whose tests are repeated but set no headline;
- the further streams (§11.7) and the other new attacks (§11.8);
- **rows unlike any training row** (version 1.4): all estimands on the stream rows that equal no training row in the features that do not measure time (names without "Duration", "IAT", "/s", "Active" and "Idle"). *Why:* of the rows before the boundary, and also of those after it, 53% to 93% equal some training row in this sense in the constructed streams, and 83% to 86% in SC5 and its samples ([`design-review.md`](design-review.md), Part 4). Such rows can be recognised instead of judged. The comparison shows whether a result rests on them. MCC depends on the share of attacks, and leaving out rows changes that share; so in this analysis each class is weighted to the share it has among all rows of the region. The shares of benign and of attack rows that remain are reported;
- MCC(M-per) − MCC(F), and the pre-to-post change of M-drift − F;
- F, M-drift and M-per with the threshold re-selected for each λ (§5.1).

### 8.4 Programme-level synthesis (D4)

**Model.** For each confirmatory estimand, a random-effects meta-analysis across the confirmatory scenarios. Each scenario contributes its seed-mean difference and standard error.
- REML for τ².
- The Hartung–Knapp–Sidik–Jonkman interval, with the scale factor q replaced by max(1, q), on t with k − 1 degrees of freedom.
- τ² and I² are always reported. A 95% prediction interval is reported only when k ≥ 4; it then uses t on k − 2 df, which is wide, and this is stated.

**Pooled scenarios:**
- **Primary synthesis:** SC2–SC7. SC5 has a pre and a post region of its own (§11.5).
- **Always shown beside it:** SC2–SC5, the primary synthesis of versions 1.0 and 1.1. If a claim rule is met with SC6 and SC7 but not without them, the text says so in the same sentence.
- **Minimum:** no synthesis is made from fewer than three evaluable scenarios.
- **Sensitivity syntheses:** adding SC1; leaving out each scenario in turn; putting the corrected data (end of §11.5) in the place of the original for SC2, SC3 and SC4; and entering SC5, SC6 and SC7 with the mean over their further streams (§11.7) and its standard error. In the last one, the standard error covers the draw of the traffic as well as the seeds. A scenario with too few further streams keeps its own stream there, and is named.

**Interpretation.** The CIC-IDS2017 scenarios share a network, a capture week and two attack families (§5.5). SC6 and SC7 repeat two of their designs on data by the same makers. The six pooled scenarios are therefore not six independent pieces of evidence. The random-effects estimate is therefore a summary across *these streams*, not an estimate for a population of environments. SC6 and SC7 show whether a result depends on one dataset. Only SC5 bears on natural traffic in another environment.

**Multiplicity.** Synthesis intervals are not adjusted across estimands. With three to six scenarios, adjusted intervals would be too wide to be of use. The consistency conditions below are the safeguard, and "not adjusted" is stated with every synthesis result.

**Claims of a consistent direction (H1, HR, H2, H5, H2m)** require all four of:
1. the HKSJ 95% interval excludes 0;
2. the point estimate has the same sign in every pooled scenario, or in all but one when k ≥ 4;
3. no pooled scenario has a 95% interval entirely of the opposite sign;
4. for a wider claim, the scenarios it speaks about support it by themselves:
   - *beyond CIC-IDS2017, for constructed streams:* the own Holm-adjusted tests of SC6 **and** SC7 reject in the same direction;
   - *for natural traffic or another environment:* SC5's own Holm-adjusted test rejects in the same direction;
   - *in both cases, since version 1.4,* the further streams of each of these scenarios confirm it: the 95% interval over the streams (§11.7) excludes 0 in the same direction. Both sides must make the same comparison (§8.2): H5 is confirmed only if maintenance was exercised in the scenario's own stream and in the further ones; HR, H2 and H2m are not if one side had an effective initial rule layer and the other had not. For SC5, the confirmation is one for other samples of the same weeks of APPRAISE, and is worded so.

   Without such a confirmation, the text reads "was shown on the one stream of SC*x*; the further streams did not confirm it", with their mean and interval. If that interval lies wholly on the other side of 0, this is stated beside the result of the scenario, and beside every headline whose synthesis pools the scenario; if the two sides make different comparisons, this is said with it. A scenario that only has the same sign is reported so, for example: "SC5 pointed the same way but did not establish it".

**Claims of equivalence (H3, H3m)** require all four of:
1. the HKSJ 90% interval lies within the margin;
2. every pooled scenario's point estimate lies within the margin, and its 90% interval within twice the margin;
3. no pooled scenario is classified *superior* or *inferior* under §8.2;
4. for a claim beyond CIC-IDS2017 on constructed streams, SC6 and SC7 are each classified *equivalent*; for natural traffic or another environment, SC5 is. A scenario supports such a claim only if maintenance gained something in it: the 95% interval of MCC(M-drift) − MCC(F) or of MCC(M-per) − MCC(F) lies above 0 (for H3m, the same with MCSC). Since version 1.4, its further streams must confirm the equivalence as well: the 90% interval over the streams (§11.7) lies within the margin, and maintenance gained something in them too, by the same condition with intervals over the streams. If the means of all streams are equal, nothing is confirmed. An equivalence without a gain is called *trivial: maintenance showed no measurable gain there*, and is named as such beside the synthesis.

The claim reads "on average across these streams", and scenarios that are not *equivalent* on their own are named.

**Otherwise** results are reported per scenario, as "heterogeneous or inconclusive". A synthesis that misses its rule is never read as evidence of no effect. Per-scenario results always come first.

### 8.5 Seed count: blinded sample-size re-estimation

No pilot data are used for the seed count. The early check of §10.1 returns only go or no-go. The seed count is set by a blinded re-estimation, pre-registered here:
1. Run seeds n₀ = 40 of each scenario's block, all arms.
2. Automated evaluator code computes, per scenario, the second moment of the H3 differences about zero: s²_b = Σd²/(n₀ − 1).
   - It is never smaller than the *sample* variance of the same differences. It can still fall below the true variance by chance, so it is cautious but not guaranteed to be conservative.
   - The idea follows blinded re-estimation with a one-sample variance (Kieser & Friede 2003). It is not their estimator, since it is applied to paired differences and the code must know which arm is which. What is blinded is every person and every other program.
   - If some of the first 40 seeds failed, the formula uses the number that remain.
   - The code outputs only n_final and the underpowered flag of step 4: no mean, no SD and no test result.
   - Nobody views the differences.
3. n_final is the smallest multiple of 10 that gives 0.80 TOST power at a true mean of 0, margin 0.03, α = 0.01 (the strictest Holm level in Family A) and SD = s_b. It is bounded to [40, n_max], with n_max = 120 unless Stage 4 lowers it (§10).
4. Seeds are run up to n_final in that scenario's block. If even n_max does not reach 0.80, H3 for that scenario is declared underpowered *before unblinding*, and its result is reported with that label.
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

For normally distributed differences, the highest error rate is 0.013, slightly above nominal. A larger check by a reviewing agent (200,000 repetitions per cell) gave 0.010 to 0.012.

**A known weakness.** If a few seeds carry the whole difference, the error rate is much higher. At a true mean difference of 0.03, the reviewer found 0.16 when 5% of seeds carry it, 0.09 at 10%, 0.03 at 20%, and the nominal 0.01 at 50%. This can happen if the drift monitor fires in only some seeds. The label "seed-dependent" (§8.2) is only a partial safeguard. It can flag a result if at least one such seed was run. If none was run, nothing in the data can reveal it. Of the false equivalences, about 80% at 5% carrying seeds, and about 16% at 10%, are of this kind. The bound on unseen seeds (§8.2) is therefore stated with every equivalence.

In a reviewing agent's simulation (6,000 repetitions per cell), the label caught 18–20% of the false equivalences at 5% carrying seeds, 83–84% at 10% and all at 20%. It also marked 2–18% of the sound ones. The Stage 3 simulation must include such mixtures and repeat these figures.

### 8.6 Missing and failed runs

- Every run is retained. A failed seed is never replaced or redrawn.
- A seed is excluded from the confirmatory contrasts if any arm they need has failed: N, F, M-drift, M-per or a knockout. A failure in another arm, or of ARF, removes the seed only from the contrasts of that arm or of ARF. Every exclusion is reported.
- If more than 10% of a scenario's n_final seeds are excluded from the confirmatory contrasts, its confirmatory tests are void. It is then reported descriptively and excluded from the synthesis.

### 8.7 Outcome-to-claim map (pre-registered)

This map fixes, before any outcome exists, what the manuscript says for each pattern of results (Amendment 2, S7). It applies at the synthesis level when the §8.4 criteria are met, and per scenario otherwise. RQ1 and RQ2 lead in every pattern.

**How it is applied:**
1. Every scenario is classified first. "Positive", "negative" and "not shown" refer to the Holm-adjusted test. Hypotheses that are "not evaluable" (§8.2) get no pattern.
2. The pattern of the synthesis is set by the claim rules of §8.4, not by the scenario letters. H1 and HR must each meet a claim rule in one direction. Then:
   - H1 positive and HR positive: pattern B if H5 meets the rule negatively, otherwise A. If H5 meets it positively, A carries its second sentence. If H5 meets neither, A says instead that "whether the hybrid beats the detector alone is heterogeneous or inconclusive", with the interval;
   - H1 positive and HR negative: pattern E;
   - H1 negative: pattern C, with the sentence for HR.

   "Not shown" is never a synthesis result. Pattern D, and pattern C with H1 not shown, therefore exist only for single scenarios. If H1 or HR misses its rule, the synthesis reads "heterogeneous or inconclusive".
3. The scenario letters are always listed beside the synthesis. "Scenarios disagree" means that H1 or HR misses its rule in §8.4.
4. If H1 or HR is not evaluable in a scenario, no core pattern is assigned to it. Its evaluable results are reported singly, with the reason.

**Core pattern (H1, HR and H5)**

| Pattern | Result | Headline |
|---|---|---|
| **A** | H1 positive, HR positive, H5 not negative | "A rule layer sharing authority with an adaptive detector goes stale at a measurable cost. Maintaining the rules improves detection over frozen rules after the shift, and keeps a rule-based account for a stated share of decisions." Then, if H5 is positive: "The maintained hybrid also detects better than the detector alone." If H5 is not shown: "No detection loss against the detector alone was shown", with the interval in the same sentence |
| **B** | H1 positive, HR positive, H5 negative | "Stale rule authority costs detection. Maintenance reduces the cost of rule authority but does not remove it, and RQ4 quantifies the trade it buys." This is the cautionary result; it is reported as the finding, not hidden |
| **C** | H1 not shown or negative | "Under these drifts, rule-layer staleness did not measurably cost detection beyond the cost of fusion itself." If H1 is negative: "rule authority cost less after the shift than before it". Then one sentence for HR. Positive: "Maintenance nevertheless improved on frozen rules." Not shown: "Maintenance made no measurable difference." Negative: "Maintenance made detection worse." |
| **D** | H1 positive, HR not shown | "Stale rule authority costs detection, and this maintenance did not measurably improve on frozen rules." |
| **E** | H1 positive, HR negative | "Stale rule authority costs detection, and maintaining the rules made detection worse." RQ2 then estimates how the harm divides among the operator groups |

In patterns C, D and E, the H5 result is reported beside the headline.

**Overlays**

| Overlay | Wording |
|---|---|
| **RQ2**, withdrawal dominance with the "most" condition (§8.1) | "Most of the improvement over frozen rules comes from withdrawing rules that failed validation, which hands their rows back to the adaptive detector, and more than from learning new rules." |
| **RQ2**, withdrawal dominance only | "Withdrawing rules that failed validation contributed the largest share of the improvement over frozen rules." |
| **RQ2**, addition dominance | The same two wordings, for adding and refining rules. This agrees with most prior ablations; the evidence is mixed (Amendment 4) |
| **RQ2**, H2 rejects but dominance fails | "[Group] receives more Shapley credit than [the other], but not robustly." |
| **RQ2**, H2 does not reject | Attribution is reported as estimated. No dominance wording |
| **H2m** | "In terms of class-balanced correct rule coverage, addition contributed more than withdrawal, partly by construction"; or "withdrawal contributed more than addition"; or "no difference shown" |
| **RQ3**, equivalent | "Timing rule maintenance by the supervised drift signal gave no benefit as large as 0.03 MCC over a fixed schedule, in line with much of the model-retraining literature." If the 95% intervals of M-drift − F and M-per − F both include 0 or lie below it, add: "in streams where maintenance itself showed no measurable gain", and name any arm whose interval lies wholly below 0 as one that made it worse. If seed-dependent (§8.2), say so |
| **RQ3**, equivalent with a small difference | The same, and: "A small difference in favour of [arm] was detected, below the margin" |
| **RQ3**, superior | "Maintenance timed with detector updates by the supervised signal outperformed a fixed schedule." No attribution to drift detection as such |
| **RQ3**, inferior | "A fixed schedule outperformed signal-timed maintenance." |
| **RQ3**, inconclusive | "The study could not distinguish the two within ±0.03 MCC." |
| **H3m** | The four wordings of RQ3, for class-balanced correct rule coverage and ±0.05. If H3 and H3m differ, both are given in one sentence |
| **M-reb** (estimation only; not adjusted, and outside the error rates of §8.2, which is said in the same sentence) | A direction is stated only for the synthesis, and only if conditions 1–3 of §8.4 for a consistent direction hold. Positive: "Maintaining single rules detected better than rebuilding the rule layer." Negative: "Rebuilding the whole rule layer detected better than maintaining single rules." Otherwise, or with fewer than three evaluable scenarios: "The study did not distinguish the two", with the interval. In the last two cases, maintenance rule by rule is not recommended for its detection. The same sentence gives the differences in MCSC, coverage and churn, and the share of post-region rows on which M-reb's layer was empty. Per scenario, only the estimate and its interval are given |
| **ARF** (estimation only, 10 seeds) | Per scenario, for N and for M-drift, post region. Interval above 0: "detected better than an adaptive random forest with default settings". Below 0: "detected worse than an adaptive random forest with default settings", stated among the main results, not only in an appendix. Otherwise: "no difference was established", with the interval |

**Scope qualifiers:**
- If scenarios disagree, in the sense of point 3 above, there is no general headline. Each scenario's pattern is reported, and the heterogeneity is the result.
- Every headline names its data:
  - A synthesis claim reads "on average across the pooled streams", and lists them by dataset.
  - "On constructed CIC-IDS2017 streams" is used only if the synthesis of SC2–SC5 also meets the rule, or for single scenarios.
  - Wider wording needs condition 4 of §8.4 for *every* claim in the sentence; otherwise the narrowest scope applies to all of it. With SC6 and SC7 it may say "on constructed streams from CIC-IDS2017 and CSE-CIC-IDS2018"; with SC5 it may add "in the natural traffic of APPRAISE", confirmed on other samples of the same weeks. It also says that each scenario on CIC-IDS2017 is one stream.
  - For a dominance claim (§8.1), conditions 3 and 4 of that rule must also hold in each scenario that condition 4 of §8.4 names. The further streams must confirm HR and H2 there.
- Retained rules that are the same in F and in a maintained arm contribute nothing to the difference between them, by construction, apart from refreshed confidence. This is never reported as a finding.
- Every headline carries the scope of Amendment 2: delayed complete labels, non-adversarial drift, binary flow detection, and transparency as rule coverage.

## 9. Information timing and integrity (D5, D7)

**Information timing:**
- No detector, scheduler, updater, operator or threshold uses the boundary, future labels or future rows.
- Preprocessing, detector training, R0 and thresholds use training and development data only.
- Phase A is fixed before Phase B begins, and Phase B is read-only.

**Blinding:**
- No outcome is computed or viewed until the design is frozen and the analysis code is frozen.
- Experiment outcomes stay sealed until the verification step has passed. There are three exceptions: the n_final computation (§8.5) and the verdict of the early check (§10.1), both automated; and, after a no-go only, the values of the early check.

**Analysis code** is frozen before the experiments. It is first tested on synthetic streams, including a null construction in which every arm is a copy of one arm, and a planted-effect construction.

**Errors found after the freeze** (version 1.4) are corrected in the open:
- A dated entry in the decision log says what was wrong, which runs it touches, and whether any outcome had been read. The corrected program is frozen again under a new tag.
- If the part of the program that makes the runs is changed, all runs are repeated with the same seeds. If only the part that reads finished runs is changed, the runs stand. The program proves which case it is: every run carries a fingerprint of the part that made it.
- The runs are verified again before the corrected program reads them. A report that an earlier version had written is kept and published beside the new one.
- An error is corrected whatever it does to the results. Nothing else may be changed in this way.

**Reporting.** Figures and reports are generated from the recorded evidence only. Null, inferior and heterogeneous results are reported with equal prominence.

## 10. Stages

The project runs in stages, one after another. [`status.md`](status.md) shows which steps are done.

| Stage | Content | Complete when |
|---|---|---|
| 2. Design | This protocol completed (§14); scenario specifications SC1–SC7; freeze | The protocol and scenario specifications are complete and frozen with a recorded hash. There is no independent review, and this is stated wherever the design is described |
| 3. Implementation | The harness: Phase A and B, group flags, the common evidence rule, M-per, M-lag, M-lf and M-reb, P2, B2, ARF, the streams and the verdict code of the early check, analysis code, blinded re-estimation | The synthetic tests pass. They show Phase-A/B isolation, that all-off equals F and all-on equals M-drift, the coalition identities, that publishing any unmapped effect fails, the null and planted-effect analysis tests, and the simulated operating characteristics of the re-estimation |
| 4. Compute planning and early check | Compute budget from synthetic timing only, recorded as a plan; then the early check of §10.1 | The plan was recorded before the check was run, and the verdict is recorded. If the plan is infeasible, reduce in this order: (1) λ = 0.7 and 0.9 on the first 10 seeds only; (2) M-lag, then M-lf, on the first 10 seeds only; (3) n_max of §8.5, never below 40, fixed before Stage 5. No D2 factor may be dropped, and neither may M-reb, ARF, the corrected data, the further streams or the other new attacks: the last three can take a claim away |
| 5. Experiments | The first 40 seeds of each scenario's block, for every arm (ARF: the first 10); the corrected-data runs (end of §11.5), the further streams (§11.7) and the other new attacks (§11.8); blinded re-estimation; remaining seeds; everything recorded | All runs recorded, failures included |
| 6. Verification | Integrity, isolation and completeness checked before any outcome is read | A verification record |
| 7. Analysis and write-up | Exactly as §8 | The manuscript |

### 10.1 The early check

**Question.** Can stale rules change detection by an amount that matters, in streams of this kind? The attacks are easy to recognise (§11.6). If the detector and the frozen rules both stay near-perfect after the change, the full study would find nothing to explain. It is better to learn this before thousands of runs than after.

**When.** In Stage 4, after all code, the analysis code included, is frozen, and before any run on SC1–SC7. It is run once.

**Data.** Two streams from CIC-IDS2017 rows that SC1–SC4 do not use, built as in §11.1:

| ID | Built like | Benign source | Change at row 40,000 | Seeds |
|---|---|---|---|---|
| EC1 | SC1 | Monday, rows left over (164,609 without HTTPS, 113,514 with; 162,000 and 18,000 needed) | HTTPS becomes 25% of benign traffic at once | 8000–8039 |
| EC2 | SC4 | Wednesday, rows left over (199,437; 180,000 needed) | FTP-Patator becomes 25% of attacks (3,915 rows left over; 2,000 needed) | 9000–9039 |

Each pool keeps its name and its hash order; rows used by SC1–SC4 are skipped. The leftover Hulk rows, in hash order, are numbered again from 0; even numbers go to EC1, odd ones to EC2. The leftover DDoS rows are treated the same way. Within each stream, rows go first to training, then to development, then to the stream.

**What is run.** The detector with its adaptation, and arms N and F only, in the primary configuration. No maintained arm is run, so the check says nothing about recovery, timing or operator groups.

**Verdict,** computed by code. For each stream, Δ₁ of §8.1 with its 95% t-interval over the 40 seeds. A stream is *without visible effect* if:
- that interval lies wholly between −0.03 and +0.03; or
- the rule layer is not exercised, by the rule of §8.2.

**No-go** if both streams are without visible effect; otherwise **go**. The direction plays no part: a large effect against the expectation is also a go.

**What follows.**
- *Go:* the code gives out this one word. All values stay sealed until Stage 6 has passed. Nothing in the design changes.
- *No-go:* Stage 5 does not start. The values of the check are opened and recorded in the decision log. The owner then decides: run the study as it is and expect a null result, or amend the design. Such an amendment may only change or add scenarios. Hypotheses, estimands, margins, tests, claim rules, λ, the gate and the detector stay as they are. A scenario added or changed then is exploratory: it is reported in full, but not in the primary synthesis. Every report states that the amendment was made with knowledge of these values.

**Integrity and failures.** The code checks completeness and the isolation of Phase A before it computes a verdict. Until then it reports only run status and error messages, never a score, a rule count or an update count. If a run fails for a technical reason, the fault is fixed and logged, and all seeds of both streams are run again. Once a verdict is given, the check is not repeated. If more than 10% of a stream's seeds still fail, there is no verdict, and the owner decides without seeing any value. The outputs are stored sealed, and their hash is recorded with the verdict.

**Limits.**
- *Neither verdict is a proof.* Go says that an effect of 0.03 was not ruled out in at least one stream. If the true effect is 0 in both, the check says no-go in about 98% of cases at a seed-to-seed SD of 0.04, 84% at 0.05 and 55% at 0.06. A no-go can be wrong if few seeds carry the effect: in about 2% of cases if 5% of seeds carry a mean effect of 0.03 in both streams. (Simulation of 24 December 2026, 40,000 repetitions, no real data. Stage 3 repeats it.) With 10 seeds instead of 40, these figures would be 5%, 1%, 0% and 36%, which is why 40 are used.
- *It is close to the study's own data.* Both streams use the main attack families of SC1–SC4. EC1 shares its benign day and its change with SC1. EC2 shares its benign day with SC2 and its new attack family with SC4. No row is shared. That is why only the verdict leaves the code.
- *It is reported either way,* with its values, beside the main results, and it is never pooled with them.

## 11. Scenarios (D3)

| ID | Mechanism label (Amendment 2) | Role |
|---|---|---|
| SC1 | Sudden covariate shift of the benign source | Hypothesis-generating: reported in full, pooled only in sensitivity analyses |
| SC2 | Class-conditional shift of one attack family (DoS GoldenEye) | Confirmatory |
| SC3 | Gradual covariate shift of the benign source; post region from the start of the ramp | Confirmatory |
| SC4 | Introduction of an unseen attack family (FTP-Patator) | Confirmatory |
| SC5 | Natural drift, mechanism not asserted: APPRAISE, in natural time order | Confirmatory; the only natural stream |
| SC6 | As SC3, on CSE-CIC-IDS2018: gradual covariate shift of the benign source | Confirmatory; repeats SC3 on a second dataset |
| SC7 | As SC4, on CSE-CIC-IDS2018: introduction of an unseen attack family (SSH-BruteForce) | Confirmatory; repeats SC4 on a second dataset |

### 11.1 SC1–SC4: common construction

**These are constructed streams.** Rows are real CIC-IDS2017 flows, but their order is built. The files used here carry no timestamps, and a constructed order makes the designed change the only systematic one. The price is that bursts and natural slow changes are absent. Only SC5 has natural order.

**Source.** The eight CSV files of the `MachineLearningCVE` release, fixed by SHA-256 when the scenarios are built. In order:
1. remove rows with a non-finite value or a negative flow duration;
2. compare rows on all feature columns except `Destination Port`. Keep the first of identical rows, taking the files in this order: Monday, Tuesday, Wednesday, Thursday morning, Thursday afternoon, Friday morning, Friday afternoon PortScan, Friday afternoon DDoS; and remove every row whose feature values occur under both a benign and an attack label;
3. remove attack rows whose `Total Length of Fwd Packets` is 0. The attacker sent no payload in them. The authors of the corrected dataset (Liu et al., CNS 2022) label such flows "attempted", not attack. They are dropped, not relabelled;
4. for the service split, remove benign rows whose feature values occur, among the rows left by step 1, both with and without port 443.

Feature values are compared as the exact text in the file, joined by commas.

**Partitions.** Every scenario has 200,000 rows and exactly 10% attacks in each partition:

| Partition | Rows | Attacks |
|---|---|---|
| Training | 60,000 | 6,000 |
| Development | 20,000 | 2,000 |
| Stream, pre region (rows 0–39,999) | 40,000 | 4,000 |
| Stream, post region (rows 40,000–119,999) | 80,000 | 8,000 |

**Order.** The stream is filled in blocks of 2,000 rows, each with exactly 200 attacks and the family and service shares given below. Positions within a block are a random permutation, fixed per scenario: NumPy's PCG64 generator, seeded with the first 64 bits (read big-endian) of the SHA-256 of `"v2:<scenario>:order"`. Training and development rows are ordered in the same way. Prevalence is therefore near-constant in every window.

**Exact strings.** "Feature values" always means all feature columns except `Destination Port`, in file order. The pool names are `benign-nohttps-monday`, `benign-nohttps-tuesday`, `benign-https-monday`, `benign-https-tuesday`, `benign-all-wednesday`, `benign-all-thursday-friday-mornings`, `dos-hulk`, `ddos`, `goldeneye-answered`, `goldeneye-unanswered` and `ftp-patator`. `<scenario>` is `SC1` to `SC7`, or `EC1` or `EC2` for the early check (§10.1), or the name of a further stream (§11.7). The pools of SC6 and SC7 are named in §11.6, those of version 1.4 in §§11.7 and 11.8.

**Exact order within a block.** Before the permutation, a block lists its attack rows and then its benign rows, each by pool in the order just given, and within a pool in hash order. One generator, `numpy.random.Generator(numpy.random.PCG64(seed))`, serves a scenario. It draws `permutation(2000)` once per block: training blocks first, then development, then the stream. Position j of the block receives row `perm[j]`.

**Selection.** Each source pool is sorted by the SHA-256 (hexadecimal) of `<pool name>|<feature values joined by commas>` in UTF-8, and rows are taken from the top without replacement, first for training, then development, then the stream from its start. Row i (from 0) of the sorted Hulk pool, and of the sorted DDoS pool, goes to scenario SC(1 + i mod 4). No row appears twice, within or across scenarios.

The resulting lists of source rows are stored and hashed when they are built.

**Why the post region has 80,000 rows.** At a latency of 5,000, a rule built and validated only on post-boundary rows can be published 30,000 rows after the boundary at the earliest, and an old rule can be withdrawn on such evidence after 15,000. At least 50,000 rows then remain to show the effect. The last M-per transaction completes by row 120,000, the end of the stream, at every latency and horizon level of §6.

### 11.2 SC1–SC4: the designed changes

| ID | Benign source | Attacks before the boundary | What changes at row 40,000 |
|---|---|---|---|
| SC1 | Monday | DoS Hulk 50%, DDoS 50% | Benign flows to port 443 (HTTPS), absent from training, development and the pre region, become 25% of benign traffic at once |
| SC2 | Wednesday | DoS Hulk 37.5%, DDoS 37.5%, *fully answered* DoS GoldenEye 25% | The GoldenEye flows become *not fully answered*: the family is split by what the server sent back. Fully answered means `Total Length of Bwd Packets` of at least 11,632 bytes, the size of the full page; not fully answered means less |
| SC3 | Tuesday | DoS Hulk 50%, DDoS 50% | As SC1, but the HTTPS share rises evenly from 0 to 25% over 30,000 rows (rows 40,000–69,999) and then stays. Block k = 1 … 15 of the ramp holds 15(2k − 1) HTTPS rows |
| SC4 | Thursday morning and Friday morning, pooled | DoS Hulk 50%, DDoS 50% | FTP-Patator, absent before, becomes 25% of attacks; Hulk and DDoS fall to 37.5% each |

In SC2 and SC4 the benign mix is drawn from the pool as it is, without a service split.

**Supply after cleaning** (counted 22 December 2026):

| Pool | Available | Most needed |
|---|---|---|
| Benign without HTTPS: Monday; Tuesday | 326,609; 287,981 | 162,000; about 165,000 |
| Benign HTTPS: Monday; Tuesday | 131,514; 91,389 | 18,000; about 15,000 |
| Benign, all services: Wednesday; Thursday and Friday mornings | 379,437; 298,243 (140,865 + 157,378) | 180,000 each |
| DoS Hulk; DDoS | 164,845; 128,011 | 36,500 each over SC1–SC4 |
| GoldenEye, fully answered; not | 5,129; 2,585 | 3,000; 2,000 |
| FTP-Patator | 5,915 | 2,000 |

**Why these choices.** They rest on row counts and feature distributions only. No detector was trained.
- *HTTPS, not another day.* Changing only the day hardly changes benign traffic: the median Kolmogorov–Smirnov distance over the features was 0.03 to 0.07 in samples. Adding HTTPS at its natural share (29% on Monday, 24% on Tuesday) gives 0.14 and 0.12.
- *GoldenEye by the server's answer, not by duration.* Version 1.0 split the family into short and long flows. A quarter of its flows (2,572 of 10,286) carry no attacker payload. Without them, the short and long halves hardly differ: the median distance falls from 0.40 to 0.09, both computed the same way. So most of that shift was an artefact. The answer sizes form two separate groups instead: 5,129 flows with the full page, and 2,585 with 4,154 bytes or less. Their median distance is 0.41, and 33 of the 58 varying features differ by at least 0.3. This is still a constructed shift. It resembles an attack that starts to overload its target.
- *Two mornings for SC4.* Version 1.0 used all of Thursday. Its afternoon holds a port scan that the dataset labels benign (Lanvin et al. 2023; Liu et al. 2022, who place its rounds after 14:00 local time). Thursday morning alone has 140,865 usable benign rows, too few. Friday morning has 157,378, no scenario used it, and no unlabelled scan is reported there. A check agrees: benign flows to unusual ports below 1024 number 790, over 133 ports, on Thursday afternoon, against 4 and 2 in the two mornings.
- *DoS Hulk stays.* Its tool was set up wrongly: it closed connections instead of keeping them open (Engelen et al. 2021). Only Hulk and DDoS have the 10,000 rows per scenario that a main attack family needs, so it cannot be replaced. Liu et al. also keep the label, because the traffic is anomalous. In this study "DoS Hulk" means the recorded flood of web requests, not a working Hulk attack.
- *FTP-Patator, not Bot.* Bot has 920 usable rows and PortScan 733; 2,000 are needed. (Up to version 1.3 this line gave 1,412 and 1,850, counted before the payload rule of version 1.1.) FTP-Patator is the largest remaining family, and it is a password-guessing attack, unlike the two flooding attacks in training.

**Limits stated in advance:**
- *No recurring drift.* No scenario returns to an earlier state, so G_re can act mainly on rules withdrawn by a borderline failure. A small reactivation effect here says nothing about recurring drift.
- *Where staleness can show.* In SC1 and SC3 the new traffic is benign. It can make attack rules wrong and any rule unfaithful, but it cannot lower the precision of a benign rule.
- *Few rules may carry most coverage.* One large benign rule can cover most of the stream. Withdrawing it then removes most coverage in one step, so coverage and MCSC may be close to all-or-nothing within a seed. Seed-level distributions are shown, not only means.
- *Label errors* are known in CIC-IDS2017. The rules above remove the ones that matter most here, and the analysis below tests what is left.
- *The payload rule has a side effect.* No attack row has zero forward payload, so a rule that calls such flows benign is always right in SC1–SC4. It is reported if it appears.
- *Removing duplicates* removes most PortScan rows and many Hulk rows. The streams do not reproduce the dataset's traffic volumes.

### 11.3 SC5: selection criteria

These criteria were fixed by commit `6660867`, before any candidate was assessed against them, and have not been changed since. *Declared:* an archived assessment of 19 December 2026 had selected UGR'16, so its author, Claude, knew that result when writing them. No independent person has checked that they do not favour it.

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

### 11.4 SC5: assessment and selection (22 December 2026)

**Selected: APPRAISE** (Komisarek et al., *Modern NetFlow network dataset with labeled attacks and detection methods*, ARES 2023, doi:10.1145/3600160.3605094). It holds NetFlow records from the network of the BTC complex in Ljubljana, 18 January to 12 April 2023.

| Candidate | Provenance | Verdict | Deciding facts |
|---|---|---|---|
| **APPRAISE** | Production network; attacks staged on it | **Eligible, one condition** | CC BY 4.0. 15.1 million flows with start and end times. Attacks on every recorded day from 17 February to 4 April, near 9% of flows outside bursts. *Condition:* the authors' labelling description has not been read (criterion 4) |
| LUFlow | University honeypots, and the laboratory's own services | Eligible on published facts; ranked second | "Benign" is all traffic to the laboratory's services, and "malicious" is honeypot traffic, so the label largely says which machine was contacted. Class counts per day are not published |
| CSE-CIC-IDS2018 | Testbed by the makers of CIC-IDS2017 | Eligible in its corrected version; ranked last | One or two attack families per scheduled day; attack share per day from 0.03% to 57% |
| UGR'16 | Internet provider | Not eligible | Criterion 1: no terms of use are stated for the flows. Also: the authors' group later reported unlabelled attacks in the "background" class |
| LITNET-2020 | Academic network | Not eligible | Criterion 5: six of the attack files each cover one clock hour, on scattered dates. Labels are rules on the same fields a detector would use |
| Kyoto 2006+ | Honeypots and one server | Not eligible | Criterion 1: no terms of use found. About 80% attacks |
| UNSW-NB15 | Testbed of another institution | Not eligible | Criterion 5, read for every candidate as at least 7 days *with recorded traffic*: two capture sessions about 26 days apart |

About twenty further datasets were screened from published descriptions, and none clearly passed every criterion. The reasons are in [`design-review.md`](design-review.md). Facts about datasets other than APPRAISE come from published sources, some of them secondhand; their files were not opened. For APPRAISE, the file itself was profiled. No detector was trained.

**On the labels.** In the file, every attack flow comes from one of five source addresses, and those addresses have no benign flow in either direction. The label therefore equals "sent by an attack machine". That is a clear and checkable rule, but it was inferred from the data. **Before any SC5 run in Stage 5, a person must read the labelling section of the paper**, which is free to read but sits behind a robot check. *Done on 23 December 2026:* the owner read it and found no contradiction (decision log). SC5 is no longer conditional.

### 11.5 SC5: specification

- **Source.** `APPRAISE_NETFLOW.csv` from Kaggle (`ittibydgoszcz/appraise-h2020-real-labelled-netflow-dataset`, version 1); SHA-256 of the archive `21084473373061bf7430e098cd77d044eece837725e9571b97b3ef8630199343`.
- **Cleaning.** Exact repeats are removed: records that agree in every field except `FLOW_ID` and `TOTAL_FLOWS_EXP`. No such pair disagrees on the label. On about a dozen days, most records had been exported twice, which would look like a doubling of traffic.
- **Sampling: 500 flows per hour.** Within each clock hour (UTC, by flow end), the 500 records with the smallest hash are kept. The hash is BLAKE2b with an 8-byte digest, read big-endian, of the fields in file order, as text, joined by commas, in UTF-8. `FLOW_ID`, `TOTAL_FLOWS_EXP` and the two label columns are left out, so the label cannot influence the sample. The mix within an hour stays natural, and **rows become clock time: 500 rows are one recorded hour**. Without this, a weekly scan of about 250,000 flows would fill a quarter of the stream in a few hours.
- **Order.** By flow end, when a record becomes available; ties by position in the file.

| Partition | Dates (2023, UTC) | Rows | Attacks |
|---|---|---|---|
| Training | 4–10 February | 75,500 | 4,239 (5.6%) |
| Development | 17–21 February | 56,500 | 5,137 (9.1%) |
| Stream, pre region | 22 February to 1 March, 12:00 | 90,000 | reconnaissance only |
| Stream, post region | 1 March, 12:00, to 3 April | 353,500 | reconnaissance, then also DDoS (from row 90,264) and password guessing (from row 211,508) |

The whole stream has 443,500 rows and 46,533 attacks (10.5%): 40,165 reconnaissance, 6,245 DDoS and 123 password guessing.

- **Boundary.** The start of the first hour with an attack type not seen before. It is a fact of the dataset, known only to the evaluator. *Pre* and *post* are therefore comparable with SC4.
- **Time units.** Latency levels of 5,000, 0 and 10,000 rows are 10, 0 and 20 recorded hours; a window of 5,000 rows is 10 hours. Recording stopped from 10 to 17 February, between training and development, and for four days from 11 March, in the post region. Rows run on across the gap.
- **Features (16).** Packets in and out; bytes in and out; duration; mean bytes per packet in and out (0 without packets); five TCP flag bits (FIN, SYN, RST, PSH, ACK); and four protocol indicators (TCP, UDP, ICMP, other). Addresses, ports, application names, `TOTAL_FLOWS_EXP`, `FLOW_ID` and times are not used. The transform and scaling are those of §5.1.
- **Budget.** The cap is 12, a somewhat lower density per row than in SC1–SC4 (equal density would be about 15).

**Limits stated in advance:**
- *The attacks are staged.* Benign traffic and its changes are natural, but attack types and dates were chosen by the dataset's makers. All attacks come from five machines.
- *Drift may be mild.* Reconnaissance stays the main attack throughout. DDoS fills about one day and password guessing is rare. SC5 may show no cost of staleness, and that would be reported as found.
- *Prevalence is not constant.* It is near 9% in most windows and reaches 83% in one. No claim is made about prevalence change (Amendment 2, S1).
- *Measured on 23 December 2026:* benign traffic hardly changes over the weeks (mean Kolmogorov–Smirnov distance 0.02 to 0.03, the level of noise), and the DDoS wave ends before one maintenance transaction can finish ([`design-review.md`](design-review.md), Part 3). SC5 can show whether maintenance does harm in calm traffic. It is unlikely to show a benefit.
- *A special network.* It carries much building-control traffic. SC5 is one more environment, not a sample of environments.

**Planned sensitivity analysis on corrected data.** SC1–SC4 are built again, by the same recipe, from the improved CIC-IDS2017 of Liu et al. (CNS 2022, doi:10.1109/CNS56114.2022.9947235), which re-extracts the flows and corrects the labels.
- *Data:* flows marked "attempted" are dropped. The dataset's version and hash, its feature list, its own full-page size for SC2 and its supply counts are recorded before any run. A scenario whose supply is too small is reported as not built. Partitions are not shrunk.
- *Arms:* N, F, M-drift, M-per and all knockouts, 18 arms, in the primary configuration, on the first 40 seeds of each block. Up to version 1.3, it was N, F, M-drift and M-per on 10 seeds. That could not answer the known criticism of this dataset's labels: H2 could not be estimated, and no test was possible.
- *Reading:* all seven hypotheses are estimated and tested as in §8.2. The estimates stand beside those of the same seeds on the original data. The outcomes of the tests stand beside those of the same tests on the first 40 seeds of the original data: a scenario may have up to 120, and a difference that comes from the number of seeds says nothing about the labels. A different sign or outcome is stated beside the primary result. The synthesis is repeated with SC2, SC3 and SC4 on the corrected data (§8.4); a different answer of any claim rule, the one on dominance included, is stated. None of this replaces a primary result or sets a headline.

### 11.6 SC6 and SC7: two designs repeated on CSE-CIC-IDS2018

**Purpose.** SC1–SC4 share one dataset. These two scenarios show whether the results of SC3 and SC4 hold on a second network. They are constructed streams, not natural drift.

**How they were chosen.** The recipe and a pass mark were committed before the measurement (decision log, 24 December 2026). Both scenarios passed. The idea came after LUFlow and CSE-CIC-IDS2018 had failed the rule for a second stream in natural order. No detector had been trained.

**Source.** `CSECICIDS2018_improved.zip` (Liu et al., CNS 2022), SHA-256 `7f7b6f8065a88527bcb6e1579f088e1d0480a49903c5fd7e4e907ab238344f6e`: ten recorded days, 14 February to 2 March 2018.

**Construction.** As in §11.1: the same steps, partitions, attack share, blocks, permutation and selection by hash. What differs:
- *"Attempted" flows* are removed first.
- *Feature values* are the 76 feature columns that correspond to those of the original CIC-IDS2017 files. `Dst Port`, `Protocol`, `ICMP Code`, `ICMP Type`, `Total TCP Flow Time`, `Fwd RST Flags` and `Bwd RST Flags` are left out. The detector uses the 68 of §5.1.
- *Order of the files* for removing repeats: by date.
- *Service split:* by `Dst Port` 443.
- *Pools:* `benign-nohttps-thu22`, `benign-https-thu22`, `benign-all-fri23`, `hulk-2018`, `loic-http-2018` and `ssh-2018`, in this order within a block. Row i (from 0) of the sorted Hulk pool, and of the sorted LOIC-HTTP pool, goes to SC6 if i is even and to SC7 if i is odd.

| ID | Benign source | Attacks before the boundary | What changes at row 40,000 |
|---|---|---|---|
| SC6 | Thursday 22 February 2018, without port 443 | DoS Hulk 50%, DDoS-LOIC-HTTP 50% | As SC3: the share of port 443 rises evenly from 0 to 25% of benign traffic over 30,000 rows, then stays |
| SC7 | Friday 23 February 2018, all services | DoS Hulk 50%, DDoS-LOIC-HTTP 50% | As SC4: SSH-BruteForce, absent before, becomes 25% of attacks; the other two fall to 37.5% each |

**Supply after cleaning, and the pass mark** (measured 24 December 2026):

| Check | SC6 | SC7 |
|---|---|---|
| Benign rows available; needed | 3,094,609 without port 443 and 1,096,487 with it; about 165,000 and 15,000 | 4,085,297; 180,000 |
| Attack rows available; needed for both scenarios | Hulk 1,803,160 and LOIC-HTTP 289,328; 19,000 each | The same, and SSH-BruteForce 94,197; 2,000 |
| Size of the change: median Kolmogorov–Smirnov distance (at least 0.30) | 0.31 | 0.78 from Hulk; 1.00 from LOIC-HTTP |
| Best single feature in training, AUROC (below 0.99) | 0.85 | 0.81 |

**Everything else** is as in SC1–SC4: cap, clocks, latency, windows, precision bars, regions and factor modules.

**Limits stated in advance:**
- *The attacks are easy to recognise.* The scripts vary little. In samples of 20,000 rows, the three commonest values of a single feature cover nearly all rows of each attack family, and at most 0.1% of benign rows. The AUROC of the pass mark does not show this. CIC-IDS2017 has the same weakness, somewhat less strongly: 91% to 100% of the attack rows, against up to 11% of benign ones. Detection close to perfect before the change is therefore likely.
- *The same makers.* SC6 and SC7 are a second network, not a second kind of data.
- *Different days.* Attacks and benign traffic come from different recorded days, as mostly in SC1–SC4.
- *What they improve.* The attack rows hold no packet larger than a network frame. In CIC-IDS2017 such packets mark most Hulk and DDoS rows, a trace of how traffic was recorded (Pietikäinen, arXiv 2612.12931). SC6 and SC7 show whether the results need that trace.

### 11.7 Further streams of SC5, SC6 and SC7

**The question.** A scenario is one stream. Its seeds vary the training of the detector, not the traffic. Would the result be the same with other traffic of the same kind? In a study of five deep-learning tasks, drawing the data again changed the results more than any other source of chance, the start of the model included (Bouthillier et al., *MLSys* 2021). Whether that holds here is not known.

**The streams: eight per scenario, five seeds each** (SC1–SC7 themselves are stream 0; the further streams are k = 1 to 8). No row stands in two streams of SC6 and SC7, or in two samples of SC5.

| Streams | Built like | Benign traffic | Attacks |
|---|---|---|---|
| SC6-*day* | SC6 | One of the eight recorded days of CSE-CIC-IDS2018 that SC6 and SC7 do not use | The next rows of SC6's own share, in hash order |
| SC7-*day* | SC7 | The same eight days, other rows | The next rows of SC7's own share, in hash order |
| SC5-s1 to SC5-s8 | SC5 | Other flows of the same recorded hours | Comes with the traffic |

- *The days:* 14, 15, 16, 20, 21 and 28 February, 1 and 2 March 2018, written wed14, thu15, fri16, tue20, wed21, wed28, thu01 and fri02, in this order.
- *Benign rows of such a day* are divided by the 64-bit BLAKE2b hash of their feature values, read big-endian. Rows with an even hash go to SC6-*day*, in the pools `benign-nohttps-<day>` and `benign-https-<day>`. Rows with an odd hash go to SC7-*day*, in the pool `benign-all-<day>`. Cleaning, selection by hash and construction are those of §11.1 and §11.6.
- *Attack rows.* A scenario needs n rows of an attack pool. Stream k takes rows k·n to (k + 1)·n − 1 of the scenario's share, counted from 0.
- *Order.* The seed for the order uses the stream's own name, for example `v2:SC6-wed14:order`.
- *No choice by result.* All eight free days are used, and none is dropped for any property measured on it. The pass mark of §11.6 does not apply to them. The size of the change is reported below.
- *SC5-s1* takes, in each hour, the records whose hashes stand in places 501 to 1,000, *SC5-s2* those in places 1,001 to 1,500, and so on. The boundary is the hour of SC5's boundary.

**Supply after cleaning** (24 December 2026):

| Pool | Available on the smallest of the eight days | Needed |
|---|---|---|
| `benign-nohttps-<day>` | 1,263,991 (15 February) | about 165,000 |
| `benign-https-<day>` | 484,315 (2 March) | about 15,000 |
| `benign-all-<day>` | 1,825,785 (15 February) | 180,000 |
| Hulk; LOIC-HTTP; SSH-BruteForce | 1,803,160; 289,328; 94,197 | 171,000; 171,000; 18,000 with SC6 and SC7 |
| Different flows per hour of SC5 | At least 4,500 in 99.7% of the 1,151 hours, at least 1,750 in every hour | 4,500 |

In the few hours that hold fewer than 4,500 flows, the later samples get fewer rows. A stream of SC5 loses at most 1,500 of its 575,500 rows in this way.

**Runs.** The 18 confirmatory arms (N, F, M-drift, M-per and the knockouts) in the primary configuration.

**Reading.**
- The unit is the stream. Each estimand of §8.1 is averaged over the seeds of a stream. The mean of these eight values is reported with its 95% t-interval, and with the 90% interval for H3 and H3m. The interval covers the draw of the traffic and the training together.
- The standard deviation between streams is reported beside the one between seeds. What the seeds alone put into the stream means is subtracted.
- This standard deviation is a rough value. If the true one were 0.02 (and 0.04 between seeds), 95% of the estimates from eight streams would lie between 0 and 0.037.
- The rules of §8.2 for "not evaluable" are applied to all seeds of all streams together. A run is usable if all 18 arms ended (§8.6). A stream counts fully with one usable seed or more. The number of usable runs is reported. With fewer than six streams that have a usable run, nothing is confirmed ("too few streams").
- The further streams can only *limit* a claim (§8.4). They never enter the primary synthesis, and they set no headline. In one sensitivity synthesis they stand for their scenario (§8.4).

**What eight streams can confirm.** Chance that the interval over the streams confirms a true effect (simulation with made-up normal numbers, 100,000 repetitions):

| SD between streams | SD between seeds | True effect 0.03 | True effect 0.06 | True effect 0.10 | True equivalence (difference 0) |
|---|---|---|---|---|---|
| 0 | 0.04 | 0.98 | 1.00 | 1.00 | 0.99 |
| 0 | 0.06 | 0.77 | 1.00 | 1.00 | 0.77 |
| 0.02 | 0.04 | 0.77 | 1.00 | 1.00 | 0.77 |
| 0.02 | 0.06 | 0.59 | 0.99 | 1.00 | 0.49 |
| 0.04 | 0.04 | 0.39 | 0.91 | 1.00 | 0.19 |
| 0.04 | 0.06 | 0.33 | 0.85 | 1.00 | 0.13 |

The table is for one scenario. A wider claim about constructed streams needs both SC6 and SC7. If the two are independent, the chance is the square: with 0.02 between streams and 0.06 between seeds, 0.35 for an effect of 0.03, 0.98 for one of 0.06 and 0.24 for equivalence; with 0.04 between streams and 0.06 between seeds, 0.11, 0.73 and 0.02. **If the streams differ by as much as 0.04, a wider claim of equivalence is all but out of reach.**

Small effects, and equivalence above all, may therefore stay unconfirmed even if they are true. "Not confirmed" is never read as "refuted".

**Limits stated in advance:**
- *SC1–SC4 have no further streams.* CIC-IDS2017 holds too few rows. SC1 could have one more, but the early check uses those rows (§10.1); SC2, SC3 and SC4 could have none. Streams that share rows, or the same rows in another order, would have been possible. They would look more alike than separate samples and promise too much, so they are not made. The results of SC1–SC4 stay results for one stream each, and are worded so.
- *SC6 and SC7:* eight days of one network within 17 days, with the same attack tools. The interval speaks about such days, not about other networks.
- *The attack rows vary little by source.* All Hulk rows come from one run of 13 minutes, all LOIC-HTTP rows from one of an hour, and all SSH rows from one of 90 minutes. What is drawn anew is mainly the benign traffic.
- *Some attacks share their day with the benign traffic.* Hulk was recorded on 16 February, LOIC-HTTP on 20 February and SSH-BruteForce on 14 February. In the streams of these days, that attack and the benign traffic come from the same day. In all others, as in SC6 and SC7, they do not.
- *The change is somewhat larger than in SC6.* In the built streams, the median Kolmogorov–Smirnov distance between the benign traffic on port 443 and the rest is 0.34 to 0.45 on the eight days, against 0.31 in SC6. A larger change can make a confirmation easier. In SC7 the days do not differ in this way: the new attack family is as far from Hulk as in SC7 itself (0.83 to 0.88).
- *SC5:* other flows of the same weeks, with the same attacks at the same times, and 87% of SC5's rows equal another row. The interval covers the choice of the flows, not other weeks or other traffic.

### 11.8 SC4 and SC7 with other new attacks

**The question.** In SC4 and SC7, one attack family is new after the boundary. One family is a choice, and detection of unseen attacks differs strongly between families: Sarhan et al. (2023, doi:10.1007/s10207-023-00676-0) held out one after the other.

**The rule for choosing.** Every attack family of the dataset that no scenario uses, and that has at least 2,000 clean rows with attacker payload. Nothing else decides. (GoldenEye in CIC-IDS2017 is therefore left out: SC2 uses it.) All families were counted on 24 December 2026:

| Scenario | New attack | Clean rows | Kind of attack |
|---|---|---|---|
| SC4 | SSH-Patator | 2,979 | Password guessing |
| SC4 | DoS slowloris | 3,669 | Slow denial of service |
| SC4 | DoS Slowhttptest | 2,131 | Slow denial of service |
| SC7 | DoS GoldenEye | 22,560 | Denial of service |
| SC7 | DoS Slowloris | 7,483 | Slow denial of service |
| SC7 | DDoS-HOIC | 1,082,293 | Distributed flood of web requests |
| SC7 | DDoS-LOIC-UDP | 2,527 | Distributed flood of UDP packets |
| SC7 | Botnet Ares | 142,921 | Infected machines under control |
| SC7 | Infiltration, NMAP port scan | 5,709 | Port scan from inside |

Too small in CIC-IDS2017: Bot (920), PortScan (733), web attacks (151, 24 and 12), Infiltration (35) and Heartbleed (11). Too small in CSE-CIC-IDS2018: web attacks (131, 113 and 39) and two other kinds of infiltration traffic (204 and 85). All its FTP-BruteForce flows are marked "attempted", so none is left.

**Construction.** The pools are named, in the order of the table, `ssh-patator`, `slowloris` and `slowhttptest`, then `goldeneye-2018`, `slowloris-2018`, `hoic-2018`, `loic-udp-2018`, `botnet-2018` and `portscan-2018`. The stream is that of SC4 or SC7. Only the 2,000 rows of the new family are replaced, one by one and in the same places, by the first 2,000 rows of the other family in hash order. All other rows, their order, the boundary and the seeds are the same, so training and everything before the boundary are the same too.

**Runs.** The 18 confirmatory arms in the primary configuration, on the first 10 seeds of the block.

**Reading.** Estimation only. The estimates stand beside those of the scenario on the same seeds. An estimate with the other sign is stated beside the primary result, and so is a version without a usable run. These versions are not pooled and support no claim by themselves.

**Known before any run.** In DDoS-LOIC-UDP, 960 of the 2,000 rows used have a negative total header length: the counter, which holds at most 32,767, ran over ([`design-review.md`](design-review.md), Part 4). The rule for choosing was fixed before this was seen, so the version stays. Its estimates are read with this in mind.

**Limit.** The families are attacks by the same makers. How a rule layer copes with an attack that nobody has recorded cannot be tested.

## 12. Claim boundaries

- Every claim rule of the research gap (§2) applies, and so does the scope of Amendment 2.
- **Within CIC-IDS2017:** SC1–SC4 results describe fixed, constructed streams of CIC-IDS2017 flows. They are not natural production drift.
- **Within CSE-CIC-IDS2018:** the same holds for SC6 and SC7.
- **Generality:** no claim holds across environments without SC5. Wider claims need the further streams (§11.7), and even these come from the same two recordings.
- **The data themselves.** On 24 December 2026, no public dataset was found that joins real traffic, trustworthy labels per flow and a large lasting change ([`design-review.md`](design-review.md), Part 2). All attacks in this study were staged by the makers of the datasets.
- **Architecture:** no claim of architecture invariance holds beyond B1 and B2.
- **Analyst usefulness:** nothing is claimed.
- **RQ3:** an *equivalent* or *schedule-favouring* result is presented as the rule-layer counterpart of the model-retraining literature. An M-drift advantage is described as an advantage of maintenance timed with detector updates by the supervised signal (§4).

## 13. Decisions already taken

These were decided on 18 December 2026 and remain in force (see the decision log):
- **Four operator groups:** adopted (Amendment 1, D-1).
- **RQ1 as a difference-in-differences:** adopted (D-2).
- **Single-group RQ2 primary:** rejected; Shapley values stay primary, with the conjunctive claim rule (D-3).
- **Two endpoint families,** MCC and MCSC, with Holm within each and the familywise error across both stated with every result (at most 0.10 for the tests; 0.135 with the direction labels, §8.2).
- **B2 is the FT-Transformer,** with the residual-MLP fallback.
- **An evidence-horizon factor** with windows of 5,000, 10,000 and 15,000 rows.
- **No within-seed bootstrap inference,** and no operational or deployment claim.

## 14. Open items: how each was settled

All decisions below were taken by Claude on 22 December 2026, on the owner's instruction to resume Stage 2. None has been checked by an independent person. No such check is planned, and Claude's positions on the reviewer's questions below are final.

| # | Item | Settled as | Where |
|---|---|---|---|
| 1 | Lifecycle operator | Written in full | §5.6 |
| 2 | R0 extraction | Written in full; the same explainer for both detectors | §5.1 |
| 3 | B1 training | Written in full | §5.1 |
| 4 | Neural adaptation | 500 steps, half recent rows and half training rows; cooldown of one latency; one follow-up update | §5.2 |
| 5 | M-per clocks | Equally spaced, with a random phase per seed | §4 |
| 6 | SC1–SC4 specifications | Written; Bot replaced by FTP-Patator | §11.1–11.2 |
| 7 | SC5 | APPRAISE selected and specified; condition met on 23 December 2026 (labelling section read by the owner) | §11.3–11.5 |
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
| 31 | Superseded | Supersession removed altogether (v0.9) | §5.4 |

**Found while settling them, and settled too:**

| # | Item | Settled as | Where |
|---|---|---|---|
| 32 | A precision bar of 0.80 cannot detect a stale benign rule when 90% of traffic is benign | A separate benign bar of 0.98 | §5.4, §7 |
| 33 | Withdrawal cannot raise MCSC, so "withdrawal dominance in MCSC" could never be shown | H2m kept as a test, without a dominance claim | §8.1 |
| 34 | A drift signal before enough labels exist would waste one of M-drift's four slots, which cannot happen to M-per | Such signals are held until there is enough evidence | §5.3 |
| 35 | The v0.7 explainer differed between B1 and B2 | One explainer | §6 |
| 36 | Synthesis intervals were not said to be unadjusted | Stated | §8.4 |

**For the independent reviewer (step 2.4).** Claude's position is given so that it can be challenged:

| # | Question | Claude's position |
|---|---|---|
| 12 | Is the four-group mapping (§3, §5.6) right, with replacements atomic and re-evaluation of existing rules in G_add? | Keep. Splitting a replacement would create rule bases that no real system would publish. As a result, G_add can withdraw a rule when it replaces it |
| 13 | Is the re-estimation rule sound, with bounds 40 and 120, and what does n_final reveal? | Keep. The preliminary simulation shows an error rate of at most 0.013 at a nominal 0.010 if differences are normal, but up to 0.16 if 5% of seeds carry the whole difference (§8.5). n_final reveals roughly how large the differences are, but not their sign |
| 14 | Is the common evidence rule (§5.4) fair to both timings, and are the class bars reasonable? | Keep. The bars are judgements |
| 15 | Does D4's "seeds chosen by power" cover the 10-seed factor modules? | No; they are estimation only. Ten seeds detect only effects of about one standard deviation |
| 16 | Should Amendment 1 stay? | Yes |
| 37 | Were the SC5 criteria (§11.3) applied fairly? | Yes. UGR'16, the choice of the archived assessment, failed them. APPRAISE was unknown to the author when they were written |
| 38 | Is adding HR to Family A right? It lowers the strictest level from 0.0125 to 0.01 | Yes. The map cannot speak of recovery without testing it |
| 39 | Is the follow-up update (§5.2) reasonable? It gives M-drift two opportunities per detected change | Yes. Without it, signal-timed maintenance would act once, on evidence from before the shift |
| 40 | Is 500 flows per hour (§11.5) a fair way to sample SC5? | Yes. It keeps the mix within each hour, and weakens only the bursts |
| 41 | Is SC2's new change, by the server's answer, a fair class-conditional shift (§11.2)? | Yes. The two groups are natural ones. But the split uses a feature that the detector also sees |
| 42 | Are two pooled mornings a fair benign source for SC4, and is dropping attack flows without payload right (§11.1–11.2)? | Yes. Row order is random, so the two days bring no change of their own |

**Dropped by the owner, 23 December 2026:** the review by an independent person. **Done, 23 December 2026:** the labelling section of the APPRAISE paper was read (§11.4).

## 15. Revision record

- **v0.1–v0.6 (18–19 December 2026).** Drafted by Claude. Revised after two adversarial review passes by separate Claude review agents (21 and 11 findings), and after Amendments 1 and 2. These were not independent human reviews.
- **v0.7 (19 December 2026).** All dependencies on the archived earlier work removed: cited rules are either stated here or listed in §14, and pilot numbers are removed. The release and reproduction gates are replaced by the stage plan in §10. No design choice changed.
- **v0.7, additions of 22 December 2026.** Items 17–31 added to §14, found while writing the thesis. No design choice changed.
- **v0.8 (22 December 2026).** Items 1–6, 8–11 and 17–36 settled, and the SC5 criteria fixed. These change the design: one threshold for all arms; class-specific precision bars; a simpler gate; hypothesis HR added to Family A; H1 two-sided; new claim-map patterns D and E; FTP-Patator instead of Bot; constructed streams with disjoint rows. Drafted by Claude; not independently reviewed.
- **v0.9 (22 December 2026).** APPRAISE selected and specified as SC5. Fixes after two reviews by Claude agents: a follow-up update after each detected change; no cancelling of transactions; one stated order of events, with publication in it; rules withdrawn only when shown to be bad; replaced rules no longer reactivated in the same step; rules for degenerate and non-evaluable results; stricter synthesis and equivalence claims; a claim map without contradictions; net corrected decisions for the RQ5 moderator; exact reconstruction rules for SC1–SC4. A third agent then reviewed the corrected text, and its 15 main findings were corrected as well: how the synthesis picks a pattern, relearned rules, true familywise error bounds, failure streaks and hash recipes. Not reviewed by an independent person.
- **v1.0 (22 December 2026). Frozen.** Corrections after a fourth review by a Claude agent: a new rule for seed-dependent equivalence; precedence of "not evaluable"; H5 when there are no initial rules; exact strings and orders for building SC1–SC4; n_max defined. The owner postponed the review by an independent person, so the freeze no longer waits for it. The labelling check for SC5 must come before any SC5 run.
- **v1.1 (22 December 2026). Dated amendment to the frozen design.** By Claude, on the owner's instruction to make the changes proposed after Round 7. No detector trained and no outcome computed; the choices rest on row counts, feature values and published error studies.
  1. Attack flows without attacker payload are removed from SC1–SC4 (§11.1).
  2. SC2's change is defined by the server's answer, not by flow duration: most of the old change was an artefact (§11.2).
  3. SC4's benign traffic comes from Thursday and Friday mornings, not all of Thursday, whose afternoon holds an unlabelled port scan (§11.2).
  4. DoS Hulk is kept, with the reason stated (§11.2).
  5. A sensitivity analysis on the corrected dataset is planned instead of optional (§11.2).
  6. The wording for a result that favours adding rules calls the prior evidence mixed (§8.7), following Amendment 4 of the research gap.

  Arms, estimands, hypotheses, tests, margins and seeds are unchanged.
- **v1.2 (24 December 2026). Dated amendment to the frozen design.** By Claude, on the owner's instruction to choose the best combination of datasets. No detector trained and no outcome computed; the choices rest on row counts, labels and feature values.
  1. SC6 and SC7 added: the designs of SC3 and SC4, repeated on the corrected CSE-CIC-IDS2018 (§11.6), with seed blocks of their own (§5.5).
  2. The primary synthesis is SC2–SC7. The former one, SC2–SC5, is always shown beside it (§8.4).
  3. Claims beyond CIC-IDS2017 are split: constructed streams need SC6 and SC7; natural traffic and other environments still need SC5 (§8.4, §8.7).
  4. The measured lack of change in SC5 is stated as a limit (§11.5).
  5. Outdated statements corrected: the review by an independent person is dropped, not postponed; the condition on SC5 is met; one wrong section reference in §10.

  Arms, estimands, hypotheses, tests, margins, the seed rule and SC1–SC5 are unchanged.
- **v1.3 (24 December 2026). Dated amendment to the frozen design.** By Claude; the owner decided to add all three items (loose ends L28 and L30). No detector trained and no outcome computed.
  1. M-reb: an arm that replaces the whole rule layer at each M-drift opportunity (§4, §8.3, §8.7).
  2. ARF: an adaptive random forest as an external reference, on 10 seeds per scenario (§4.1, §8.3).
  3. An early check on rows that no scenario uses, with a go or no-go rule fixed here (§10.1). Stage 4 now ends with it.
  4. Two claim rules made stricter: no wider claim of equivalence from a scenario in which maintenance gained nothing (§8.4), and exact naming of the data in headlines (§8.7).
  5. Outdated passages of §11.3 and §14 and a section reference in §8.3 corrected.

  A Claude agent without knowledge of the drafting attacked versions 1.2 and 1.3 before this freeze; its 15 findings are corrected here ([`design-review.md`](design-review.md)). It is not an independent review. Hypotheses, estimands, tests, margins, scenarios, the seed rule and the arms N, F, M-drift, M-per, M-lag, M-lf and the knockouts are unchanged.
- **v1.4 (25 December 2026). Dated amendment to the frozen design.** By Claude, after the owner had asked for real answers to every criticism still open, those of the datasets included. No detector trained and no outcome computed; the choices rest on row counts and on made-up data.
  1. SC5, SC6 and SC7 are repeated on eight further streams each, with the stream as the unit (§11.7, §5.5). *Reason:* one stream per scenario and seeds that vary only the training say nothing about the choice of the traffic.
  2. Wider claims need the confirmation of these streams (§8.4, §8.7). *Reason:* a claim about more than one stream must rest on more than one stream. For SC5 this covers other samples of the same weeks only.
  3. SC4 and SC7 are repeated with every other attack family that is large enough (§11.8). *Reason:* one family is a choice.
  4. The analysis on corrected data has 40 seeds and 18 arms instead of 10 seeds and four arms, and repeats the tests and the synthesis (§11.5, §8.4). *Reason:* the labels of the original are the best-known criticism of this dataset, and H2 could not be checked.
  5. Holm over the 42 tests of the six confirmatory scenarios, beside the primary tests (§8.2). *Reason:* the chance of a false claim somewhere was stated but not controlled.
  6. "No measurable effect" becomes "no measurable gain" where equivalence comes without a gain, and losses are named (§8.7). *Reason:* the old words would have hidden a loss.
  7. All estimands also on the rows that equal no training row (§8.3). *Reason:* many rows of the public datasets repeat, and high scores on them may be recognition.
  8. A sensitivity synthesis in which SC5, SC6 and SC7 enter with the variation between streams (§8.4). *Reason:* the primary synthesis knows only the variation between seeds.
  9. A rule for errors that are found after the freeze of the code (§9). *Reason:* there was none, and the program would have sealed the results for good after any correction.

  *A departure that must be named.* The decision log says of CSE-CIC-IDS2018, where the recipe of SC6 and SC7 was fixed: "No other design will be tried on this dataset, whatever the result." Items 1 and 3 add 22 streams from it. The 16 further streams repeat the two designs and are no new ones. The six versions with another new attack do depart from that sentence. Its purpose was to rule out a search for a design that passes. That purpose is kept: the rules for days and families were fixed by row counts, everything that meets them is used, and these runs can support no claim by themselves.

  Three Claude agents without knowledge of the drafting attacked this version, one its text and two, one after the other, its code; their findings are corrected here ([`design-review.md`](design-review.md)). It is not an independent review. The scenarios, arms, estimands, hypotheses, margins, primary tests, the seed rule and the early check are unchanged. Every change adds evidence or makes a claim harder; none makes one easier.
