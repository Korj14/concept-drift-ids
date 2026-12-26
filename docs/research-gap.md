# Research gap

**Status:** adopted on 18 December 2026 by the project owner; last amended on 26 December 2026 (Amendment 11, §20). This is the governing document for the research gap, the research questions, the claim rules and the design requirements. The study protocol ([`study-protocol.md`](study-protocol.md)) must conform to it.

**Title:** *Rule-Layer Maintenance in Hybrid Neural–Rule Network Intrusion Detection under Concept Drift*. It was set on 18 December 2026 at the owner's request. Wording rule: plain, descriptive terms only.

**How it was reached:**
- Six adversarial literature rounds, 15–18 December 2026 ([thesis, Chapter 2](../thesis/02-literature-review/README.md)).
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

> Prior work has separately demonstrated concept-drift-aware adaptation of predictive intrusion-detection models; online and evolving fuzzy, belief-rule and other interpretable detectors, including rule growing, pruning, merging and recall; neuro-symbolic intrusion detection, including rule updates from external threat intelligence with an acceptance check and optional pruning; distillation of neural intrusion detectors into decision-tree or signature rules; validated, versioned and rollback-capable rule lifecycles; drift- or alarm-triggered regeneration of rule tables, including in programmable data planes; the decay, low productivity and rare purging of signature and filter rules in production; static hybrid models in which an interpretable rule layer covers part of the input and defers the rest to a black-box model; and, for model retraining, comparisons of drift-triggered and scheduled updating under delayed labels. Governed forgetting of symbolic authority in neurosymbolic systems has also been proposed conceptually, and built intrusion detectors already remove or down-weight rules by age or poor performance. However, there is no controlled empirical evidence for a hybrid flow-level network intrusion detector in which a validated symbolic rule layer shares decision authority with an adaptive neural detector on (1) how the rule layer's validity, and its fidelity to the adapting detector, decay rule by rule under concept drift with delayed labels, and what stale symbolic authority costs relative to the same adaptive detector alone; (2) which lifecycle operations (addition and refinement, demotion and retirement, reactivation) recover that cost, as established by counterfactual operator knockouts against a frozen-rule arm; (3) whether a drift signal adds value over a budget-matched schedule for maintaining a rule layer, as distinct from retraining a model; (4) how maintenance moves the hybrid along its accuracy–transparency trade-off over time; and (5) under what conditions fused rule authority helps rather than harms the adaptive detector. Each is assessed on a shared adaptive neural trajectory against a neural-only reference, a frozen-rule comparator and a budget-matched periodic comparator.

**Do not weaken this wording.** "No controlled empirical evidence" is an evidence claim, bounded by six search rounds and a seventh that opened works left unread. The rounds missed at least one relevant paper, which was found later by another route (§18). It does not claim that no related system exists. Every component named in the first two sentences is occupied and must be credited. These qualifiers all form part of the novelty boundary:
- shared decision authority, adaptive neural detector, flow-level NIDS, delayed labels;
- validity and fidelity, counterfactual operator knockouts;
- rule layer, as distinct from model retraining;
- budget-matched schedule, and the three comparators.

