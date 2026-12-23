# Literature review

**What this is.** The record of the literature review behind the research gap: six adversarial search rounds, 15–18 December 2026, and a seventh, 22–23 December 2026, that mainly opened works left unread. It supports [`research-gap.md`](research-gap.md). Full notes, papers and search records are kept privately under `private/literature-review/`, not in the repository.

**Status.** The search phase closed provisionally on 16 December 2026, rounds 5–6 (18 December 2026) tested the revised research questions, and round 7 (22–23 December 2026) opened the works left unread. The entries for rounds 1–6 record what was known at the time; where round 7 corrects them, round 7 holds.

**Pending:**
- a copy of HOIDS (De Paola et al., 2026), requested from its authors by the owner on 23 December;
- re-running the search between mid-January and mid-February 2027, and again before submission;
- watching the QuickSign group (arXiv 2612.02701) for follow-ups.

Rounds 1–4 scored the gap as it was worded at the time. Round 4's conclusion led to the current wording.

## 15 December 2026 — Rounds 1–3

A live adversarial search was run. It covered:
- web and arXiv search;
- OpenAlex and Crossref sweeps of 22 journals and of the CNSM, CCS, SMC and ACSAC 2026 proceedings for 1 Sep – 15 Dec 2026;
- forward citations of the closest works;
- the evolving fuzzy literature, anchored on Škrjanc et al. (2019);
- Google Scholar, 11 query sets, about 57 page loads;
- the RAID, ESORICS and ECML-PKDD 2026 contents lists;
- full-text reads where open copies existed.

Scopus and Web of Science Core Collection were unavailable. Paywalled IEEE and Elsevier full texts were not read. The judgment rests on a finite search, not proof of nonexistence.

The gap as worded at the time (before research gap v2) was scored as five components:
- C1 flow-level NIDS;
- C2 statistical drift event gating symbolic rule changes;
- C3 validated, versioned rule lifecycle;
- C4 matched comparator isolating symbolic evolution;
- C5 longitudinal detection plus rule and explanation quality under delayed labels.

Material items that now bound the claim:

- Young and Ji, *Adaptive Symbolic Reasoning and Reinforcement Learning for Dynamic Network Traffic Classification*, CommNet 2025, DOI 10.1109/CommNet68224.2025.11288861.
  - Per-flow classification on UNSW-NB15, CIC-IDS2017 and KDD99.
  - A continuously evolving rule base whose changes are verified by Z3.
  - A dual trigger, stated to adapt to concept drift (an effectiveness threshold plus a statistical novelty analysis).
  - Its full text was not obtained, so whether its ablation contains a frozen-rules arm or a triggered-versus-periodic comparison is **undetermined**.
  - A citing paper (arXiv 2608.16769) describes it as RL with SMT safety shields that requires periodic retraining.
  - This is the closest flow-level work and the main residual risk. A full-text request to the authors is pending.
- Firouzi and Ghorbani, DeepSense, *Sensors* 26(9):2662 (2026), DOI 10.3390/s26092662, with the June 2026 UNB thesis. RuleSense, *Sensors* 26(22):7331 (2026), DOI 10.3390/s26227331, contains no drift mechanism.
  - A statistical drift alarm gates re-profiling of a rule component in an IIoT IDS.
  - It runs on device-window telemetry, not flows, and re-profiles threshold envelopes.
  - Rule re-profiling is never isolated from model retraining, and the evaluation is not time-ordered.
- Anser, Ekstedt and Johnson, RuleGuild, CNSM 2026, DOI 10.23919/cnsm71600.2026.11814947.
  - LLM candidate proposals pass independent deterministic acceptance and are committed as versioned transitions with anchor lineage.
  - This is the core of C3 at the signature layer. It has no drift trigger and no neural detector.
