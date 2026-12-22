# Research gap

**Status:** adopted on 18 December 2026 by the project owner. This is the governing document for the research gap, the research questions, the claim rules and the design requirements. The study protocol ([`study-protocol.md`](study-protocol.md)) must conform to it.

**Title:** *Rule-Layer Maintenance in Hybrid Neural–Rule Network Intrusion Detection under Concept Drift*. It was set on 18 December 2026 at the owner's request. Wording rule: plain, descriptive terms only.

**How it was reached:**
- Six adversarial literature rounds, 15–18 December 2026 ([`literature-review.md`](literature-review.md)).
- An adversarial defense panel of 26 questions, covering reality, design validity, statistics, publishability and integrity, played by Claude.
- Adjudication by the project owner.
- An earlier wording of the gap was found to be partly occupied by prior work, and was replaced by the wording below.

---

## 1. Verdict

**The gap is real, current and defensible in the form stated in §2.**
- **Every component has prior work,** and §2 names each one.
- **No study was found that does the whole.** None runs a validated symbolic rule layer that **shares decision authority** with an **adaptive** neural detector, on time-ordered flow data with **delayed labels**, against neural-only, frozen-rule, budget-matched periodic and counterfactual-operator comparators.
- **The closest neighbour is Shahzad (2026).** It proposes governed decay and retirement of symbolic authority in neurosymbolic systems, and recommends a similar ablation design. It is an unreviewed theoretical framework with **no implementation and no empirical result**. It takes the *framing*, not the *evidence*.

**Residual risks** are bounded (§8). Each could narrow at most one research question.

## 2. Governing gap: exact wording

> Prior work has separately demonstrated concept-drift-aware adaptation of predictive intrusion-detection models; online and evolving fuzzy, belief-rule and other interpretable detectors, including rule growing, pruning, merging and recall; neuro-symbolic intrusion detection; distillation of neural intrusion detectors into decision-tree or signature rules; validated, versioned and rollback-capable rule lifecycles; drift- or alarm-triggered regeneration of rule tables, including in programmable data planes; the decay, low productivity and rare purging of signature and filter rules in production; static hybrid models in which an interpretable rule layer covers part of the input and defers the rest to a black-box model; and, for model retraining, comparisons of drift-triggered and scheduled updating under delayed labels. Governed forgetting of symbolic authority in neurosymbolic systems has also been proposed conceptually. However, there is no controlled empirical evidence for a hybrid flow-level network intrusion detector in which a validated symbolic rule layer shares decision authority with an adaptive neural detector on (1) how the rule layer's validity, and its fidelity to the adapting detector, decay rule by rule under concept drift with delayed labels, and what stale symbolic authority costs relative to the same adaptive detector alone; (2) which lifecycle operations (addition and refinement, demotion and retirement, reactivation) recover that cost, as established by counterfactual operator knockouts against a frozen-rule arm; (3) whether a drift signal adds value over a budget-matched schedule for maintaining a rule layer, as distinct from retraining a model; (4) how maintenance moves the hybrid along its accuracy–transparency trade-off over time; and (5) under what conditions fused rule authority helps rather than harms the adaptive detector. Each is assessed on a shared adaptive neural trajectory against a neural-only reference, a frozen-rule comparator and a budget-matched periodic comparator.

**Do not weaken this wording.** "No controlled empirical evidence" is an evidence claim, bounded by six search rounds. It does not claim that no related system exists. Every component named in the first sentence is occupied and must be credited. These qualifiers all form part of the novelty boundary:
- shared decision authority, adaptive neural detector, flow-level NIDS, delayed labels;
- validity and fidelity, counterfactual operator knockouts;
- rule layer, as distinct from model retraining;
- budget-matched schedule, and the three comparators.