**Claim rules (binding):**
- **Broad novelty claims stay prohibited.** Examples: "first adaptive neuro-symbolic IDS", "first rule-evolving IDS", "first study of rule staleness", "first framework for symbolic forgetting". Nor is the novelty neuro-symbolic IDS itself, automatic rule generation, updating rules from threat intelligence, adaptive rule-based IDS, concept-drift-aware IDS or explainable drift adaptation.
- **The contribution is empirical and controlled.** The conceptual framing of governed symbolic authority is credited to prior proposals (Shahzad 2026). The drift-gated lifecycle mechanism by itself is not a novelty claim.
- **RQ1 is about validity and fidelity, not activity.** Prior per-rule work measures activity: firing rates, alert and incident counts, sampling rates and edits (Vermeer et al. 2022; Katz & Livshits 2018; Long & Evans 2026; Dhananjeyan & Kumaran 2026). None measures validity and fidelity together inside a hybrid with an adaptive ML detector.
- **RQ2's novelty is the design,** not the attribution method: combinatorial operator knockouts on a shared adaptive trajectory, with a frozen-rule arm. Multi-perturbation Shapley analysis dates from Keinan et al. 2004, and single-operator ablations are routine (eT2RFNN, SSF, S3PAFES). One exists for rule retirement in intrusion detection (MARTO 2025), and one compares fixed with evolving rules at flow level, in cross-validation (Young & Ji 2025).
- **Removing rules is not new in intrusion detection.** Built systems do it (Li et al. 2022; ADF-RL 2026; MARTO 2025; CyberSentinel 2024, for block entries only; CRISPR-AF 2026), and one neuro-symbolic system offers it as an optional step (Utsha et al. 2025). What was not found is a test of what removal contributes on its own beside an adapting neural detector.
- **RQ3 is the rule-layer analogue** of a question that is well studied for model retraining. There, schedules are often at least as good as triggers, with exceptions (Simonetto et al. 2025; Sadeghian et al. 2026, a preprint). Of 23 studies with a verdict, 6 favour the schedule, 6 find rough parity with fewer updates for the trigger, 3 favour the trigger, 5 are mixed and 3 favour a learned or cost-based controller (thesis §2.9). A count-matched random trigger has been used for a rule base, in a student project (dsm-t14, 2026), so matching the number of interventions is not new either. Ceschin et al. (2024) is related evidence only: with labels a day late or more, an online model with a drift detector did worse than the same model without one (with immediate labels it did better), but the study has no scheduled arm. A null or schedule-favouring result is the expected outcome and is framed as such.
- **RQ4 is a drift-time instance in NIDS of a known trade-off.** The precedents are static (Wang & Lin 2021; Frost et al. 2024) or about updates (Matsuno 2024; Suzuki 2026; Cossu et al. 2024).
- **RQ5 has a contested sign.** In spam filtering, frozen expert rules fused with an adaptive learner helped (Cormack & Lynam 2007). Either sign is reportable.
- **The rule layer is not presumed to improve detection.** It is studied as an inspectable, versioned decision surface whose cost and maintenance are the objects of study.

## 3. Research questions, estimands and expected direction

- **Per scenario.** All estimands are per scenario.
- **Paired.** Each is a paired seed-level difference over the post-shift region, unless stated otherwise.
- **The seed is the inferential unit.** Windows, rules, opportunities and bootstrap draws are never independent replicates. One exception (Amendment 10): where a design is repeated on several streams, the stream is the unit, and intervals over streams can only limit a claim.

| RQ | Primary estimand | Secondary / descriptive | Expected direction |
|---|---|---|---|
| RQ1 | **Cost of staleness:** [MCC(neural-only) − MCC(frozen-rule hybrid)]_post − [same]_pre, a difference-in-differences. The post-shift difference alone is reported as the total cost of rule authority | Per-rule validity `V_r(w)` and fidelity `F_r(w)` (§4); four-state occupancy over time; time to first invalidity; share of covered decisions made by invalid rules; withdrawal lag and false withdrawals | A positive cost |
| RQ2 | Shapley value of each operator group {G_add, G_wd, G_re, G_cr} for post-shift MCC and MCSC. Withdrawal dominance is claimed only if the single-group contrast (G_wd alone − G_add alone, each added to the frozen arm) agrees in sign | Pairwise interactions | None registered. Prior evidence is mixed. Where removal was ablated beside learning, it mostly contributed less (SSF, S3PAFES). But switching retirement off lowered F1 from 94.2 to 88.6 in MARTO, and removal on drift helped on 3 of 5 streams and hurt on 2 in AVFDR. In Tandon & Chan (2007), removing contradicted rules lost detections that down-weighting kept, on most data sets at a 1% false-alarm rate |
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
- corrected CIC-IDS2017 variants count as sensitivity analyses, not as environments. One such analysis is required (Amendment 4).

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

**Unread items that could narrow one research question** (tracked in [`loose-ends.md`](loose-ends.md)):
- HOIDS (De Paola et al. 2026; copy requested): the comparator design;
- Scopus, which could not be searched. Web of Science was, on 22 December 2026.

