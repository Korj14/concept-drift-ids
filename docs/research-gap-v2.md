# Research gap v2 — governing specification

**Status:** ADOPTED, governing through MAIN. On 18 December 2026 the user adjudicated a revision of the research gap and research questions. This document records the result. MAIN (`MAIN - Concept_Drift_NIDS_Research_Gap_Doctrine.docx`) now carries the gap in its Section 3 and the research questions, corrections, design requirements and claim rules in its Section 11. This document is MAIN's repository copy and adds the estimands, construct definitions and design detail. MAIN keeps priority 1, and a divergence between the two is a stop for explicit adjudication. This revision superseded the MAIN gap wording dated before 18 December 2026 (as then mirrored in `RESEARCH_DOCTRINE.md`), and it supersedes the unadopted [proposal of 16 December 2026](https://github.com/Korj14/concept-drift-ids/blob/56b59faa71be2d4195a600855cad65be925d62d9/STAGE10A_GAP_REVISION_AND_S_REGISTRY_ADDITIONS_PROPOSAL_2026_12_16.md) (retired from the tree; this link is its last version) together with its Amendment 1.

**Scope of authority:** the research gap, the research questions, the novelty boundary, the claim rules, and the design requirements that follow from them (§6). Everything else is governed by the rest of MAIN and by the Reconciled plan.

**What this document does not authorize:**
- It authorizes no execution, treatment or RELEASE.
- It does not alter accepted Stage-3 to Stage-9.5 evidence, which stays immutable historical evidence.
- The frozen Stage-10A protocol and manifest stay frozen as artifacts. §7 says how they relate to this specification.

**Decision record:**
- **Date:** 18 December 2026.
- **Adjudicated by:** the user (project owner). The user's instruction was to make the refined gap "one of the central docs" once Claude approved it completely and confidently.
- **Reviewed by:** Claude, playing an adversarial defense panel of 26 questions on reality, design validity, statistics, publishability and integrity, plus two further literature rounds (5 and 6, both 18 December 2026).
- **Reason:**
  - The v1 gap was partly closed as worded.
  - Its four research questions were each partly occupied in their broad forms.
  - Three statements in v1 were wrong:
    - the drift-signal description;
    - the retained-authority "finding", which is in fact a tautology;
    - operator attribution done over row strata.
  - The confirmatory design could not reject at 0.05 by construction.