- Visman, *A Neuro-Symbolic Approach to Alert Triage for Security Operations Centres*, TU Delft MSc thesis, 2026.
  - Drift-triggered rule re-mining on alert groups, with versioned rule sets and a frozen versus every-window versus drift-triggered comparison.
  - It is alert-level, not flow-level, couples re-mining with retraining, and tuned its thresholds on the test timeline.
  - It is the most likely source of the earlier gap wording's "drift-triggered re-mining … for SOC alert triage" concession.
- IDSForge (arXiv 2610.38890): flow-level rule co-evolution triggered by false-positive rate, with rules that only grow. Its ablation freezes the neural model rather than the rules.
- pClass (Pratama, Anavatti, Er, Lughofer; IEEE TFS 23(2), 2015): rule pruning and recall on per-sample criteria.
- SPAFIS (*Information Sciences* 677, 2024) and S3PAFES (*Applied Soft Computing* 170, 2025): evolving fuzzy rule IDS on flow features.
- AMRules (ACM TKDD, DOI 10.1145/2829955): per-rule Page-Hinkley pruning.
- Qi et al. (JKSUCIS 2026, DOI 10.1007/s44443-026-01474-z): flow-level SDN rules with a temporary/stable lifecycle, revalidated by hit count.
- Interpretation threats that must be engaged:
  - Dasari (arXiv 2608.19488): periodic retraining beat drift-triggered retraining under abrupt and gradual drift.
  - Fernández-Barrios et al. (arXiv 2609.04388): a drift alarm alone does not justify promotion.
  - Castro-Maldonado et al. (*Computers* 15(12):928, 2026): in another domain, drift-gated rule induction added no statistically detectable value. (*Corrected, 23 December 2026:* by the paper's own formula the rules could not change a decision, so this is no evidence about rules.)

Novelty verdict at this checkpoint:

- No peer-reviewed paper, preprint or thesis was found that supplies the full conjunction at the flow level.
- As currently worded, the gap is **partly closed**:
  - "whether a drift event *can serve as* the gate" is answered at design level (DeepSense, Visman, and in part Young and Ji);
  - "validated and versioned" is occupied at the signature layer (RuleGuild);
  - rule evolution on flow features is occupied (IDSForge, SPAFIS, S3PAFES).
- What remains unoccupied at the flow level:
  - the same adaptive neural detector with frozen versus evolving rules;
  - drift-triggered versus periodic rule maintenance at a matched budget;
  - per-window rule and explanation quality under delayed labels.

  This is conditional on the Young and Ji full text.
- Broad novelty language remains prohibited.

Consequences:

- The suggested direction moves the claim from "can serve as the gate" to "adds measurable value under a matched comparator".
- The related-work matrix must cite and distinguish every item listed above.
- Planned refresh:
  - re-run forward citations in mid-January to mid-February 2027, watching for a peer-reviewed version of the Visman thesis and for the DeepWeave/DeepChronos group;
  - repeat the full check before submission.

## 15–16 December 2026 — Round 4, and provisional close of the search phase

A fourth adversarial round extended the three-round check above. The scoring scheme (C1–C5) is unchanged from the previous entry.

Round 4 covered:
- cross-domain symbolic revision (6G, process mining, fraud, malware, scheduling, industrial anomaly detection);
- rule-learning families;
- non-English literature, including five Subject queries on CNKI's overseas portal;
- theses and patents;
- late-2026 venues (ACSAC, AISec, ICDM, CNSM, FUZZ-IEEE, IEEE CSR, EuroS&P workshops, part of USENIX Security);
- Dimensions title-and-abstract searches, 2022–2026;
- a dedicated sweep of in-network ML on programmable data planes, a family no earlier round had searched;
- about 13,300 titles from 21 venue series across their 2025 and 2026 editions not covered before: DIMVA, ARES, TrustCom, NOMS, ICC, GLOBECOM, IJCNN, NeSy, IEEE BigData, ICDM workshops, INFOCOM, SECON, CoNEXT, NetSoft, CNSM 2025, ESORICS, RAID, AsiaCCS, ICNP, ECML-PKDD workshops;
- theses (BDTD, HAL, J-STAGE, university repositories), patents (Google Patents, partly), and site-restricted searches of KCI, DBpia, J-STAGE, eLibrary, CyberLeninka, SciELO and Wanfang;
- full-text reads of every reachable item scoring above Partial on C2 or C4, including open-access papers retrieved manually.

Coverage limits:
- Scopus and Web of Science Core Collection remained unavailable. Lens could not be used.
- Espacenet, PATENTSCOPE, EThOS, NDLTD, OATD, CORE/BASE, ProQuest, KCI, DBpia, Wanfang, eLibrary.ru, CyberLeninka and SciELO blocked automated access or rendered only in JavaScript.
- Some forward-citation queries for in-network classifiers (NetBeacon, Planter, IIsy, Leo, Pegasus, Mousika, HorusEye, SwitchTree, MAP4, COML-IDS, LINC) were cut short by API rate limits.
- TrustCom 2026, the GLOBECOM 2026 main track, IEEE BigData 2026, INFOCOM 2026 workshops and most ICDM 2026 workshops were not yet indexed.

The judgment remains finite evidence, not proof of nonexistence.

Material items added by round 4:

- **In-network data-plane family (flow level).** Tree models compiled into switch match-action rules, where a drift signal triggers retraining and reinstallation of the rule tables:
  - Xavier, Martinello, Trois, Mello & Rios, *Fast Learning Enabled by In-Network Drift Detection*, APNet 2024, DOI 10.1145/3663408.3663427.
    - An EWMA control chart on per-sample error, computed in P4, triggers whole-tree retraining and table reinstallation.
    - Compared against a static tree on CICIDS2017.
    - No periodic arm; labels are immediate; no rule-quality measure.
  - Golchin et al., COML-IDS, IEEE NFV-SDN 2024.
    - Frozen versus alert-regenerated data-plane random-forest rules, with the same control-plane ensemble in both arms.
    - That shared detector is fixed, not adaptive. The trigger is a heuristic count of low-confidence flows, not a statistical test. No periodic arm.
  - Saqib, Elbiaze & Glitho, *A Data-Driven Approach to Mitigate Evolving Volumetric Attacks in Programmable Networks*, IEEE TMLCN 2025 (IEEE Xplore document 11105473).
    - An accuracy-threshold drift alarm (with an ADWIN variant) triggers unsupervised relabelling, retraining and a push of new decision rules.
    - Compared against no update on CICIDS2017 and UNSW-NB15. The body text was not read; no periodic arm appears in its tables or figures.
  - Lee, Kim, Bae & Pack, *LUCID: Lightweight Unsupervised In-Network Drift Detection and Selective Update Framework*, IEEE SECON 2026, DOI 10.1109/SECON68281.2026.11579067.
    - Label-free drift detection at decision-tree leaves, followed by selective refresh of "unstable rules"; periodic retraining is the cost it argues against.
    - Abstract only; the baselines are unknown. A full-text request to the authors is pending.
  - Zaganjori, Dema, Froschauer & Kassler, *Adaptive In-Network Random Forests: A Deployable Lifecycle for Programmable Switches*, EuroP4 '26, DOI 10.1145/3843192.3856165, published 7 December 2026.
    - Vote disagreement, smoothed by an EWMA with low and high thresholds, gates the following steps:
      - pseudo-label retraining from a fixed offline teacher;
      - a validation gate (the candidate must match the deployed model);
      - a resource check and standby-slot staging;
      - atomic activation, with the previous model kept for rollback.
    - Evaluated on CIC-IDS2017 DDoS traffic as one hardware run plus an offline stale-versus-updated comparison.
    - No periodic arm, no matched budget, no repeated seeds, no rule-quality measure.
  - Zhang et al., CARAVAN, OSDI 2024. It compares offline, continuous, periodic and accuracy-proxy-triggered retraining of an in-network *neural* IDS on CIC-IDS2017 and UNSW-NB15, as accuracy-versus-compute trade-offs rather than at matched budget. Its LLM-generated labelling-rule cache is refreshed on a fixed schedule, and the paper shows it going stale under drift.
  - Related, with no drift-gated rule comparison:
    - in-network drift detection only: SPIDD (CoNEXT 2025 workshop) and the SIGCOMM 2025 demo *Adapting at Line-Speed*;
    - operator-triggered incremental rule updates: Genos, LINC and Helios;
    - runtime tree-version diffs: Axon (CoNEXT 2026).
- **Cross-domain mechanism analogue.** Alayed, Tahir & Ul Hassan, LL-NS-XAI, *Electronics* 15(20):4776 (16 October 2026), 6G resource management.
  - A threshold on residuals, held for several steps, gates revision of a causal DAG. (Corrected 22 December 2026: the Fisher-Z test checks a revision before it is accepted; it is not the gate.)
  - A same-framework ablation that cannot revise the DAG loses 52% (structural drift) and 61% (ontological drift), against under 8% for the full system.
  - Frozen versus evolving only; no periodic arm; not intrusion detection.
- **Patents (non-academic prior art).**
  - CN122988130A (priority 18 September 2026, pending): drift-gated (KL divergence and permutation test), expert-approved, versioned ontology evolution for a threat-intelligence knowledge graph, with dormant, archived and reactivated states.
  - CN122496333B (Wuhan University; priority 6 July 2026; granted 29 September 2026): rule generation for flow-level IDS with a three-stage validation check, version numbers, online state, rollback identifiers, and rule merge, replace or disable. Its drift handling retrains the encoder and never gates rule changes; it reports no experiments.
  - CN122533832A: closed-loop signature generation with count-, time- or schedule-based retraining and no drift detector.
- **Precursors confirmed.**
  - Asad, Adhikari & Gashi, *IJIS* 23(2):1331–1346 (2024), DOI 10.1007/s10207-023-00794-9: about 70 Snort/Suricata rule snapshots (2017–2020) replayed on labelled CIC traffic. An observational older-versus-newer ruleset comparison, with no adaptive detector and no trigger policy.
  - Folino, Pisani & Pontieri, *Soft Computing* 24:17541–17560 (2020), DOI 10.1007/s00500-020-05200-3: drift-triggered replacement of ensemble members with a GP-evolved combiner. Ensemble-level, not a rule lifecycle; abstract only.
- **Read and cleared.**
  - Pacheco & Pedroso, *Computer Networks* 289:112672 (2026), DOI 10.1016/j.comnet.2026.112672. An interpretable (EBM) 5G detector with a characterization of its operational lifecycle. A shape-function drift threshold is proposed but not executed over time; no frozen-versus-updated or periodic arm.
  - The remaining round-4 hits were model-level, offline or alert-level. They include Hybrid-NIDS, NeuroTwin QIDS, NeSySwarm-IDS, the ITASEC 2026 KSWIN-triggered incremental IDS, Kassymov & Zhukabayeva (2026) and Carnier et al. (NOMS 2026).
- **Interpretation threats added.**
  - Yang & Mathioudakis, *Automated Retraining for Cost-Optimal ML*, ECML-PKDD 2026, DOI 10.1007/978-3-032-37654-1_14: a model-level triggered-versus-periodic comparison under explicit cost. It adds to Dasari as a reference point for a possible null result for drift-triggered against periodic maintenance.
  - Solozobov, arXiv 2604.17836: label-free drift gates can fire on benign shifts.
  - Pacheco & Pedroso (above): on 5G N4/PFCP traffic, the features with the largest covariate (Jensen–Shannon) shift were anti-correlated (Spearman −0.875) with the features whose class relationship changed. A P(X) gate can miss the drift that degrades detection.

Novelty verdict at this checkpoint:

- No peer-reviewed paper, preprint, thesis or patent reached supplies the full conjunction at the flow level.
- The gap as worded remains **partly closed**. Round 4 widens what must be conceded at the flow level:
  - a statistical or control-chart drift signal gating replacement of detection rules (Xavier 2024, Saqib 2025, EuroP4 '26, and LUCID on its abstract);
  - a gated, staged, rollback-capable rule-table lifecycle (EuroP4 '26), and validated, versioned rule records (CN122496333B);
  - frozen versus updated rule tables under a shared *fixed* detector (COML-IDS);
  - model-level periodic versus triggered retraining for in-network IDS (CARAVAN).
- The flow-level matched-comparator component (C4) is now open **only in its strict form**: one *adaptive* neural detector trajectory shared across arms, with rules as a separate layer; frozen versus drift-triggered versus budget-matched periodic *rule* maintenance; delayed labels and paired seeds; and per-window rule and explanation quality. The data-plane comparators above supply weaker forms only. Their rules are themselves the detector, or the shared detector is fixed; none has a matched periodic rule arm, delayed labels, or rule-quality measurement.
- This is still conditional on two unread full texts, Young and Ji (CommNet 2025) and LUCID (SECON 2026). Author requests for both were sent on 15 December 2026.
- No claim may rest on the novelty of the lifecycle mechanism itself (drift gate, validation, versioning, staging, rollback, reactivation) in any domain. Broad novelty language remains prohibited.

Status of the search phase:

- The literature search is **provisionally closed** as of 16 December 2026. Further searching is not expected to change the verdict, given the coverage above and its stated limits.
- It is reopened if either of the following holds:
  - the Young and Ji or LUCID full text shows (a) a frozen-rules arm under a shared adaptive detector, or (b) a drift-triggered versus periodic rule-maintenance comparison at matched budget;
  - a later refresh finds a flow-level work meeting the strict form of C4.
- If neither holds, the replies are recorded as an addendum to this entry.

Consequences:

- The direction suggested in the previous entry is sharpened: state the claim as the strict-form isolating experiment and its outcomes, not as the mechanism. (Taken up in research gap v2, 18 December 2026.)
- The related-work matrix must additionally cite and distinguish:
  - Xavier et al. 2024, COML-IDS, CARAVAN, Saqib et al. 2025, LUCID and EuroP4 '26;
  - LL-NS-XAI;
  - CN122988130A and CN122496333B;
  - Asad et al. 2024 and Folino et al. 2020;
  - Pacheco & Pedroso 2026;
  - Yang & Mathioudakis 2026.
- Pacheco & Pedroso's covariate-versus-concept finding and Solozobov's benign-shift finding are threats to validity for label-free gating. They are to be discussed alongside the delayed-label design.
- Planned refresh in mid-January to mid-February 2027:
  - re-run forward citations, adding LL-NS-XAI, CN122988130A (watch for grant or publication), LUCID, Xavier et al. 2024, COML-IDS, CARAVAN and EuroP4 '26;
  - re-run the rate-limited data-plane citation queries;
  - scan the late-2026 programs once indexed;
  - repeat the full check before submission.

### Addendum, 16 December 2026: LUCID full text

The LUCID full text was obtained and read in full. It is the paper flagged above as one of two pending full texts: Lee, Kim, Bae & Pack, *LUCID: Lightweight Unsupervised In-Network Drift Detection and Selective Update Framework*, IEEE SECON 2026, DOI 10.1109/SECON68281.2026.11579067.

What the full text shows:
- **Task.** It classifies 18 IoT device types on UNSW-IoT. It does not detect intrusions. It uses packet-level features (5-tuple, IP TTL, IP length), not flow features. The abstract-based reading above ("flow level") was therefore too strong.
- **Model and update.** A single decision tree is compiled into software-switch (BMv2) match-action tables; the tree is the classifier.
  - A label-free drift signal fires on per-leaf EWMA centroid deviation from training centroids.
  - The controller then retrains the whole tree on data from non-anchor leaves and reselects one "anchor" leaf per class.
  - "Selective update" filters the retraining data; it does not edit individual rules.
  - There is no validation gate, versioning or rollback. Label latency is not modelled.
- **Comparators.** A static tree, Jewel, periodic retraining every 30–60 windows, and an ablation of drift detection alone versus drift detection plus selective update.
  - Drift-triggered retraining exceeded periodic retraining at an equal retrain count in two comparisons: accuracy 0.916 versus 0.867 at 12 retrains, and 0.921 versus 0.895 at 15.
  - Each result comes from a single run. Window size and both thresholds were swept on the same 20-day test timeline.
- **Rule-level observation.** During drift events, anchor leaves stayed accurate (0.93) while non-anchor leaves degraded (0.60). This is an aggregate figure, not a per-rule staleness profile.

Against the reopening conditions recorded above:
- **(a) Frozen-rules arm under a shared adaptive detector:** not met. LUCID has no shared detector.
- **(b) Drift-triggered versus periodic rule maintenance at matched budget:** met only in weak form.
  - The update is model-level regeneration of a tree classifier, outside intrusion detection.
  - The update counts are equal but were not matched by design.
  - Each result is a single run with immediate labels.
- **Verdict.** The strict form of the matched comparator is untouched: a separate rule layer, a shared adaptive neural trajectory, delayed labels, paired seeds, and rule- and explanation-quality outcomes. The search phase remains provisionally closed.

Consequences:
- LUCID joins the data-plane regeneration concession, described as in-network traffic classification, not flow-level NIDS.
- It is the clearest published precedent for drift-triggered beating periodic retraining at equal update count. It is a counter-reference to Dasari and to Yang & Mathioudakis 2026. The related-work matrix must present both sides.
- Its anchor-versus-non-anchor accuracy split is a precursor to rule-level staleness measurement and must be cited as such.
- The Young and Ji full text (CommNet 2025) remains pending.

## 18 December 2026 — Rounds 5–6: adversarial test of the revised research questions, and adoption of gap v2

**Why:** rounds 1–4 tested the original five-part conjunction. The research questions proposed on 16 December 2026 had never been searched directly.

**Round 5 searches:** four independent searches, one per v1 research question. Sources: web search, OpenAlex, Crossref, arXiv and publisher pages.

**Round 6 searches:**
- Google Scholar, signed in by the user: 15 query families plus forward-citation chains from Wang & Lin 2021, Cormack & Lynam 2007, Teuwen et al. 2025 and Simonetto et al. 2025;
- full texts of the freely available closest items.

**Access limits:**
- Web of Science could not search documents: the available account is a free profile.
- Scopus, IEEE Xplore and ScienceDirect were not accessible.
- No CAPTCHA or bot check was circumvented.

**Results, per claim:**
- **Staleness (RQ1): partly occupied.** Rule decay and low productivity are documented, but as *activity*, not validity or fidelity in a hybrid:
  - Vermeer, van Eeten & Gañán, ASIA CCS 2022;
  - Katz & Livshits, arXiv 1802.08915: per-signature sampling from estimated TP/FP, no ML component;
  - SpamAssassin rule-trend studies;
  - ARMS (arXiv 2002.06075);
  - Long & Evans (arXiv 2605.05383);
  - Dhananjeyan & Kumaran (arXiv 2608.31062).
- **Operator attribution (RQ2): partly occupied.**
  - Single-operator ablations are routine: SSF (INFOCOM 2025); S3PAFES; eT2RFNN (IEEE TFS 2017, full text: one group off at a time, no combinations); Elwell & Polikar 2009.
  - Shapley-over-knockouts is old (Keinan et al. 2004).
  - eT2Class (IEEE TFS 2016) is the precedent for rule recall.
  - **No combinatorial knockouts against a frozen-rule arm on a shared adaptive detector.** Prior ablations found removal contributing *less* than learning, so a withdrawal-dominant result would run against the norm. (Round 7 found this evidence to be mixed; Amendment 4.)
- **Trigger vs schedule (RQ3): well studied for models, open for rule layers.**
  - Simonetto et al. 2025 (LNCS, 15 detectors vs periodic retraining under delays; schedules strong at small budgets);
  - Sadeghian et al., arXiv 2611.02251 (retrain/alert/rollback under label delay; not budget-matched; removing its validation gate raised utility on 11 of 13 streams);
  - Ceschin et al., DTRAP 2024;
  - Kothandaraman, arXiv 2612.19729.
- **Explanation under updates (RQ4): partly occupied outside IDS.**
  - Matsuno (ECAI 2024), Suzuki (KDD 2026), CLEX (Neurocomputing 2024), Bansal et al. (AAAI 2019);
  - Ostrowski, Kaczmarek-Majer & Alonso-Moral (IPMU 2026): a temporal consistency index for explanations;
  - **static** hybrid transparency: Wang & Lin, JMLR 2021 (full text: Definition 1, no temporal setting); Frost et al., ALT 2024.
  - Forward citations of Wang & Lin filtered to drift or time: **none studies the hybrid under drift.**
- **Rule-authority sign (new RQ5): open.** Cormack & Lynam (TOIS 2007): frozen SpamAssassin rules fused with an adaptive learner *helped* over eight months. Its forward citations contain no re-test.
- **New neighbours:**
  - **Shahzad 2026**, Research Square, doi:10.21203/rs.3.rs-10021866/v1 (full text). A theoretical framework for governed decay and retirement of symbolic authority in neurosymbolic systems. It recommends neural-only, static-symbol and lifecycle-ablation baselines. It has **no implementation or results** and is not peer reviewed. It takes the framing, not the evidence.
  - **MEID** (J. Networking and Network Applications, Dec 2026) and **QuickSign** (arXiv 2612.02701): neural-to-rule distillation for NIDS, both static.
- **Verdict:** no item occupies any of the five v2 claims empirically. The gap was revised and adopted as research gap v2 ([`research-gap.md`](research-gap.md)).

**Still unread:**
- Young & Ji, CommNet 2025 (closed);
- pClass, GENEFIS and PANFIS full texts (closed);
- CLEX, Lebichot et al. 2024 and Delany & Bridge 2007 (downloads blocked).

**Reopening conditions:** the four kill-or-narrow conditions in §8 of the research gap, plus a follow-up from the QuickSign group on maintaining distilled rules under drift.

## 22–23 December 2026 — Round 7: closing the loose ends

**Why:** the works listed as unread, and several figures taken from abstracts, had to be settled before the thesis relied on them.

**How:** full texts through a university library (IEEE, ACM, Springer); Web of Science Core Collection, seven queries; Google Scholar and OpenCitations for forward citations. Most papers were opened and *searched* for the points used, not read through. No bot check was bypassed.

**The works that had been unread:**

| Work | What it shows | Kill condition met? |
|---|---|---|
| Young & Ji, CommNet 2025 | Fixed against evolving constraints, in cross-validation, not over time. Q-learning, and no neural network described. No schedule arm, no retirement | No |
| pClass, GENEFIS, PANFIS | Rules added and pruned; no combinatorial knockouts, no frozen-rule arm | No |
| MARTO, ICTCT 2025 | Switching rule retirement off lowers F1 from 94.2 to 88.6. One operator, no frozen-rule arm | No |
| CLEX; Lebichot et al. 2024 | Explanation drift in continual learning; daily scheduled model updates, no trigger arm | No |
| Delany & Bridge 2007 (read in full on 23 December) | Adding misclassified cases brings the gain; forgetting keeps the store small. No removal-only arm, no trigger, no intrusion data | No |

**New and relevant:**
- **CRISPR-AF** (Muruganandham et al., *Procedia Computer Science* 289, 2026; read in full on 23 December): signatures without a match in the last 2,000 decisions are evicted. No test of whether a signature is right, no neural partner, and no test of eviction alone. It meets no kill condition.
- **Li et al. 2022** (IEEE TFS): an intrusion detector that discards and replaces its worst rule tree when accuracy drops.
- **ADF-RL 2026** (IEEE 11502823): a neural detector plus an agent that adds, changes and removes firewall rules; compared only with a static firewall.
- **CyberSentinel 2024** (arXiv 2412.16693): deletes block entries for single flows by age or last use (described, not evaluated).
- **Tandon & Chan, KDD 2007**: in intrusion detection, removing contradicted rules lost detections that down-weighting kept.
- **AVFDR** (Kosina & Gama): removing rules on drift lowered error on three of five streams and raised it on two. **AMRules** (Duarte, Gama & Bifet 2016, read later the same day): no significant difference with or without removal.
- **Krishna & Reddy 2026** (IEEE TCE; searched on 23 December): a causal graph loses unused, weak links while a neural network keeps learning from it. The effect of removal is not tested. It meets no kill condition.

**Key IEEE and ACM papers (23 December).** 25 papers that carry an argument and were known mostly from their abstracts were opened: one read in full, 24 searched. None meets a kill condition (Amendment 7). About 70 less important ones stay at abstract level.

**Key works read in full (23 December).** 29 works on which the thesis leans most were read from beginning to end, most of them for the first time. None meets a kill condition. Several statements were corrected (Amendment 8).

**What this changes in the reading of the field:**
- Removing rules by age or poor performance is *already built* in intrusion detection. What was not found is a test of what removal contributes on its own, in a hybrid with an adapting neural detector.
- Evidence on removal is mixed, not one-sidedly weaker than learning.
- Trigger against schedule, for models: 21 studies now carry a verdict, not 23. Seven favour the schedule, 4 are ties with a cheaper trigger, 2 favour the trigger, 5 are mixed and 3 favour a learned controller. Two "trigger" entries fell away: Prakash et al. has no scheduled arm, and the "meta-analysis" of Wong & Perumal uses simulated data. *Update, 23 December 2026:* 22 studies and 3 for the trigger. Maranto & Thua (2026) was read in full and has a periodic arm: the trigger leads by 0.006 macro-F1, untested (thesis §2.9). *Later the same day:* 24 studies. Huynh et al. (2026) is a tie with a cheaper trigger, and DARE (2026) favours a learned controller. *After the full readings, the same day:* 23 studies: 6 for the schedule, 6 at rough parity with fewer updates, 3 for the trigger, 5 mixed, 3 for a learned controller (Amendment 8).

**The data behind SC1–SC4.** Two published error studies of CIC-IDS2017 were opened (Engelen et al. 2021; Lanvin et al. 2023). They report a large unlabelled port scan on Thursday afternoon, a misconfigured DoS Hulk attack, duplicated packets, and flows split by the extraction tool (thesis §2.12).

**Verdict:** no kill condition is shown to be met. CRISPR-AF, unread in this round, was read on 23 December 2026 and does not meet (d) either (Amendment 5). The changes that follow from this round were made on 22 December 2026: Amendment 4 of the gap, and version 1.1 of the protocol (decision log).

**Still not covered:** Scopus and Lens; regional databases beyond the earlier rounds; forward citations of Visman and Oluwakemi et al. (those of Frost, Matsuno, Suzuki, RuleGuild and HOIDS were swept on 23 December; no citing work maintains a rule layer under drift); the works listed in thesis §2.1.11.1 as abstract only. The re-run of January–February 2027 stands.