Young & Ji, pClass, GENEFIS, PANFIS, CLEX and Lebichot et al. stood in this list until 22 December 2026. They have been opened, and none meets a condition below. CRISPR-AF and Delany & Bridge (2007) were read on 23 December 2026 and meet none either (§§14–15). Nor does Utsha et al. (2025), found and read on 24 December 2026 (§18).

**Kill or narrow conditions.** A published or preprinted study that:
- (a) runs frozen-rule and maintained-rule arms on a shared adaptive detector, with rule-layer quality outcomes over time;
- (b) compares drift-triggered with budget-matched periodic *rule-layer* maintenance;
- (c) runs combinatorial operator knockouts against a frozen-rule arm;
- (d) empirically implements governed symbolic forgetting in intrusion detection. *Governed* means that a rule loses or regains authority on evidence about that rule's current quality, through a recorded and reversible step;
- (e) measures what removing rules contributes on its own, beside an adapting neural detector, in intrusion detection.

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

Reading levels updated on 24 December 2026.

**Gap boundary and closest neighbours:**
- Shahzad, M. A., *Forgetting as Intelligence in Neurosymbolic AI*, Research Square preprint, 2026, doi:10.21203/rs.3.rs-10021866/v1 [full text]
- Vermeer, van Eeten & Gañán, *Ruling the Rules*, ACM ASIA CCS 2022, doi:10.1145/3488932.3517412 [full text]
- Katz & Livshits, arXiv 1802.08915 [full text]
- Long & Evans, arXiv 2605.05383, 2026 [full text]
- Dhananjeyan & Kumaran, arXiv 2608.31062, 2026 [full text]
- Fan et al., *MEID*, J. Networking and Network Applications 6(4), 2026 [full text]
- Guo et al., *QuickSign*, arXiv 2612.02701, 2026 [full text]
- LUCID, SECON 2026 [full text]
- Young & Ji, CommNet 2025, doi:10.1109/CommNet68224.2025.11288861 [full text]
- Utsha et al., *NeSy-IDS*, ICCIT 2025, doi:10.1109/ICCIT68739.2025.11491212 [full text]
- Li, Zhao, Wang, Chen, Liew & Ding, IEEE TFS 30(11):4605–4617, 2022 [full text searched]
- Shanthini et al., *ADF-RL*, ICICCS 2026, IEEE document 11502823 [full text searched]
- Manimekalai & Lavanya, *MARTO*, ICTCT 2025 [full text]
- Mittal, *CyberSentinel*, arXiv 2412.16693, 2024 [full text]: deletes block entries for single flows by age or last use; described, not evaluated
- Aldahlan, Sensors 26(13):4179, 2026 [full text]: a fuzzy rule layer trained once, offline, together with a neural model, without a fixed-rule comparison
- Muruganandham et al., *CRISPR-AF*, Procedia Computer Science 289:1181–1190, 2026, doi:10.1016/j.procs.2026.08.338 [full text]

**Hybrid and partially interpretable models:**
- Wang & Lin, JMLR 22(137), 2021 [full text: Definition 1 defines transparency; no drift, streaming or temporal setting]
- Frost et al., ALT 2024, PMLR 237 [full text]
- Cormack & Lynam, ACM TOIS 2007, doi:10.1145/1247715.1247717 [full text]

**Operators and attribution:**
- Keinan et al., Neural Computation 2004, doi:10.1162/0899766041336387 [abstract]
- eT2RFNN, IEEE TFS 25(5), 2017 [full text]
- Tandon & Chan, KDD 2007 [full text]
- Kosina & Gama, *VFDR and AVFDR*, Data Mining and Knowledge Discovery 2015, doi:10.1007/s10618-013-0340-z [full text searched]
- eT2Class, IEEE TFS 2016, doi:10.1109/TFUZZ.2015.2463732 [full text]
- SSF, INFOCOM 2025, doi:10.1109/INFOCOM55648.2025.11044615 [full text]
- Elwell & Polikar, IJCNN 2009, doi:10.1109/ijcnn.2009.5178779 [full text searched]

**Triggers under delayed labels:**
- Simonetto et al., LNCS 2025, doi:10.1007/978-3-031-82346-6_4 [full text of the workshop version; the LNCS version was not read]
- Sadeghian et al., arXiv 2611.02251, 2026 [full text]
- Ceschin et al., DTRAP 2024, doi:10.1145/3617897 [full text]