**Claim rules (binding):**
- **Broad novelty claims stay prohibited.** Examples: "first adaptive neuro-symbolic IDS", "first rule-evolving IDS", "first study of rule staleness", "first framework for symbolic forgetting". Nor is the novelty neuro-symbolic IDS itself, automatic rule generation, adaptive rule-based IDS, concept-drift-aware IDS or explainable drift adaptation.
- **The contribution is empirical and controlled.** The conceptual framing of governed symbolic authority is credited to prior proposals (Shahzad 2026). The drift-gated lifecycle mechanism by itself is not a novelty claim.
- **RQ1 is about validity and fidelity, not activity.** Prior per-rule work measures activity: firing rates, alert and incident counts, sampling rates and edits (Vermeer et al. 2022; Katz & Livshits 2018; Long & Evans 2026; Dhananjeyan 2026). None measures validity and fidelity together inside a hybrid with an adaptive ML detector.
- **RQ2's novelty is the design,** not the attribution method: combinatorial operator knockouts on a shared adaptive trajectory, with a frozen-rule arm. Multi-perturbation Shapley analysis dates from Keinan et al. 2004, and single-operator ablations are routine (eT2RFNN, SSF, S3PAFES).
- **RQ3 is the rule-layer analogue** of a question that is well studied for model retraining. There, schedules are often at least as good as triggers, with exceptions (Simonetto et al. 2025; Sadeghian et al. 2026, a preprint). Ceschin et al. (2024) is related evidence only: under a one-day label delay, updating gated by a drift detector did worse than ungated updating, but the study has no scheduled arm. A null or schedule-favouring result is the expected outcome and is framed as such.
- **RQ4 is a drift-time instance in NIDS of a known trade-off.** The precedents are static (Wang & Lin 2021; Frost et al. 2024) or about updates (Matsuno 2024; Suzuki 2026; Cossu et al. 2024).
- **RQ5 has a contested sign.** In spam filtering, frozen expert rules fused with an adaptive learner helped (Cormack & Lynam 2007). Either sign is reportable.
- **The rule layer is not presumed to improve detection.** It is studied as an inspectable, versioned decision surface whose cost and maintenance are the objects of study.

## 3. Research questions, estimands and expected direction

- **Per scenario.** All estimands are per scenario.
- **Paired.** Each is a paired seed-level difference over the post-shift region, unless stated otherwise.
- **The seed is the inferential unit.** Windows, rules, opportunities and bootstrap draws are never independent replicates.

| RQ | Primary estimand | Secondary / descriptive | Expected direction |
|---|---|---|---|
| RQ1 | **Cost of staleness:** [MCC(neural-only) − MCC(frozen-rule hybrid)]_post − [same]_pre, a difference-in-differences. The post-shift difference alone is reported as the total cost of rule authority | Per-rule validity `V_r(w)` and fidelity `F_r(w)` (§4); four-state occupancy over time; time to first invalidity; share of covered decisions made by invalid rules; withdrawal lag and false withdrawals | A positive cost |
| RQ2 | Shapley value of each operator group {G_add, G_wd, G_re, G_cr} for post-shift MCC and MCSC. Withdrawal dominance is claimed only if the single-group contrast (G_wd alone − G_add alone, each added to the frozen arm) agrees in sign | Pairwise interactions | None registered. Prior ablations found removal contributing less than learning, so a withdrawal-dominant result would run against the literature |
| RQ3 | MCC and MCSC, drift-triggered − budget-matched periodic | Trigger timing against the evaluator-only boundary: fires, lead and lag, pre- and post-boundary publications, opportunities consumed without change | Null, or periodic at least as good as drift-triggered (the model-retraining norm) |
| RQ4 | Area between the per-window MCC and coverage trajectories, per arm | Coverage; MCSC; fidelity; churn between rule-layer versions; compatibility; temporal consistency of explanations | Maintenance raises MCC and lowers coverage |
| RQ5 | Sign and size of MCC(maintained hybrid) − MCC(neural-only), across moderators | Moderators: rule provenance, authority weight, label latency, detector capacity | Surrogate rules help only on "valid but unfaithful" rows; label-induced rules help more |

## 4. Core constructs