- **Evidence:** `LITERATURE_WATCH.md`, rounds 1–4, the LUCID addendum, and the 18 December 2026 entry (rounds 5–6). The private search notes stay under `private/literature-review/`, not in the repository.
- **Supersedes:**
  - the MAIN and `RESEARCH_DOCTRINE.md` gap wording dated before 18 December 2026;
  - the unadopted v1 proposal (PR #25) and its Amendment 1 (PR #26).
- **The user also stated two things:**
  - The current implementation may be redone. The study is therefore specified here on its own terms, not as an increment to the frozen Stage-10A design.
  - The project title has changed. On 18 December 2026 the user asked Claude to set it. It is recorded in §8.

---

## 1. Verdict

**The gap is real, current and defensible in the form stated in §2.**

Searches:
- Six adversarial rounds of literature search: 15–18 December 2026, including Google Scholar and forward-citation chains.
- Each round tried to kill the claims.

Findings:
- Every *component* has prior work, and §2 names each one.
- No item found does the *study*: a validated symbolic rule layer that **shares decision authority** with an **adaptive** neural detector, on time-ordered flow data with **delayed labels**, assessed against neural-only, frozen-rule, budget-matched periodic and counterfactual-operator comparators.
- The closest conceptual neighbour is Shahzad (2026). It proposes governed decay and retirement of symbolic authority in neurosymbolic systems, and even recommends a similar ablation design. It is an unreviewed theoretical framework with **no implementation and no empirical result**. It takes the *framing*. It does not take the *evidence*.

**Residual risks** are bounded (§9). None of them can remove the whole gap. Each could narrow at most one research question.

## 2. Governing gap — exact wording

This is MAIN Section 3, word for word.

> Prior work has separately demonstrated concept-drift-aware adaptation of predictive intrusion-detection models; online and evolving fuzzy, belief-rule and other interpretable detectors, including rule growing, pruning, merging and recall; neuro-symbolic intrusion detection; distillation of neural intrusion detectors into decision-tree or signature rules; validated, versioned and rollback-capable rule lifecycles; drift- or alarm-triggered regeneration of rule tables, including in programmable data planes; the decay, low productivity and rare purging of signature and filter rules in production; static hybrid models in which an interpretable rule layer covers part of the input and defers the rest to a black-box model; and, for model retraining, comparisons of drift-triggered and scheduled updating under delayed labels. Governed forgetting of symbolic authority in neurosymbolic systems has also been proposed conceptually. However, there is no controlled empirical evidence for a hybrid flow-level network intrusion detector in which a validated symbolic rule layer shares decision authority with an adaptive neural detector on (1) how the rule layer's validity, and its fidelity to the adapting detector, decay rule by rule under concept drift with delayed labels, and what stale symbolic authority costs relative to the same adaptive detector alone; (2) which lifecycle operations (addition and refinement, demotion and retirement, reactivation) recover that cost, as established by counterfactual operator knockouts against a frozen-rule arm; (3) whether a drift signal adds value over a budget-matched schedule for maintaining a rule layer, as distinct from retraining a model; (4) how maintenance moves the hybrid along its accuracy–transparency trade-off over time; and (5) under what conditions fused rule authority helps rather than harms the adaptive detector. Each is assessed on a shared adaptive neural trajectory against a neural-only reference, a frozen-rule comparator and a budget-matched periodic comparator.

**Claim rules (binding):**
- Broad novelty claims stay prohibited. Examples: "first adaptive neuro-symbolic IDS", "first rule-evolving IDS", "first study of rule staleness", "first framework for symbolic forgetting".
- The contribution is **empirical and controlled**. The conceptual framing of governed symbolic authority must be credited to prior proposals (Shahzad 2026).
- RQ1 is about **validity and fidelity**, not activity. Prior per-rule work measures activity: firing rates, alert and incident counts, sampling rates, edits. It includes Vermeer et al. 2022, Katz & Livshits 2018, Long & Evans 2026 and Dhananjeyan 2026, and none of it measures validity and fidelity together inside a hybrid with an adaptive ML detector.
- RQ2's novelty is the **design** (combinatorial operator knockouts on a shared adaptive trajectory with a frozen-rule arm), not the attribution method. Multi-perturbation Shapley analysis dates from Keinan et al. 2004. Single-operator ablations are routine (e.g., eT2RFNN, SSF, S3PAFES).
- RQ3 is the **rule-layer analogue** of a question that is largely settled for model retraining. There, schedules are often at least as good as triggers (Simonetto et al. 2025; Sadeghian et al. 2026 preprint; Ceschin et al. 2024). A null or schedule-favouring result is the expected outcome and must be framed as such.
- RQ4 presents the accuracy–transparency trade-off as a **drift-time instance in NIDS of a known trade-off**. The precedents are Wang & Lin 2021 and Frost et al. 2024 (static), and Matsuno 2024, Suzuki 2026 and Cossu et al. 2024 (updates). It is not a new trade-off.
- RQ5 is a contested-sign question. In spam filtering, frozen expert rules fused with an adaptive learner helped (Cormack & Lynam 2007). In this project's exploratory NIDS evidence, frozen surrogate rules hurt. Either sign is reportable.

## 3. Research questions, estimands and expected direction

All estimands are per scenario. Each is a paired seed-level difference in post-shift windows unless stated otherwise. The seed is the inferential unit, and windows, rules, opportunities and bootstrap draws are never independent replicates.

| RQ | Primary estimand | Secondary / descriptive | Expected direction (registered prior) |
|---|---|---|---|
| RQ1 | **Cost of staleness** (amended, §11): [MCC(neural-only) − MCC(frozen-rule hybrid)]_post − [same]_pre, a difference-in-differences. The post-shift difference alone is reported as the total cost of rule authority | Per-rule validity `V_r(w)` and fidelity `F_r(w)` (§4); four-state occupancy over time; time to first invalidity; share of covered decisions made by invalid rules; withdrawal lag and false withdrawals | Positive cost (Stage 9 exploratory: frozen rules worse than neural-only in 5/5 seeds) |
| RQ2 | Shapley value of each operator group {G_add, G_wd, G_re, G_cr} (amended, §11) for post-shift MCC and MCSC. Withdrawal dominance is claimed only if the single-group contrast (G_wd alone − G_add alone, each added to the frozen arm) agrees in sign | Pairwise interactions; the row-strata decomposition as a consistency check only (the retained stratum is zero by construction) | G_wd largest; this **runs against** the prior literature, where removal usually contributed less than learning, so non-replication is reportable |
| RQ3 | MCC and MCSC, drift-triggered − budget-matched periodic | Trigger timing against the evaluator-only boundary: fires, lead/lag, pre- and post-boundary publications, opportunities consumed without change | Null or periodic ≥ drift (model-level norm; Stage 8/9 exploratory) |
| RQ4 | Area between per-window MCC and coverage trajectories, per arm | Coverage/transparency; MCSC; fidelity; churn between rule-layer versions; compatibility; temporal consistency of explanations | Maintenance raises MCC and lowers coverage |
| RQ5 | Sign and size of MCC(hybrid, maintained) − MCC(neural-only), across moderators | Moderators: rule provenance, authority weight, label latency, detector capacity | Surrogate rules help only on "valid but unfaithful" rows; label-induced rules help more |

## 4. Core constructs (definitions)

- **Hybrid.** On rows covered by a resolved rule, fused score = λ·neural + (1 − λ)·symbolic. Elsewhere the score is the neural probability. Withdrawal of a rule therefore hands its rows back to the neural detector.
- **Validity** `V_r(w)`: the Wilson lower bound of the rule's class-correctness on the rows it covers, using only labels matured by window w.
- **Fidelity** `F_r(w)`: the agreement of the rule's class with the *current* adapted neural decision on its covered rows. It needs no labels. Fidelity is an explanation-quality measure (Guidotti et al. 2018).
- **Four states** per rule per window:
  - valid and faithful;
  - **valid but unfaithful** (the rule knows something the adapted detector has lost);
  - faithful but invalid;
  - invalid and unfaithful.
  Rules below minimum support are NA.
- **Operator groups:**
  - G_add: addition and refinement;
  - G_wd: demotion and retirement;
  - G_re: reactivation;
  - G_cr: confidence refresh of retained rules (added by amendment, §11).

  The complete mapping of lifecycle transitions to groups is fixed in the study protocol.
  Precedent for recall of deactivated rules: eT2Class, Pratama et al. 2016.
- **Validation gate.** Candidate generation and acceptance are separate. Sadeghian et al. (2026) found that removing a validation gate *raised* utility on 11 of 13 model-retraining streams, so the gate is itself a sensitivity factor (§6).
- **Coverage / transparency.** Following Wang & Lin 2021 and Frost et al. 2024. MCSC is reported as the class-balanced refinement.
- **Churn and compatibility.** Prediction churn (Fard et al. 2016) and compatibility (Bansal et al. 2019) between successive rule-layer versions.

## 5. Corrections to the superseded v1 proposal (binding)

1. **The drift signal is label-informed.** The current monitor is ADWIN on neural-only supervised prequential error with matured labels. It is not an input-distribution detector. Any trigger comparison must name the signal type.
2. **Retained authority contributes zero by construction.** It must never be reported as a finding.
3. **Row-strata decomposition cannot isolate operators.** Operator claims require counterfactual knockout arms.
4. **RQ3 and RQ4 framing.** As in §2's claim rules.
5. **Statistics.** With n = 5 seeds and Holm correction over three endpoints, the smallest attainable adjusted p is 0.09375. A confirmatory family designed this way cannot reject at 0.05. The v2 design must be able to reject (§6).
6. **Rules do not improve detection.** In the Stage 9 λ = 1 evidence, the frozen-symbolic hybrid was worse than neural-only in all five seeds. A claim that rules improve detection over the adaptive neural model is unsupported. The rule layer is justified as an inspectable, versioned decision surface whose cost and maintenance are the objects of study (MAIN §11.3).

## 6. Design requirements for the v2 study

These requirements bind any new or redone implementation. The concrete protocol is a separate document and must be frozen before any outcome is seen.

**D1. Arms per seed, all on one shared adaptive neural trajectory per seed:**
- N: neural-only (λ = 1);
- F: frozen rules;
- M-drift: maintained, drift-triggered;
- M-per: maintained, budget-matched schedule;
- K: knockout arms — M-drift with every non-empty proper subset of {G_add, G_wd, G_re, G_cr} enabled. That is 14 arms (amended, §11; previously 6 over three groups); all-off equals F and all-on equals M-drift.

The knockout set may be repeated for M-per if compute allows.

**D2. Factors for RQ3 and RQ5.** Each needs its own pre-registered contrast:
- trigger signal: supervised neural-error monitor, label-free input-shift monitor, schedule;
- rule provenance: rules distilled from the neural detector versus rules induced from labels independently of it;
- authority weight: λ ∈ {0.5, 0.7, 0.9};
- label latency: at least three levels;
- validation gate: on versus accept-all;
- detector capacity: at least two detector classes.

**D3. Scenarios:**
- at least three controlled drift types (for example sudden or gradual covariate shift of the benign source, class-conditional attack shift, introduction of an unseen attack family; labels per §12);
- **an independent second flow dataset** with natural temporal order, chosen against the frozen S10-04 criteria;
- corrected CIC-IDS2017 variants count as sensitivity analyses, not as environments.

**D4. Statistics:**
- Seeds per scenario are chosen by power, with a minimum of 10, so that a single scenario's family can reject after multiplicity correction.
- The programme-level synthesis is pre-registered: a random-effects estimate across scenarios × seeds per estimand, plus a sign-consistency criterion, with heterogeneity reported.
- Per-scenario results are always reported separately.
- p-values are secondary to effect sizes and intervals.

**D5. Information timing:**
- Detectors and updaters use only information available at that point in the stream.
- Boundaries are visible to the evaluator only.
- Preprocessing is fitted on training data only.

**D6. Outcomes:** every arm reports detection (MCC, PR-AUC), RQ1 staleness constructs, RQ4 transparency constructs, trigger timing, lifecycle events and compute cost, per window and per seed.

**D7. Integrity:**
- Every seed and run is retained, including failures.
- Analysis plans are frozen before outcomes.
- Figures are generated from immutable evidence.
- Null and negative results are reported.

## 7. Relationship to existing evidence and to Stage 10A

- **Stage 8, 9 and 9.5 evidence** stays accepted and immutable. Under v2 it is **exploratory evidence that motivated** the registered priors in §3: withdrawal dominance, a negative frozen-rule sign, and no trigger advantage. It is not confirmatory evidence for v2.
- **The frozen Stage-10A GoldenEye protocol, manifest and accepted prerequisites** stay frozen artifacts. Their execution stays on HOLD.
- Because the user has stated that the implementation may be redone, the next scientific step is a v2 study protocol under §6. It is not the release of the frozen 10A design. Whether any 10A artifact is reused is decided explicitly in that protocol:
  - the GoldenEye stream definition as one D3 scenario;
  - the accepted source receipts;
  - the controller components.
  Nothing is reused by implication.
- G1 (scientific review) now reviews the v2 protocol against this specification.

## 8. Contribution statement and title

**Contribution (MAIN's wording):** a controlled, longitudinal empirical account of a hybrid flow-level NIDS in which a validated symbolic rule layer shares decision authority with an adaptive neural detector. It covers:
- how the rule layer loses validity and fidelity under drift with delayed labels;
- what stale symbolic authority costs relative to the same adaptive detector alone;
- which lifecycle operations recover that cost;
- whether a drift signal adds value over a budget-matched schedule for rule-layer maintenance;
- how maintenance moves the hybrid along its accuracy–transparency trade-off;
- when fused rule authority helps rather than harms.

**Title (set 18 December 2026, at the user's request):** *Rule-Layer Maintenance in Hybrid Neural–Rule Network Intrusion Detection under Concept Drift*. Wording rule: plain, descriptive terms only. A change of title is recorded in the methodology ledger.

**Publication target:** Q1 requires D3's second dataset, the D1 knockouts replicating across scenarios, and the D4 synthesis. Without them, the realistic ceiling is Q2.

## 9. Residual risks and kill conditions

**Unread items that could narrow a single research question:**
- Young & Ji, CommNet 2025 (closed access) → RQ3 or RQ5;
- pClass, GENEFIS and PANFIS full texts (closed) → RQ2's design-novelty claim. The later eT2RFNN (read) ablates one operator group at a time only;
- CLEX, Lebichot et al. 2024 and Delany & Bridge 2007 (blocked downloads) → RQ3 or RQ4 framing;
- Web of Science Core Collection and Scopus, which were not searchable with the available accounts.

**Kill or narrow conditions.** A published or preprinted study that does any of the following:
- (a) runs frozen-rule and maintained-rule arms on a shared adaptive detector with rule-layer quality outcomes over time;
- (b) compares drift-triggered with budget-matched periodic *rule-layer* maintenance;
- (c) runs combinatorial operator knockouts against a frozen-rule arm;
- (d) empirically implements governed symbolic forgetting in intrusion detection (the framing proposed by Shahzad 2026).

Any one of these requires the affected research question to be reassessed, not hidden.

**Monitoring:** watch the QuickSign group (Guo, Apruzzese, Cavallaro, Maffeis & Pierazzi, arXiv 2612.02701) for follow-ups on maintaining distilled rules. Re-run the search mid-January to mid-February 2027 and again before submission.

**Risks to the findings, not to the gap:**
- withdrawal dominance may not replicate;
- the hybrid may stay worse than neural-only everywhere, in which case the paper is the cautionary result, which is still publishable at a lower tier;
- knockout arms add compute.

## 10. Key references (read level in brackets)

**Gap boundary and closest neighbours:**
- Shahzad, M. A., *Forgetting as Intelligence in Neurosymbolic AI*, Research Square preprint, 2026, doi:10.21203/rs.3.rs-10021866/v1 [full text]
- Vermeer, van Eeten & Gañán, *Ruling the Rules*, ACM ASIA CCS 2022, doi:10.1145/3488932.3517412 [full text]
- Katz & Livshits, arXiv 1802.08915 [full text]
- Long & Evans, arXiv 2605.05383, 2026 [abstract]
- Dhananjeyan, arXiv 2608.31062, 2026 [abstract]
- Fan et al., *MEID*, J. Networking and Network Applications 6(4), 2026 [full text]
- Guo et al., *QuickSign*, arXiv 2612.02701, 2026 [abstract, introduction, related work]
- LUCID, SECON 2026 [full text]
- Young & Ji, CommNet 2025, doi:10.1109/CommNet68224.2025.11288861 [abstract]

**Hybrid / partially interpretable models:**
- Wang & Lin, JMLR 22(137), 2021 [full text: Definition 1 defines transparency; no drift, streaming or temporal setting]
- Frost et al., ALT 2024, PMLR 237 [abstract]
- Cormack & Lynam, ACM TOIS 2007, doi:10.1145/1247715.1247717 [full text]

**Operators and attribution:**
- Keinan et al., Neural Computation 2004, doi:10.1162/0899766041336387 [abstract]
- eT2RFNN, IEEE TFS 25(5), 2017 [full text]
- eT2Class, IEEE TFS 2016, doi:10.1109/TFUZZ.2015.2463732 [full text]
- SSF, INFOCOM 2025, doi:10.1109/INFOCOM55648.2025.11044615 [abstract and ablation table via web fetch; check against the PDF]
- Elwell & Polikar, IJCNN 2009, doi:10.1109/ijcnn.2009.5178779 [results and conclusions]

**Triggers under delayed labels:**
- Simonetto et al., LNCS 2025, doi:10.1007/978-3-031-82346-6_4 [full text]
- Sadeghian et al., arXiv 2611.02251, 2026 [full text]
- Ceschin et al., DTRAP 2024, doi:10.1145/3617897 [delayed-label section]

**Explanation under updates:**
- Matsuno, ECAI 2024, doi:10.3233/FAIA240591 [full text]
- Suzuki, KDD 2026, doi:10.1145/3770855.3817736 [full text]
- Cossu et al., Neurocomputing 2024, doi:10.1016/j.neucom.2024.127960 [abstract]
- Bansal et al., AAAI 2019, doi:10.1609/aaai.v33i01.33012429 [full text]
- Fard et al., NeurIPS 2016 [metadata]
- Guidotti et al., ACM CSUR 2018 [known survey; cite after checking]
- Ostrowski, Kaczmarek-Majer & Alonso-Moral, IPMU 2026, doi:10.1007/978-3-032-28994-0_36 [full text]

Items read at abstract level, or transcribed from web pages, must be read in full before any manuscript use.

## 11. Amendment 1 (18 December 2026)

**Adjudicated by:** Claude, on the project owner's explicit delegation ("assess, then you decide"), 18 December 2026.

**Trigger.** The v2 study protocol candidate (`docs/v2-study-protocol.md`, v0.3, §14) declared three departures from this specification. Two independent adversarial reviews had examined them.

**Evidence.**
- The accepted lifecycle protocol (`D_SYMBOLIC_LIFECYCLE_PROTOCOL.md`, §§11, 13.1 and 23).
- The accepted Stage-8 per-seed results (`results/frozen/cd_primary_v1/phase_c_offline_evaluation_v1_1/`).
- The two review passes, recorded in the protocol's §15.

**Decisions.**

| # | Departure | Decision | Reason | Supersedes |
|---|---|---|---|---|
| D-1 | Four operator groups instead of three | **Adopted** | Confidence refresh of retained rules is published by the accepted operator, but it belongs to none of the three original groups. Without a fourth group, disabling all groups does not reproduce F, and the knockout design has no valid baseline (lifecycle §23: F has "no confidence refresh"). | §4 operator groups; §6 D1 knockout count (6 → 14) |
| D-2 | RQ1 primary as a pre/post difference-in-differences | **Adopted** | In the pilot, N − F was +0.034 before the shift, against +0.071 after it (5 seeds). The post-only difference mixes the cost of fusing fresh rules with the cost of staleness. The superseded estimand is kept, as the total cost of rule authority. | §3 RQ1 primary estimand |
| D-3 | RQ2 primary as single-group contrasts, with Shapley secondary | **Rejected** | The combinatorial knockout design is the claimed contribution, and a primary test on 2 of its 16 arms would discard it. Shapley's equal split of interactions is the standard fair-attribution rule. Its tilt toward withdrawal, which arises because reactivation depends on prior withdrawal, is controlled by a conjunctive claim rule: withdrawal dominance requires the single-group contrast to agree in sign. | Nothing; §3 RQ2 gains the conjunctive rule |

MAIN Section 11 carries the same amendment (its Section 11.8). The rows changed above are marked "amended".


## 12. Amendment 2 (18 December 2026): scope and definitions

**Adjudicated by:** Claude, on the project owner's standing delegation ("you are the driver"), after a concept-level audit of MAIN, this specification and the study protocol.

**Reason.** These terms and boundaries were used but never fixed. Each could be read more broadly than the evidence will support. Fixing them now, before any v2 outcome, prevents interpretation after the fact.

**Supersedes:** nothing. It narrows how §§2–3 and the title are read.

**S1. Drift terminology.**
- "Concept drift", in the title and the gap, is used in the broad stream-learning sense: a change over time in the joint distribution of inputs and labels (Gama et al., *ACM Computing Surveys* 46(4), 2014). The dataset-shift types are those of Moreno-Torres et al. (*Pattern Recognition* 45(1), 2012).
- Each scenario is labelled by its **construction mechanism**:
  - SC1: sudden covariate shift of the benign source;
  - SC2: class-conditional shift of one attack family;
  - SC3: gradual covariate shift of the benign source;
  - SC4: introduction of an unseen attack family;
  - SC5: natural drift, mechanism not asserted.
- No result may be described as "real concept drift" (a change in P(y | x)) unless a pre-registered, outcome-independent diagnostic establishes it.
- Prior-probability shift is **not** studied, because every scenario holds attack prevalence near-constant. No claim covers it.

**S2. Labels.**
- Findings assume **complete and correct labels, released after a fixed delay**.
- Label scarcity, selective or budgeted labelling, label noise and partial verification are out of scope.
- RQ1 validity, and every maintained arm, depend on this assumption. It is stated wherever results are reported.

**S3. Threat model.**
- Drift is non-adversarial.
- These are out of scope: attackers adapting to the rule layer or the detector; poisoning of labels, replay or rule maintenance; and evasion.
- No robustness-to-attack claim is made.

**S4. Task, rule class and authority.**
- The task is binary (benign / attack) classification of flow records.
- The rule layer is a set of conjunctive, axis-aligned rules of at most 4 conditions over flow features.
- Rule authority is convex score fusion (weight λ) on covered rows, with abstention to the detector on cross-class conflict.
- Other rule formalisms, multiclass detection and other ways of sharing authority (override, gating, cascades, deferral learning) are not studied. RQ5 is conditional on this fusion.

**S5. Transparency construct.**
- "Transparency" means the share of decisions made with rule authority, i.e. coverage (Wang & Lin 2021). It is refined by MCSC and qualified by fidelity.
- No claim is made about human comprehension, trust or analyst workload.
- Manuscripts use "transparency (rule coverage)" or "rule-decided share". They never use unqualified "explainability".

**S6. Time.**
- In SC1–SC4, time is logical (row index), and latency, windows and schedules are measured in rows.
- No claim is made in wall-clock or deployment time. SC5 states its own time units.

**S7. Interpretation is fixed in advance.**
- The headline that each pattern of results supports is pre-registered in the study protocol (§8.7) before any outcome.
- RQ1 and RQ2 (the cost of stale authority, and what recovers it) lead the contribution whatever their result. RQ3–RQ5 qualify it.
- The venue is chosen after the results, against the same map, so that venue ambition cannot shape the analysis.

MAIN Section 11.9 carries the same amendment.