**Explanation under updates:**
- Matsuno, ECAI 2024, doi:10.3233/FAIA240591 [full text]
- Suzuki, KDD 2026, doi:10.1145/3770855.3817736 [full text]
- Cossu et al., Neurocomputing 2024, doi:10.1016/j.neucom.2024.127960 [full text]
- Bansal et al., AAAI 2019, doi:10.1609/aaai.v33i01.33012429 [full text]
- Fard et al., NeurIPS 2016 [definition read]
- Guidotti et al., ACM CSUR 2018 [definition read]
- Ostrowski, Kaczmarek-Majer & Alonso-Moral, IPMU 2026, doi:10.1007/978-3-032-28994-0_36 [full text]

Items read only at abstract level, or transcribed from web pages, must be read in full before any manuscript use.

## 12. Amendment 3 (22 December 2026): when validity is measured

**Adjudicated by** Claude, on the owner's instruction to settle the open design points, which named this one as needing an amendment.

- **What changes.** §4 defined validity `V_r(w)` with "only labels matured by window w". It now uses the labels of all rows the rule covered in window w, and the value is dated one label latency after the window ends.
- **Why.** With 5,000-row windows and a latency of 5,000 rows or more, almost no label of window w has matured when w ends. The old wording left nothing to measure.
- **What does not change.** The gap wording, its qualifiers, the research questions, the estimands and the claim rules. Validity is an evaluator's measurement. No detector, trigger or rule operator reads it, so D5 still holds: every updater uses only labels that have arrived.

## 13. Amendment 4 (22 December 2026): what Round 7 changed

**Adjudicated by** Claude, on the owner's instruction to make the changes proposed after Round 7 (decision log).

| Place | Change | Reason |
|---|---|---|
| §2, gap wording | The second sentence now also concedes that built intrusion detectors remove or down-weight rules by age or poor performance | Four such systems were opened. Leaving them out would overstate the gap. Every qualifier, and everything after "However", is unchanged |
| §2, claim rules | Removal of rules, and matching the number of interventions, are named as not new | The same systems; dsm-t14 |
| §3, RQ2 | The prior evidence is called mixed. Still no registered direction | MARTO, AVFDR, and Tandon & Chan point different ways |
| §2, RQ3 rule | The tally of studies is stated. The expected direction is unchanged | Recount: 21 verdicts |
| §5, D3 | A sensitivity analysis on a corrected CIC-IDS2017 is required, not optional | Published error studies (Engelen et al. 2021; Liu et al. 2022; Lanvin et al. 2023) |
| §8 | "Governed" is defined; condition (e) is added; the unread list is updated | (d) used a term that was never defined. (e) closes the case where removal is tested without being governed |

**Status of (d).** By this definition, none of the systems opened meets it. Li et al. replace the weakest member when accuracy falls, without a recorded or reversible step. MARTO's rules expire by a risk score, CyberSentinel's by age or last use. In the parts of the ADF-RL paper searched, no evidence rule for removal was found. **CRISPR-AF is unread and could meet it.** If it does, RQ2 and this amendment are reassessed.

**Status of (e).** MARTO switches retirement off on its own, but no adapting neural partner was identified in it. It is the closest case, and it is reported as such.

## 14. Amendment 5 (23 December 2026): CRISPR-AF read

**Adjudicated by** Claude, on the owner's instruction to do what the paper requires once it was supplied.

| Place | Change | Reason |
|---|---|---|
| §8 | CRISPR-AF leaves the unread list | Read in full |
| §2, claim rules | CRISPR-AF joins the built systems that remove rules | It evicts signatures that stop matching |
| §2, RQ3 rule | 22 studies with a verdict, 3 of them for the trigger (before: 21 and 2) | Maranto & Thua (2026), decision log of 23 December |

**What does not change.** The gap wording, its qualifiers, the research questions, the expected directions, the kill conditions and the design.

**CRISPR-AF against the conditions.**
- **(d) is not met.** A signature is evicted when it had no match in the last 2,000 decisions. That is evidence of disuse, not of whether the signature is right. No recorded or reversible step is described.
- **(e) is not met.** There is no neural partner: the neural network is a separate baseline. Eviction is never switched off alone. The only ablation disables learning and eviction together.
- **(a), (b) and (c) are not met.** There is no shared detector and no drift trigger, and eviction runs at one fixed interval.