- **Hybrid.** On rows covered by a resolved rule, the fused score is λ·neural + (1 − λ)·symbolic. Elsewhere it is the neural probability. Withdrawing a rule therefore hands its rows back to the neural detector.
- **Validity `V_r(w)`.** The Wilson lower bound of the rule's class-correctness on the rows it covers in window w, using the labels of all those rows once they have matured, one label latency after the window ends (Amendment 3).
- **Fidelity `F_r(w)`.** The agreement of the rule's class with the *current* adapted neural decision on its covered rows. It needs no labels. It is an explanation-quality measure (Guidotti et al. 2018).
- **Four states, per rule and window:**
  - valid and faithful;
  - **valid but unfaithful** (the rule knows something the adapted detector has lost);
  - faithful but invalid;
  - invalid and unfaithful.

  Rules below minimum support are NA.
- **Operator groups** (decided in Amendment 1, §9):
  - G_add: addition and refinement;
  - G_wd: demotion and retirement;
  - G_re: reactivation;
  - G_cr: confidence refresh of retained rules.

  The complete mapping of lifecycle transitions to groups is fixed in the study protocol. The precedent for recalling deactivated rules is eT2Class (Pratama et al. 2016).
- **Validation gate.** Candidate generation and acceptance are separate. Sadeghian et al. (2026) found that removing a validation gate *raised* utility on 11 of 13 model-retraining streams, so the gate is itself a sensitivity factor (D2).
- **Coverage (transparency).** The share of decisions made with rule authority, following Wang & Lin 2021 and Frost et al. 2024. MCSC is reported as its class-balanced refinement.
- **Churn and compatibility.** Prediction churn (Fard et al. 2016) and compatibility (Bansal et al. 2019) between successive rule-layer versions.

**Design clarifications (binding):**
1. **The primary drift signal is supervised.** It is a monitor on the neural detector's error, computed from matured labels, not an input-distribution detector. Any trigger comparison must name the signal type.
2. **Retained rule authority contributes zero to the difference between frozen and maintained arms, by construction.** It is never reported as a finding.
3. **Row-strata decomposition cannot isolate operators.** Operator claims need counterfactual knockout arms.
4. **The confirmatory design must be able to reject.** A family with too few seeds can be unable to reject at 0.05 after multiplicity correction, whatever the effect. For example, with 5 seeds and Holm over three endpoints, the smallest attainable adjusted p is 0.09375.

## 5. Design requirements

These bind the study protocol, which must be frozen before any outcome is seen.

**D1. Arms.** All arms run on one shared adaptive neural trajectory per seed:
- N: neural-only (λ = 1);
- F: frozen rules;
- M-drift: maintained, drift-triggered;
- M-per: maintained, on a budget-matched schedule;
- K: the knockout arms. These are M-drift with each non-empty proper subset of {G_add, G_wd, G_re, G_cr} enabled, 14 arms in all. All groups off equals F, and all groups on equals M-drift.

The knockout set may be repeated for M-per if compute allows.

**D2. Factors.** Each has its own pre-registered contrast:
- trigger signal: supervised neural-error monitor, label-free input-shift monitor, schedule;
- rule provenance: distilled from the neural detector, or induced from labels independently of it;
- authority weight: λ ∈ {0.5, 0.7, 0.9};
- label latency: at least three levels;
- validation gate: on, or accept-all;
- detector capacity: at least two detector classes.

**D3. Scenarios:**
- at least three controlled drift types (for example, sudden or gradual covariate shift of the benign source, class-conditional attack shift, and introduction of an unseen attack family; labels per Amendment 2);
- **an independent second flow dataset** with natural temporal order, chosen against selection criteria written into the study protocol before selection;
- corrected CIC-IDS2017 variants count as sensitivity analyses, not as environments.

**D4. Statistics:**
- Seeds per scenario are chosen by power, at least 10, so that a single scenario's family can reject after multiplicity correction.
- The programme-level synthesis is pre-registered: a random-effects estimate across scenarios per estimand, plus a sign-consistency criterion, with heterogeneity reported.
- Per-scenario results are always reported separately.
- p-values are secondary to effect sizes and intervals.