**Status of (d) and (e) now.** No work opened so far meets either. This replaces the statement in §13 that CRISPR-AF is unread.

## 15. Amendment 6 (23 December 2026): Delany & Bridge read

**Adjudicated by** Claude, on the owner's instruction to check the chapter once it was supplied.

- **What changes.** Delany & Bridge (2007) leaves the unread list in §8.
- **What it shows.** In a case-based spam filter, adding misclassified examples brings nearly all of the gain. Forgetting keeps the store small, and removing the least accurate cases raised false alarms on one of two mailboxes. This belongs with the evidence that learning matters more than removal, so the prior evidence for RQ2 stays mixed.
- **Conditions.** None is met: no intrusion data, no neural detector, no arm that only removes, and no drift trigger.
- **What does not change.** The gap wording, the questions, the expected directions and the design.

## 16. Amendment 7 (23 December 2026): key IEEE and ACM papers read

**Adjudicated by** Claude, on the owner's instruction to read the key papers known so far mostly from their abstracts.

- **What changes.** The tally of RQ3 in §2: 24 studies with a verdict (before: 22). One more tie with a cheaper trigger (Huynh et al. 2026) and one more for a learned controller (DARE 2026).
- **Nearest new neighbour.** Krishna & Reddy (2026, doi:10.1109/tce.2026.3713043; full text searched) add and remove links of a symbolic graph while a neural network keeps learning from it. **(d) is not met:** a link goes when it is unused and weak. No check against true labels, no record of the removal and no way back is described. **(e) is not met:** the ablation never switches removal off. **(a), (b) and (c) are not met** either.
- **Other works.** None of the 25 papers opened meets a condition (thesis §§2.5–2.12).
- **What does not change.** The gap wording, its qualifiers, the questions, the expected directions, the kill conditions and the design.

## 17. Amendment 8 (23 December 2026): 29 key works read in full

**Adjudicated by** Claude, on the owner's instruction to read in full the works the thesis relies on most, before Stage 3. Until then most had only been searched. Six Claude agents did the reading; Claude checked the findings that carry weight against the papers.

- **What changes in the evidence, §2.**
  - *RQ3 tally:* 23 studies with a verdict (before: 24), now 6 for the schedule, 6 at rough parity, 3 for the trigger, 5 mixed, 3 for a learned controller (before: 7, 5, 3, 5, 4). Ceschin et al. moves to mixed: the drift detector helped with immediate labels and hurt only with late ones. Lyu et al. moves to parity, Sabbah et al. to mixed. Fernández-Barrios et al. has no verdict any more: it compares gates, not timing.
  - *Support for RQ3's expected direction is somewhat weaker than stated before.* Al Bataineh et al. favours the schedule on one data set of two, and Simonetto et al.'s thresholds hold for one data set. The direction itself is unchanged: a null or a schedule advantage.
  - *RQ5:* the null result for rules in Castro-Maldonado et al. follows from their formula, in which the rules cannot change a decision. The thesis no longer uses it as evidence.
  - *RQ2:* Dhananjeyan & Kumaran is about narrowing rules, not retiring them. It is no longer cited as evidence for RQ2.
- **Conditions.** None is met. MARTO (§13) stays the closest case to (e). Visman (2026) comes near it from another side: the study compares a constantly retrained classifier with and without re-mined rule features. The classifier is not neural, the rules are only input features, and they are present or absent as a whole.
- **What does not change.** The gap wording, its qualifiers, the questions, the expected directions, the kill conditions and the design. The frozen protocol cites none of these works.

## 18. Amendment 9 (24 December 2026): rules updated from threat intelligence

**Decided by** the owner, on Claude's proposal. The assessment is Claude's.

**The paper.** Utsha, Rafiq, Aurna, Patwary, Choudhury & Hoque (2025), *Neuro-Symbolic AI for Transparent and Adaptive Intrusion Detection Systems* (ICCIT 2025), read in full. An autoencoder groups the traffic, and a probabilistic rule engine over those groups decides. When a threat-intelligence entry arrives, candidate rules are built from templates. They are checked on held-out data or on recent traffic, and added if precision and support are high enough. Low-utility rules may then be pruned.

| Place | Change | Reason |
|---|---|---|
| §2, gap wording | The first sentence now also concedes rule updates from external threat intelligence, with an acceptance check and optional pruning, as part of neuro-symbolic intrusion detection | The paper does this. Leaving it out would overstate the gap. Every qualifier, and everything after "However", is unchanged |
| §2, claim rules | Updating rules from threat intelligence is named as not new. The paper joins the systems that can remove rules | The same paper |
| §2, evidence claim | It now says that the search missed at least one relevant paper | See "How it was found" |

**Against the conditions.**
- **(a) is not met.** The autoencoder is not retrained when threats arrive. No arm keeps the rules fixed while the rest runs on, and rule quality is not followed over time. The paper does show detection over five updates, beside a deep network and a DeepProbLog detector (its Figure 4). It does not say whether the rules of the latter were fixed, all three systems improve, and no detector is shared between them.
- **(b) is not met.** Updates follow the arrival of threat intelligence. There is no drift signal and no schedule.
- **(c) is not met.** No rule operation is switched off against frozen rules.
- **(d) is not met.** Pruning is optional and by low utility. No record of a removal and no way back is described.
- **(e) is not met.** The effect of pruning on detection is not reported separately, and the neural part does not adapt.

**How it was found.** Through the reference list of an earlier, unpublished document, not by the seven search rounds. IEEE Xplore has listed it since 6 May 2026, so the rounds missed it. "No study was found" therefore stays what §2 says it is: the result of a finite search. The re-run in January and February 2027 covers the citations of this paper too.

**What does not change.** The rest of the gap wording, its qualifiers, the ten conceded components, the questions, the expected directions, the kill conditions and the design. The frozen protocol cites neither the paper nor this wording.

## 19. Amendment 10 (25 December 2026): the unit when a design is repeated on several streams

**Decided by** Claude, on the owner's instruction of 24 December 2026 to answer every criticism still open. A reader of protocol 1.4 found that the protocol and this document disagreed.

| Place | Change | Reason |
|---|---|---|
| §3, inferential unit | One exception is added. Where a design is repeated on several streams with other traffic, the stream is the unit | Protocol 1.4 repeats SC5, SC6 and SC7 on eight further streams each. Seeds of one stream share all its rows. Counting them as independent would claim more evidence than there is |

**Why it is stricter, not weaker.** An interval over streams covers the choice of the traffic and the training together, so it is usually wider than one over seeds. It can only limit a claim: without its agreement, no claim goes beyond the one stream of a scenario. It sets no headline and enters no primary test.

**What does not change.** The gap wording and its qualifiers, the questions, the estimands, the expected directions, the kill conditions and all other design requirements. The seed stays the unit of every confirmatory test.

## 20. Amendment 11 (26 December 2026): what was known, and in what words it is said

**Decided by** Claude, on the owner's instruction of the same day to remove every claim without evidence before a paper is written.

| Place | What it says | How it must be read |
|---|---|---|
| §7 | "No earlier result serves as a prior, a pilot or a planning value" | **Wrong for the planning.** Drafts 0.1 to 0.6 of the protocol used five runs of the earlier project as a pilot, and several choices and settings of the design come from there. No code, run or number of it enters the results. The full disclosure is in the thesis, §4.13.3 |
| §3, expected directions | RQ2: none registered | Right since 19 December. The drafts of 18 December had expected withdrawal to lead, as in the earlier project, and dropped it without a note. The expectations for RQ1 and RQ3 had been suggested by that project too, not by the literature alone |
| §10 and elsewhere | "before any outcome" | Before any outcome *of this study* |
| §10 | "pre-registered" | Fixed in the public protocol before the first run of this study. No registry was used, so no text calls the study preregistered |
| §2 | The statement of the gap | **Unchanged.** Wherever it is quoted, the searches on which it rests and their limits stand beside it. In other sentences we write "we found no …", never "there is no …" |

**What does not change.** The gap wording and its qualifiers, the questions, the estimands, the expected directions, the kill conditions and all design requirements.