**D5. Information timing:**
- Detectors and updaters use only information available at that point in the stream.
- Boundaries are visible to the evaluator only.
- Preprocessing is fitted on training data only.

**D6. Outcomes.** Every arm reports, per window and per seed:
- detection (MCC, PR-AUC);
- the RQ1 staleness constructs and the RQ4 transparency constructs;
- trigger timing, lifecycle events and compute cost.

**D7. Integrity:**
- Every seed and run is retained, including failures.
- Analysis plans are frozen before outcomes exist.
- Figures are generated from the recorded evidence.
- Null and negative results are reported.

## 6. Contribution

A controlled, longitudinal empirical account of a hybrid flow-level NIDS in which a validated symbolic rule layer shares decision authority with an adaptive neural detector. It covers:
- how the rule layer loses validity and fidelity under drift with delayed labels;
- what stale symbolic authority costs relative to the same adaptive detector alone;
- which lifecycle operations recover that cost;
- whether a drift signal adds value over a budget-matched schedule for rule-layer maintenance;
- how maintenance moves the hybrid along its accuracy–transparency trade-off;
- when fused rule authority helps rather than harms.

**Publication target.** Q1 requires D3's second dataset, the D1 knockouts replicating across scenarios, and the D4 synthesis. Without them, the realistic ceiling is Q2.

## 7. Relation to earlier work in this repository

The project's earlier implementation, its results and its governance records (October–December 2026) are archived on the `archive` branch and are not used. In particular, no earlier result serves as a prior, a pilot or a planning value. Anything needed from that work is made again.

## 8. Residual risks and kill conditions

**Unread items that could narrow one research question:**
- Young & Ji, CommNet 2025 (closed access): RQ3 or RQ5;
- the pClass, GENEFIS and PANFIS full texts (closed access): RQ2's design-novelty claim. The later eT2RFNN, which was read, ablates one operator group at a time only;
- CLEX, Lebichot et al. 2024 and Delany & Bridge 2007 (downloads blocked): RQ3 or RQ4 framing;
- Web of Science Core Collection and Scopus, which could not be searched with the available accounts.

**Kill or narrow conditions.** A published or preprinted study that:
- (a) runs frozen-rule and maintained-rule arms on a shared adaptive detector, with rule-layer quality outcomes over time;
- (b) compares drift-triggered with budget-matched periodic *rule-layer* maintenance;
- (c) runs combinatorial operator knockouts against a frozen-rule arm;
- (d) empirically implements governed symbolic forgetting in intrusion detection.

Any one of these requires the affected research question to be reassessed, not hidden.

**Monitoring.** Watch the QuickSign group (Guo, Apruzzese, Cavallaro, Maffeis & Pierazzi, arXiv 2612.02701) for follow-ups on maintaining distilled rules. Re-run the search between mid-January and mid-February 2027, and again before submission.

**Risks to the findings, not to the gap:**
- withdrawal may not dominate;
- the hybrid may stay worse than neural-only everywhere. The paper is then a cautionary result, which is still publishable at a lower tier;
- the knockout arms add compute.

## 9. Amendment 1 (18 December 2026)

**Adjudicated by** Claude, on the owner's explicit delegation ("assess, then you decide"). The study protocol draft had declared three departures from this document, and two adversarial review passes had examined them.

| # | Departure | Decision | Reason |
|---|---|---|---|
| D-1 | Four operator groups instead of three | **Adopted** | Confidence refresh of retained rules is a publishable effect of the operator that belongs to none of the three original groups. Without a fourth group, switching every group off does not reproduce the frozen-rule arm, and the knockout design has no valid baseline |
| D-2 | RQ1 primary as a pre/post difference-in-differences | **Adopted** | Fusing rules can cost detection even before any shift. The post-shift difference alone therefore mixes the cost of fusing fresh rules with the cost of staleness. The post-only difference is kept, reported as the total cost of rule authority |
| D-3 | RQ2 primary as single-group contrasts, with Shapley values secondary | **Rejected** | The combinatorial knockout design is the claimed contribution, and a primary test on 2 of its 16 arms would discard it. Shapley's equal split of interactions is the standard fair-attribution rule. Its tilt toward withdrawal, which arises because reactivation needs a prior withdrawal, is controlled by the conjunctive claim rule in §3 |

## 10. Amendment 2 (18 December 2026): scope and definitions

**Adjudicated by** Claude, on the owner's standing delegation, after a concept-level audit. These terms were used but never fixed. Fixing them before any outcome prevents interpretation after the fact.

**S1. Drift terminology.**
- "Concept drift" is used in the broad stream-learning sense: a change over time in the joint distribution of inputs and labels (Gama et al., *ACM Computing Surveys* 46(4), 2014), with the dataset-shift types of Moreno-Torres et al. (*Pattern Recognition* 45(1), 2012).
- **Each scenario is labelled by its construction mechanism:**
  - sudden covariate shift of the benign source;
  - class-conditional shift of one attack family;
  - gradual covariate shift of the benign source;
  - introduction of an unseen attack family;
  - natural drift, with the mechanism not asserted.
- No result is called "real concept drift" (a change in P(y | x)) unless a pre-registered, outcome-independent diagnostic establishes it.
- **Prior-probability shift is not studied.** The controlled scenarios hold attack prevalence near-constant, and no claim covers prevalence change.

**S2. Labels.**
- Findings assume **complete and correct labels, released after a fixed delay**.
- Label scarcity, selective or budgeted labelling, label noise and partial verification are out of scope.
- RQ1 validity, and every maintained arm, depend on this assumption. It is stated wherever results are reported.

**S3. Threat model.**
- Drift is non-adversarial.
- Out of scope: attackers adapting to the rule layer or the detector; poisoning of labels, replay or maintenance; and evasion.
- No robustness-to-attack claim is made.

**S4. Task, rule class and authority.**
- **Task:** binary (benign or attack) classification of flow records.
- **Rule class:** conjunctive, axis-aligned rules of at most 4 conditions over flow features.
- **Authority:** convex score fusion with weight λ on covered rows, abstaining to the detector on cross-class conflict.
- **Not studied:** other rule formalisms, multiclass detection, and other ways of sharing authority (override, gating, cascades, deferral learning). RQ5 is conditional on this fusion.

**S5. Transparency.**
- Transparency means the share of decisions made with rule authority, that is, coverage. It is refined by MCSC and qualified by fidelity.
- No claim is made about human comprehension, trust or analyst workload.
- Manuscripts say "transparency (rule coverage)" or "rule-decided share", never unqualified "explainability".

**S6. Time.**
- For the CIC-IDS2017 scenarios, time is logical (row index); latency, windows and schedules are measured in rows.
- No claim is made in wall-clock or deployment time.
- The independent dataset states its own time units.

**S7. Interpretation is fixed in advance.**
- The headline that each pattern of results supports is pre-registered in the study protocol before any outcome exists.
- RQ1 and RQ2 (the cost of stale authority, and what recovers it) lead the contribution whatever their result. RQ3–RQ5 qualify it.
- The venue is chosen after the results, against the same map, so venue ambition cannot shape the analysis.

## 11. Key references (reading level in brackets)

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

**Hybrid and partially interpretable models:**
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

Items read only at abstract level, or transcribed from web pages, must be read in full before any manuscript use.

## 12. Amendment 3 (22 December 2026): when validity is measured

**Adjudicated by** Claude, on the owner's instruction to settle the open design points, which named this one as needing an amendment.

- **What changes.** §4 defined validity `V_r(w)` with "only labels matured by window w". It now uses the labels of all rows the rule covered in window w, and the value is dated one label latency after the window ends.
- **Why.** With 5,000-row windows and a latency of 5,000 rows or more, almost no label of window w has matured when w ends. The old wording left nothing to measure.
- **What does not change.** The gap wording, its qualifiers, the research questions, the estimands and the claim rules. Validity is an evaluator's measurement. No detector, trigger or rule operator reads it, so D5 still holds: every updater uses only labels that have arrived.
