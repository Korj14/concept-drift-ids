# Chapter 3 — Problem statement

> **Manuscript status.** Written at the close of Stage 1 (Research definition) and expanded on 22 December 2026. The problem, the gap wording, the research questions, the constructs and the claim rules in this chapter were **adopted** on 18 December 2026 (research gap v2, with Amendments 1 and 2). They are not provisional. Amendment 3 (22 December 2026) changed one of them: when validity is measured (§3.5.6). Amendments 4 to 10 (22 to 25 December 2026) changed none of these questions; Amendments 4 and 9 each added a concession to the gap wording (§3.3), and Amendment 10 settles the unit of analysis where a design is repeated on several streams (§3.5.7). The numerical design parameters quoted in §§3.5–3.6 are those of the frozen study protocol, version 1.4.

---

## 3.1 Purpose of this chapter

Chapter 2 established what prior work has and has not done. This chapter states the problem the thesis solves:
- exactly, with no room for a second reading;
- in three forms of increasing precision, as one sentence (§3.2), as the governing gap statement (§3.3), and as a formal definition (§3.5);
- decomposed into its five sub-problems (§3.6).

It then defines what will count as an answer (§3.7), explains why the problem cannot be answered by simpler means (§3.8), and fixes its boundaries (§3.9).

**Figure 3.1 — The same problem at four levels of precision**

```mermaid
flowchart TB
    A["One sentence<br/>§3.2"] --> B["Terms with one<br/>fixed meaning<br/>§3.2.3"]
    B --> C["Governing gap statement<br/>exact wording<br/>§3.3, §3.4"]
    C --> D["Formal definition<br/>§3.5"]
    D --> E["Five sub-problems,<br/>each with its estimands<br/>§3.6"]
    E --> F["What each possible<br/>result will mean<br/>§3.7"]
```

If two of these levels ever seem to disagree, the **governing gap statement in §3.3 prevails**.

---

## 3.2 The problem in one sentence, and in one paragraph

### 3.2.1 One sentence

> It is not known, from controlled evidence, how a validated symbolic rule layer that shares decision authority with an adaptive neural detector in a flow-level network intrusion detection system goes stale under concept drift with delayed labels, what that staleness costs, which maintenance operations recover the cost, whether a drift signal adds value over a budget-matched schedule for maintaining the rule layer (as distinct from retraining the detector), how maintenance moves the system's accuracy–transparency trade-off, and when the rule layer's authority helps rather than harms.

### 3.2.2 One paragraph

A hybrid network intrusion detector lets a small set of human-readable rules share decisions with a neural detector. The neural detector is adapted when traffic drifts; the rules may not be. Once the two diverge, the rules may become **wrong about the traffic** (invalid) and **out of step with the detector** they were distilled from (unfaithful), while still influencing decisions. Prior research has built each ingredient of such a system:
- drift-adaptive detectors;
- evolving rule-based detectors;
- neural-to-rule distillation;
- validated, versioned rule lifecycles;
- drift-triggered regeneration of rule tables;
- static hybrid models.

It has also shown that production signature rules decay in *activity*. But no study was found that **isolates the rule layer** of such a hybrid, on **one shared adaptive neural trajectory**, under **delayed labels**, against the comparators needed to attribute effects:
- a neural-only reference;
- a frozen-rule hybrid;
- a budget-matched periodic maintenance schedule;
- counterfactual knockouts of each maintenance operation.

No study was found that measures rule **validity and fidelity** over time while doing so. Published evidence therefore gives a security team little to go by when it decides whether to freeze, schedule or trigger rule maintenance, which maintenance actions matter, or whether to let rules share authority at all.

Figure 3.2 links each comparator to the decision it informs. No decision rests on one comparator alone.

**Figure 3.2 — What each comparator is needed for (author's reading of the paragraph above)**

```mermaid
flowchart LR
    C1["Neural-only reference"] --> Q1["Should rules share<br/>authority at all?"]
    C2["Frozen-rule hybrid"] --> Q1
    C2 --> Q2["Which maintenance<br/>actions matter?"]
    C4["Knockouts of each<br/>maintenance operation"] --> Q2
    C2 --> Q3["Freeze, schedule or<br/>trigger maintenance?"]
    C3["Budget-matched<br/>periodic schedule"] --> Q3
```

### 3.2.3 Terms with one fixed meaning

Every noun and verb in the problem sentence is used in one sense only. Table 3.1 fixes that sense, and names the reading that is *not* meant.

**Table 3.1 — The terms of the problem, each with one meaning**

| Term | Means here | Does **not** mean here |
|---|---|---|
| Rule layer | The set of active, human-readable rules that take part in decisions at a given time. "Human-readable" describes their form (IF–THEN, at most four conditions), not a tested effect on people | A post-hoc explanation; a signature engine running separately |
| Validated | Every rule passed an acceptance gate on evidence that did not generate it | Approved by an analyst; formally verified |
| Symbolic | Explicit IF–THEN conjunctions of at most four threshold conditions on flow features | Any other knowledge representation (logic programs, ontologies, fuzzy rules) |
| Shares decision authority | On resolved-covered rows (§3.5.4), the score that is thresholded is a weighted sum of the neural and the symbolic score | Explains the decision; overrides it; votes; is consulted by an analyst |
| Adaptive neural detector | A neural classifier whose parameters are updated during the stream in response to drift | A detector retrained offline once; an adaptive threshold |
| Goes stale | Loses validity, or fidelity, or both, relative to its state when accepted | Stops firing; becomes old |
| Validity | Correctness on covered rows, judged by matured true labels | Usefulness to analysts; agreement with the detector |
| Fidelity | Agreement on covered rows with the decision of the *current* detector | Correctness; agreement with the detector the rule was distilled from |
| Concept drift | A change over time in the joint distribution of inputs and labels | Only a change in $`P(y \mid X)`$; an attacker's adaptation |
| Delayed labels | Every label arrives, is correct, and arrives a fixed number of rows late | Missing, noisy or purchased labels |
| Cost of staleness | The *increase*, from before to after the drift, in the detection deficit of the frozen-rule hybrid relative to the same detector alone | The whole deficit after the drift, which is called the *cost of rule authority* |
| Maintenance operation | One of four groups of published changes to the rule layer: addition and refinement, demotion and retirement, reactivation, confidence refresh | Any retraining of the neural detector |
| Recover | Raise the post-drift outcome above that of the frozen-rule hybrid | Return to the pre-drift level; exceed the neural-only detector |
| Drift signal | An event of the supervised monitor on the neural detector's error, unless the label-free monitor is named | Knowledge of when the drift really began |
| Budget-matched schedule | The same cap on maintenance opportunities and the same evidence rule as the triggered arm, at fixed times | The same number of *published* changes; the same compute |
| Accuracy–transparency trade-off | The joint movement of detection (MCC) and rule coverage over time | A claim about human understanding |
| Helps / harms | The maintained hybrid's MCC is above / below that of the same detector alone | Is preferred by analysts |

---

## 3.3 The governing gap statement (exact wording)

The following wording was adopted by the project owner on 18 December 2026. Amendment 4 of 22 December 2026 added one concession to its second sentence: that built detectors already remove rules. Amendment 9 of 24 December 2026 added one to its first sentence: that the rules of a neuro-symbolic detector have been updated from external threat intelligence. It is reproduced **verbatim** from the governing document ([`docs/research-gap.md`](../docs/research-gap.md) §2). **It must not be weakened in any part of this thesis or any derived publication. Shorter summaries, here and elsewhere, are for orientation only and claim nothing beyond this wording.**

> Prior work has separately demonstrated concept-drift-aware adaptation of predictive intrusion-detection models; online and evolving fuzzy, belief-rule and other interpretable detectors, including rule growing, pruning, merging and recall; neuro-symbolic intrusion detection, including rule updates from external threat intelligence with an acceptance check and optional pruning; distillation of neural intrusion detectors into decision-tree or signature rules; validated, versioned and rollback-capable rule lifecycles; drift- or alarm-triggered regeneration of rule tables, including in programmable data planes; the decay, low productivity and rare purging of signature and filter rules in production; static hybrid models in which an interpretable rule layer covers part of the input and defers the rest to a black-box model; and, for model retraining, comparisons of drift-triggered and scheduled updating under delayed labels. Governed forgetting of symbolic authority in neurosymbolic systems has also been proposed conceptually, and built intrusion detectors already remove or down-weight rules by age or poor performance. However, there is no controlled empirical evidence for a hybrid flow-level network intrusion detector in which a validated symbolic rule layer shares decision authority with an adaptive neural detector on (1) how the rule layer's validity, and its fidelity to the adapting detector, decay rule by rule under concept drift with delayed labels, and what stale symbolic authority costs relative to the same adaptive detector alone; (2) which lifecycle operations (addition and refinement, demotion and retirement, reactivation) recover that cost, as established by counterfactual operator knockouts against a frozen-rule arm; (3) whether a drift signal adds value over a budget-matched schedule for maintaining a rule layer, as distinct from retraining a model; (4) how maintenance moves the hybrid along its accuracy–transparency trade-off over time; and (5) under what conditions fused rule authority helps rather than harms the adaptive detector. Each is assessed on a shared adaptive neural trajectory against a neural-only reference, a frozen-rule comparator and a budget-matched periodic comparator.

**Note on clause (2).** Amendment 1 (18 December 2026) adopted a fourth operator group, **confidence refresh** of retained rules. The gap sentence was deliberately left unchanged; the research questions and the design use four groups. §3.4.4 explains why.

The statement is long. Table 3.2 is a guide to its four sentences, and Figure 3.3 shows when it was changed. Neither replaces any part of it.

**Table 3.2 — The four sentences of the statement, and where each is unpacked (reading aid only; the statement prevails)**

| Sentence | Its job | Unpacked in |
|---|---|---|
| First | Concedes nine components to prior work | Table 3.3, K1 to K9 |
| Second | Concedes a tenth | Table 3.3, K10 |
| Third | Says what is missing, in five numbered clauses | Table 3.4 for its qualifiers; Table 3.5 for its clauses |
| Fourth | Names the conditions under which each clause is assessed | Table 3.4, last two rows |

**Figure 3.3 — The statement since its adoption, December 2026**

```mermaid
timeline
    title The governing gap statement since its adoption
    18 December 2026 : Adopted by the project owner : Amendment 1 adds an operator group to the design, statement left unchanged
    22 December 2026 : Amendment 4 adds one concession to the second sentence
    24 December 2026 : Amendment 9 adds one concession to the first sentence
```

---

## 3.4 Decomposition of the gap statement

### 3.4.1 The concession clause: what prior work has already done

The gap statement concedes ten components to prior work: nine in its first sentence (K1–K9) and one in its second (K10): that governed forgetting has been proposed conceptually, and that built detectors already remove rules. Each is credited in Chapter 2. Table 3.3 lists them with the representative works and states what each concession means for this thesis.

**Table 3.3 — The ten conceded components**

| # | Conceded component (gap wording) | Representative prior work (Chapter 2) | What this thesis therefore does **not** claim |
|---|---|---|---|
| K1 | Concept-drift-aware adaptation of predictive intrusion-detection models | Andresini et al. (2021a); Xavier et al. (2024); CARAVAN (Zhang et al., 2024); the drift-adaptive NIDS literature | That adapting a NIDS to drift is new |
| K2 | Online and evolving fuzzy, belief-rule and other interpretable detectors, including rule growing, pruning, merging and recall | pClass (Pratama et al., 2015); eT2Class (2016); eT2RFNN (2017); SPAFIS (2024); S3PAFES (2025); AMRules; the evolving fuzzy line surveyed by Škrjanc et al. (2019) | That rule growing, pruning, merging or reactivation is new |
| K3 | Neuro-symbolic intrusion detection, including rule updates from external threat intelligence with an acceptance check and optional pruning | Utsha et al. (2025) for the rule updates; Young & Ji (2025); DeepSense (Firouzi & Ghorbani, 2026) and RuleSense (Firouzi, Dadkhah, Molyneaux & Ghorbani, 2026); IDSForge (2026); others in Chapter 2 | That combining neural and symbolic components in a NIDS is new, or that updating its rules from threat intelligence is new |
| K4 | Distillation of neural intrusion detectors into decision-tree or signature rules | QuickSign (Guo et al., 2026); MEID (Fan et al., 2026) | That extracting rules from a neural NIDS is new |
| K5 | Validated, versioned and rollback-capable rule lifecycles | RuleGuild (Anser, Ekstedt & Johnson, 2026); Adaptive In-Network Random Forests (Zaganjori et al., EuroP4 '26); patent CN122496333B | That a validated, versioned rule lifecycle is new |
| K6 | Drift- or alarm-triggered regeneration of rule tables, including in programmable data planes | Xavier et al. (2024); COML-IDS (Golchin et al., 2024); Saqib, Elbiaze & Glitho (2025); LUCID (Lee et al., 2026); EuroP4 '26 | That drift-gated rule replacement is new |
| K7 | The decay, low productivity and rare purging of signature and filter rules in production | In production: Vermeer, van Eeten & Gañán (2022). Related: Katz & Livshits (2018; decay assumed in a simulation), Long & Evans (2026) and Dhananjeyan & Kumaran (2026; edits in public repositories), Asad, Adhikari & Gashi (2024; rule sets compared on labelled captures) | That rules decay is a new observation |
| K8 | Static hybrid models in which an interpretable rule layer covers part of the input and defers the rest to a black-box model | Wang & Lin (2021); Frost et al. (2024) | That a coverage-based transparency measure or a hybrid rule/black-box model is new |
| K9 | For model retraining, comparisons of drift-triggered and scheduled updating under delayed labels | Simonetto et al. (2025); Sadeghian et al. (2026); Ceschin et al. (2024; with against without a drift detector, no scheduled arm); Dasari (2026); Yang & Mathioudakis (2026, no label delay) | That comparing triggers and schedules is new |
| K10 | Governed forgetting of symbolic authority in neurosymbolic systems, proposed conceptually; removal or down-weighting of rules by age or poor performance, in built intrusion detectors | Shahzad (2026) for the concept; Li et al. (2022), Shanthini et al. (2026), Manimekalai & Lavanya (2025), Mittal (2024) and Muruganandham et al. (2026) for built detectors (§2.11.2.3) | That the *idea* of governing symbolic authority over time is new, or that removing rules in an intrusion detector is new |

### 3.4.2 The gap clause: every qualifier and what it excludes

The third and fourth sentences state what is missing. **Every qualifier in them is part of the novelty boundary.** Each marks a border with prior work: without it, the corresponding element is already occupied by the work named in Table 3.4, and the claim as a whole would be broader than the evidence supports. Table 3.4 lists the qualifiers, their exact meaning in this thesis, and what happens without them.

**Table 3.4 — The qualifiers of the gap clause**

| Qualifier (exact words) | Meaning in this thesis | Prior work that occupies the claim **without** this qualifier |
|---|---|---|
| "no controlled empirical evidence" | An **evidence** claim, bounded by six search rounds and a seventh that opened works left unread (Chapter 2). The rounds missed at least one relevant paper (§2.1.11.1). It does not claim that no related *system* exists, and it is not a proof of non-existence | Systems with every listed ingredient exist (K1–K10) |
| "hybrid" | Both a neural detector and a rule layer take part in decisions | Rule-only evolving detectors (K2); neural-only adaptive detectors (K1) |
| "flow-level network intrusion detector" | The detector classifies network flow records as benign or attack | Alert-level triage (Visman, 2026); device-telemetry IIoT detection (DeepSense); device-type classification (LUCID); 6G resource management (LL-NS-XAI) |
| "validated symbolic rule layer" | Rules enter decisions only after passing an acceptance gate on held-out evidence | Rule tables regenerated without validation (some data-plane work) |
| "**shares decision authority**" | On resolved-covered rows the decision is a fusion of neural and rule scores. The rule layer **changes decisions**; it is not a post-hoc explanation | Distilled rules that only explain the neural decision (MEID) or run beside it as a separate signature set (QuickSign), rather than sharing authority with it; rules that *are* the whole detector (data-plane trees) |
| "**adaptive** neural detector" | The neural detector itself is updated over time in response to drift | COML-IDS, whose shared detector is **fixed**; Utsha et al. (2025), whose rules are updated beside a **fixed** encoder |
| "validity, and its fidelity to the adapting detector" | Two distinct per-rule quality measures: correctness against matured labels, and agreement with the current detector | Activity-based decay studies (firing, alerts, edits: K7) |
| "decay rule by rule" | Measured per rule and per window, not only in aggregate | LUCID's aggregate anchor-versus-non-anchor accuracy split |
| "under concept drift with **delayed labels**" | Labels mature after a fixed delay; validity uses only matured labels | Studies with immediate labels (most data-plane work; LUCID) |
| "what stale symbolic authority costs relative to the **same adaptive detector alone**" | The comparator for cost is the neural-only arm on the **same** trajectory | Comparisons against a different or static detector |
| "lifecycle operations … recover that cost" | The object is the *recovery* attributable to each operation group | Ablations that remove one operation at a time with no frozen baseline |
| "**counterfactual operator knockouts against a frozen-rule arm**" | Every subset of operation groups is switched off, on the same trajectory, with the empty set equal to frozen rules | Single-operator ablations (eT2RFNN, S3PAFES, SSF) |
| "a drift signal adds value over a **budget-matched schedule**" | Same cap of maintenance opportunities, same evidence rule; only timing, and hence possibly the realised number, differs | Comparisons without budget matching (Sadeghian et al., 2026; CARAVAN) |
| "for maintaining a **rule layer**, as distinct from retraining a model" | The unit maintained is the rule layer; the neural trajectory is identical across the compared arms | Model-retraining trigger studies (K9) |
| "accuracy–transparency trade-off **over time**" | Per-window trajectories of detection and coverage | Static trade-offs (K8) |
| "under what conditions fused rule authority helps rather than harms" | The sign of the hybrid-versus-neural difference, across moderators | Cormack & Lynam (2007), in spam filtering, with frozen rules |
| "on a **shared adaptive neural trajectory**" | One neural trajectory per scenario and seed, computed once and read by every arm | Designs in which rules and model are trained or updated together, so effects cannot be separated (IDSForge; Visman) |
| "against a neural-only reference, a frozen-rule comparator and a budget-matched periodic comparator" | All three comparators are present in every scenario | Designs lacking any one of them (every closest neighbour lacks at least one; Chapter 2, §2.13) |

### 3.4.3 From the words of the gap to a number

A gap statement is only unambiguous if each of its clauses leads to one quantity that can be computed. Table 3.5 makes that translation for the five numbered clauses. Reading a row from left to right gives the complete path from the adopted wording to the number that will be reported.

**Table 3.5 — Each clause of the gap, translated into its estimands**

| Clause (exact words) | RQ | Compared arms | Quantity reported | What must be true for the comparison to be fair |
|---|---|---|---|---|
| (1) "how the rule layer's validity, and its fidelity to the adapting detector, decay rule by rule under concept drift with delayed labels, and what stale symbolic authority costs relative to the same adaptive detector alone" | RQ1 | F against N | Trajectories of $`V_r(w)`$ and $`F_r(w)`$; the difference-in-differences $`\Delta_1`$ | Same neural trajectory; same boundary; only matured labels; the cost of fusing *fresh* rules would not itself have changed after the boundary (an assumption) |
| (2) "which lifecycle operations (addition and refinement, demotion and retirement, reactivation) recover that cost, as established by counterfactual operator knockouts against a frozen-rule arm" | RQ2 | All 16 coalitions, from F to M-drift | Shapley value $`\varphi_g`$ of each group; $`\Delta_2`$ | Same evidence generated in every arm; only publication differs |
| (3) "whether a drift signal adds value over a budget-matched schedule for maintaining a rule layer, as distinct from retraining a model" | RQ3 | M-drift against M-per | $`\Delta_3`$, judged against an equivalence margin | Same cap, same evidence rule, same neural trajectory |
| (4) "how maintenance moves the hybrid along its accuracy–transparency trade-off over time" | RQ4 | Each maintained arm against F | Two signed areas: MCC and coverage | Same windows |
| (5) "under what conditions fused rule authority helps rather than harms the adaptive detector" | RQ5 | M-drift against N, across factor levels | $`\Delta_5`$ and its variation | Same neural trajectory within each level |

**Figure 3.4 — Anatomy of the gap statement**

```mermaid
flowchart TB
    G["Governing gap statement (§3.3)"] --> A["Concession:<br/>ten components, K1 to K10<br/>(Table 3.3)"]
    G --> B["System: hybrid, flow-level, validated rules,<br/>shared authority, adaptive neural detector"]
    G --> C["Setting: concept drift,<br/>delayed labels"]
    G --> D["Five open clauses"]
    G --> E["Conditions of evidence:<br/>shared trajectory, neural-only, frozen-rule<br/>and budget-matched comparators"]
    D --> D1["(1) staleness and cost"]
    D --> D2["(2) operations"]
    D --> D3["(3) trigger or schedule"]
    D --> D4["(4) trade-off"]
    D --> D5["(5) help or harm"]
    B & C & E --> Q["All of these qualify<br/>every one of the five clauses"]
```

### 3.4.4 The four operator groups

The gap statement names three lifecycle operation groups. The research questions and the design use **four**. Amendment 1 adopted the fourth group, after the gap wording was fixed, for a structural reason.

**Table 3.6 — Operator groups**

| Group | Gap wording | What it publishes | Why it is a separate group |
|---|---|---|---|
| G_add | "addition and refinement" | New rules; refinements of existing rules; merges; cross-class replacements; conflict relations; the outcomes of re-evaluating rules against each other | Learning new symbolic knowledge |
| G_wd | "demotion and retirement" | Withdrawal of active rules that fail validation, first by demotion and then by retirement | Removing stale authority and handing rows back to the neural detector |
| G_re | "reactivation" | Return of demoted or retired rules that re-validate | Recall of knowledge that became valid again (recurring drift) |
| G_cr | *(added by Amendment 1)* | Updating the confidence score of retained rules | Without it, switching every group off does not reproduce the frozen-rule arm, so the knockout design would have no valid baseline. Refreshing confidence also has a publishable effect of its own that belongs to none of the other three groups |

---

## 3.5 Formal statement of the problem

### 3.5.1 Data stream and labels

Let a scenario be a time-ordered stream of flow records

```math
\mathcal{S} = \big( (x_t, y_t) \big)_{t=1}^{T}, \qquad x_t \in \mathbb{R}^{d}, \quad y_t \in \{0, 1\},
```

where $`y_t = 1`$ denotes an attack. Time $`t`$ is **logical time**, the row index (Amendment 2, S6). The label $`y_t`$ is **released** at time $`t + L`$, where $`L`$ is the label latency, in rows. At time $`t`$, the set of **matured labels** is $`\{ y_u : u + L \le t \}`$.

A scenario has an evaluator-only **boundary** $`b`$ where its controlled change begins. (This holds for SC1–SC4, SC6 and SC7. In the independent dataset SC5, nobody controls the change. Its boundary is the first hour with an attack type not seen before, §4.9.3.) The **pre region** is $`\{t < b\}`$ and the **post region** is $`\{t \ge b\}`$. For a gradual shift, $`b`$ is the start of the ramp. The boundary is never available to any detector, scheduler, updater or operator.

Figure 3.5 shows what follows for the information at hand at row *t*. The newest L rows are still unlabelled.

**Figure 3.5 — What the system can know at row t, with label latency L (schematic)**

```mermaid
flowchart LR
    A["Rows up to t − L<br/>features and labels known<br/>(matured labels)"] --> B["Rows t − L + 1 to t<br/>features known,<br/>labels still to come"]
    B --> C["Rows after t<br/>nothing known"]
    B -. "each label is released<br/>L rows after its row" .-> A
```

*The boundary b is not drawn, because no part of the system sees it. Only the evaluator does.*

### 3.5.2 Neural detector

The neural detector is a parametric model $`f_\theta : \mathbb{R}^d \to [0, 1]`$ giving the neural probability of attack $`p_N(x) = f_\theta(x)`$. Its parameters change over time, $`\theta_t`$, piecewise constant between **neural updates**. Updates are triggered by a supervised error monitor on matured labels. The deployed neural decision is $`\hat{y}^{N}_t = \mathbb{1}[p_N(x_t) \ge \tau_N]`$. The sequence $`(\theta_t)_{t=1}^{T}`$ is the **neural trajectory**. It is computed once per scenario and seed, without any rule layer, and fixed.

Figure 3.6 shows the loop that produces the trajectory. The parameters change only at a neural update. A signal of the monitor leads to one update, and to one planned follow-up later (§4.4.2). In between they stay as they are.

**Figure 3.6 — How the neural trajectory arises, row by row**

```mermaid
flowchart LR
    P["Parameters in force, θ_t"] --> Y["Neural probability p_N(x_t),<br/>and decision at threshold τ_N"]
    Y --> M{"Error monitor, reading<br/>matured labels: signal?"}
    M -- "No, and no follow-up due:<br/>same parameters" --> N["Next row"]
    M -- "Yes, or a planned<br/>follow-up is due" --> U["Neural update:<br/>new parameters"]
    U --> N
    N --> P
    P -. "recorded for every row" .-> S["Neural trajectory:<br/>one per scenario and seed, fixed"]
```

*Simplified: a signal in the waiting time after an update acts when that time ends, and a signal with fewer than 2,000 labelled rows is dropped (study protocol, §5.2).*

### 3.5.3 Rules and rule layer

A **rule** $`r`$ is a triple $`(\mathrm{cond}_r, c_r, q_r)`$:
- $`\mathrm{cond}_r(x) = \bigwedge_{k=1}^{m_r} \big( x_{j_k} \,\square_k\, a_k \big)`$ is a conjunction of $`m_r \le 4`$ axis-aligned conditions, with $`\square_k \in \{\le, >\}`$;
- $`c_r \in \{0, 1\}`$ is the rule's class;
- $`q_r \in [0, 1]`$ is its confidence.

The **rule layer** at time $`t`$ is the set $`\mathcal{R}_t`$ of **active** rules. The cover of a row is

```math
\mathrm{Cov}_t(x) = \{ r \in \mathcal{R}_t : \mathrm{cond}_r(x) \text{ is true} \}.
```

A row is **resolved-covered** if $`\mathrm{Cov}_t(x) \neq \emptyset`$ and all rules in it share the same class. If rules of different classes cover it, the rule layer **abstains**. The symbolic score $`p_R(x) \in [0,1]`$ is derived from the classes and confidences of the covering rules. In the protocol, the most confident covering rule is used. Its confidence $`c`$ gives $`u = (c - 0.5)/0.5`$, limited to $`[0,1]`$, and the score is $`\tau + (1-\tau)u`$ for an attack rule and $`\tau - \tau u`$ for a benign rule, where $`\tau`$ is the decision threshold (study protocol, §5.6).

Figure 3.7 shows the parts and how they nest.

**Figure 3.7 — The parts of a rule layer**

```mermaid
classDiagram
    class RuleLayer {
        set of active rules at row t
        abstains if covering rules disagree
    }
    class Rule {
        rule class, benign or attack
        confidence, from 0 to 1
    }
    class Condition {
        one flow feature
        comparison, at most or greater than
        one threshold
    }
    RuleLayer o-- Rule : contains
    Rule *-- Condition : conjunction of at most four
```

### 3.5.4 Hybrid decision

For fusion weight $`\lambda \in [0, 1]`$ (primary value 0.5), the hybrid score and decision are

```math
s_t =
\begin{cases}
\lambda \, p_N(x_t) + (1 - \lambda) \, p_R(x_t) & \text{if } x_t \text{ is resolved-covered by } \mathcal{R}_t,\\[2pt]
p_N(x_t) & \text{otherwise,}
\end{cases}
\qquad
\hat{y}_t = \mathbb{1}[ s_t \ge \tau_\lambda ],
```

where $`\tau_\lambda`$ is fixed on development data before the stream. The frozen design uses one value, $`\tau_\lambda = \tau_N`$, for every $`\lambda`$. Rows in the first case are **decided with rule authority**. Setting $`\lambda = 1`$ gives the neural-only detector $`N`$, whose threshold is $`\tau_1 = \tau_N`$.

Table 3.7 lists the three cases a row can fall into.

**Table 3.7 — How the cover of a row settles its score**

| Rules covering the row | What the rule layer does | Hybrid score | Decided with rule authority? |
|---|---|---|---|
| None | Says nothing | Neural probability | No |
| One or more, all of one class | Gives a symbolic score | Weighted sum of the neural probability and the symbolic score | Yes |
| Rules of both classes | Abstains | Neural probability | No |

### 3.5.5 Maintenance policy

A **maintenance policy** $`\pi`$ decides two things:
- **when** a rule-maintenance opportunity opens: never; at drift-signal events; on a fixed schedule;
- **which** lifecycle transitions may be published: a subset $`S \subseteq G = \{G_{add}, G_{wd}, G_{re}, G_{cr}\}`$.

All opportunities in all maintained arms use one **common evidence rule**, so policies differ only in timing and in the permitted transitions. The one exception is $`M`$-reb, which replaces the whole layer instead of maintaining it. Each arm has a cap of four opportunities per stream, or twelve in the longer SC5 (study protocol 1.4, §§2, 4 and 5.4). Applied to the fixed neural trajectory and the initial rule layer $`\mathcal{R}_0`$, a policy yields a rule-layer trajectory $`(\mathcal{R}^{\pi}_t)`$ and a decision sequence $`(\hat{y}^{\pi}_t)`$.

**Table 3.8 — The arms as maintenance policies**

| Arm | When opportunities open | Permitted groups $`S`$ | Role |
|---|---|---|---|
| $`N`$ | — (no rule layer; $`\lambda = 1`$) | — | Neural-only reference |
| $`F`$ | never | $`\emptyset`$ | Frozen-rule comparator |
| $`M`$-drift | at events of the shared supervised drift monitor | $`G`$ (all four) | Primary maintained arm |
| $`M`$-per | equally spaced logical clocks, as many as the cap allows (four; twelve in SC5), with a random phase per seed | $`G`$ | Budget-matched schedule |
| $`K\text{-}S`$ | as $`M`$-drift | each non-empty proper subset $`S \subset G`$ (14 arms) | Counterfactual knockouts |
| $`M`$-lag | 10,000 rows after each opened $`M`$-drift opportunity | $`G`$ | Secondary: separates timing by the signal from immediacy after a neural update |
| $`M`$-lf | at events of the label-free input-shift monitor | $`G`$ | Secondary: another trigger signal |
| $`M`$-reb | as $`M`$-drift | does not apply: the whole layer is replaced by the candidates that passed the gate | Secondary: maintaining single rules against distilling a new layer each time |

By construction, $`K\text{-}\emptyset \equiv F`$ and $`K\text{-}G \equiv M`$-drift.

Table 3.9 places the arms on the two decisions that define a policy. Reading along the second row gives RQ2, and comparing the last cells of the second and third rows gives RQ3.

**Table 3.9 — The rule-layer arms by timing and by permitted groups**

| When opportunities open | No group may publish | Some groups may publish | All four groups may publish |
|---|---|---|---|
| Never | F | — | — |
| At events of the supervised drift monitor | Equal to F | The 14 knockouts K-S | M-drift |
| On the schedule | — | — | M-per |
| 10,000 rows after each opened M-drift opportunity | — | — | M-lag |
| At events of the label-free monitor | — | — | M-lf |

*A dash marks a combination that has no arm in the design. N has no rule layer, and M-reb replaces the whole layer instead of publishing by group, so neither has a place in the grid.*

### 3.5.6 Constructs

**Matthews correlation coefficient** over a set of rows, from the confusion counts:

```math
\mathrm{MCC} = \frac{TP \cdot TN - FP \cdot FN}{\sqrt{(TP+FP)(TP+FN)(TN+FP)(TN+FN)}}.
```

The expression is undefined when a window contains only one true class or one predicted class. In the frozen protocol, a window with one true class is NA, and a window with both true classes but one predicted class scores 0.

**Wilson lower bound.** For $`k`$ successes in $`n`$ trials, with $`\hat{p} = k/n`$ and one-sided $`z = 1.645`$:

```math
\mathrm{WL}(k, n) = \frac{\hat{p} + \frac{z^2}{2n} - z\sqrt{\frac{\hat{p}(1-\hat{p})}{n} + \frac{z^2}{4n^2}}}{1 + \frac{z^2}{n}}.
```

The Wilson upper bound $`\mathrm{WU}(k, n)`$ takes $`+z`$ in place of $`-z`$.

**Per-rule validity in window $`w`$.** Let $`C_r(w)`$ be the rows rule $`r`$ covered in window $`w`$. Their labels have all matured one label latency after the window ends, and validity is dated to that row (Amendment 3). It is the evaluator's measure; no arm reads it. Then

```math
V_r(w) = \mathrm{WL}\big( \left\lvert \{ t \in C_r(w) : y_t = c_r \} \right\rvert,\; |C_r(w)| \big).
```

**Per-rule fidelity in window $`w`$.** Let $`D_r(w)`$ be all rows rule $`r`$ covered in window $`w`$. Then

```math
F_r(w) = \mathrm{WL}\big( \left\lvert \{ t \in D_r(w) : \hat{y}^{N}_t = c_r \} \right\rvert,\; |D_r(w)| \big),
```

using the neural decision deployed and stored at row $`t`$.

**Rule state.** With validity threshold $`\nu`$ and fidelity threshold $`\phi`$ (values of the frozen protocol: $`\nu = 0.80`$ for attack rules, $`\nu = 0.98`$ for benign rules at 10% attacks, and $`\phi = 0.90`$), and a minimum of 25 covered rows:
- a rule is *valid* if $`V_r(w) \ge \nu`$, *invalid* if the Wilson upper bound is below $`\nu`$, and *indeterminate* otherwise;
- *faithful*, *unfaithful* and *indeterminate* follow by the same construction against $`\phi`$;
- below the minimum support, the state is NA.

The two classes need different bars because, at 10% attacks, a benign rule that covers all traffic is already 90% precise. A bar of 0.80 could never show such a rule to be stale.

Crossing the two gives the four determinate states of Table 1.9.

Figure 3.8 shows how the state is read off the two Wilson bounds, here for validity.

**Figure 3.8 — How a rule is classified in one window, for validity**

```mermaid
flowchart TD
    A["Rule r in window w"] --> B{"At least 25<br/>covered rows?"}
    B -- "No" --> NA["NA"]
    B -- "Yes" --> C{"Wilson lower bound<br/>at or above the bar ν?"}
    C -- "Yes" --> V["Valid"]
    C -- "No" --> D{"Wilson upper bound<br/>below the bar ν?"}
    D -- "Yes" --> I["Invalid"]
    D -- "No" --> X["Indeterminate"]
```

*Fidelity follows the same path, with agreement in place of correctness and the threshold φ in place of ν. The end points are then faithful, unfaithful, indeterminate and NA.*

**Coverage**, the transparency measure, over a set of rows $`W`$:

```math
\mathrm{Coverage}(W) = \frac{1}{|W|} \sum_{t \in W} \mathbb{1}[\, x_t \text{ decided with rule authority} \,].
```

**Macro correct symbolic coverage (MCSC).** For class $`c \in \{0, 1\}`$, let $`\mathrm{CSC}_c`$ be the share of rows with $`y_t = c`$ that receive a resolved, *correct* symbolic prediction. Uncovered, abstained and symbolically wrong rows count as zero. Then

```math
\mathrm{MCSC} = \tfrac{1}{2}\big( \mathrm{CSC}_0 + \mathrm{CSC}_1 \big).
```

Figure 3.9 follows one row through this measure. There are three ways to count as zero, and only one way to count as one.

**Figure 3.9 — How one row counts toward MCSC**

```mermaid
flowchart LR
    A["Row of true class c"] --> B{"Covered by an<br/>active rule?"}
    B -- "No" --> Z["Counts 0"]
    B -- "Yes" --> C{"All covering rules<br/>of one class?"}
    C -- "No: abstention" --> Z
    C -- "Yes" --> D{"Is it the<br/>true class?"}
    D -- "No" --> Z
    D -- "Yes" --> O["Counts 1"]
    O --> S["Share within each class,<br/>then the mean of the two classes"]
    Z --> S
```

**Shapley value of operator group $`g`$** (Shapley, 1953), where $`v(S)`$ is a post-region outcome (MCC or MCSC) of arm $`K\text{-}S`$:

```math
\varphi_g = \sum_{S \subseteq G \setminus \{g\}} \frac{|S|! \, (|G| - |S| - 1)!}{|G|!} \Big[ v(S \cup \{g\}) - v(S) \Big], \qquad |G| = 4.
```

Table 3.10 puts the constructs of this section side by side.

**Table 3.10 — The constructs: what each is measured on, what it compares, and what it answers**

| Construct | Measured on | Compares | Question |
|---|---|---|---|
| MCC | A set of rows, per arm | The arm's decisions with the true labels | How good is detection? |
| Validity | One rule in one window | The rule's class with the true labels, on the rows it covers | Is the rule right about the traffic? |
| Fidelity | One rule in one window | The rule's class with the stored neural decisions, on the rows it covers | Does the rule agree with the detector? |
| Rule state | One rule in one window | Both Wilson bounds with the thresholds ν and φ | Is the rule stale, and in which way? |
| Coverage | A set of rows, per arm | Nothing: it counts the rows decided with rule authority | How large is the rule-decided share? |
| MCSC | A set of rows, per arm | Resolved symbolic predictions with the true labels, class by class | How much of each class do the rules get right? |
| Shapley value | One operator group | A post-region outcome over all 16 coalitions | How much of the recovery is credited to the group? |

### 3.5.7 The problem, formally

For each scenario, with seeds as the inferential unit and every quantity a paired within-seed difference averaged over seeds, the thesis estimates the quantities of Table 3.11. Where a scenario is repeated on further streams (§4.9.6), the stream is the unit there, because the seeds of one stream share all its rows (Amendment 10).

**Table 3.11 — The formal estimands**

| Sub-problem | Estimand | Hypothesis test |
|---|---|---|
| P1 (RQ1) | $`\Delta_1 = [\mathrm{MCC}(N) - \mathrm{MCC}(F)]_{\text{post}} - [\mathrm{MCC}(N) - \mathrm{MCC}(F)]_{\text{pre}}`$, together with the trajectories of $`V_r(w)`$, $`F_r(w)`$ and the rule states | H1: two-sided; a positive $`\Delta_1`$ is expected |
| P2 (RQ2) | $`\Delta_2 = \varphi_{G_{wd}} - \varphi_{G_{add}}`$ for post-region MCC; the same for MCSC | HR: is there a recovery, $`\mathrm{MCC}(M\text{-drift}) - \mathrm{MCC}(F) > 0`$? H2, H2m: two-sided, with a conjunctive claim rule for "dominance" in MCC |
| P3 (RQ3) | $`\Delta_3 = \mathrm{MCC}(M\text{-drift}) - \mathrm{MCC}(M\text{-per})`$, post region; the same for MCSC | H3: equivalence within ±0.03 MCC (TOST); H3m: equivalence within ±0.05 MCSC |
| P4 (RQ4) | The area between the per-window MCC trajectories of each arm and of $`F`$, and the same for coverage, post region | Estimation only, with a joint 95% bootstrap region over seeds |
| P5 (RQ5) | $`\Delta_5 = \mathrm{MCC}(M\text{-drift}) - \mathrm{MCC}(N)`$, post region, and its variation across moderators | H5: two-sided |

**Table 3.12 — Notation used in the formal statement**

| Symbol | Meaning |
|---|---|
| $`x_t,\, y_t`$ | Flow record at row $`t`$ and its true label (1 = attack) |
| $`L`$ | Label latency in rows |
| $`b`$ | Boundary where the controlled change begins (evaluator only) |
| $`f_\theta,\, \theta_t`$ | Neural detector and its parameters at row $`t`$ |
| $`p_N(x),\, \hat{y}^N_t`$ | Neural probability; deployed neural decision |
| $`\mathcal{R}_t`$ | Active rules at row $`t`$ |
| $`\mathrm{cond}_r,\, c_r,\, q_r`$ | Conditions, class and confidence of rule $`r`$ |
| $`p_R(x)`$ | Symbolic score of a resolved-covered row |
| $`\lambda`$ | Weight of the neural score in the fusion |
| $`s_t,\, \tau_\lambda,\, \hat{y}_t`$ | Hybrid score, threshold and decision |
| $`G,\, S`$ | Set of all four operator groups; a subset that is switched on |
| $`\pi`$ | Maintenance policy |
| $`w`$ | Evaluation window |
| $`V_r(w),\, F_r(w)`$ | Validity and fidelity of rule $`r`$ in window $`w`$ |
| $`\nu,\, \phi`$ | Validity and fidelity thresholds |
| $`v(S)`$ | Outcome of the arm in which the groups in $`S`$ are on |
| $`\varphi_g`$ | Shapley value of group $`g`$ (not to be confused with the threshold $`\phi`$) |
| $`\Delta_1, \Delta_2, \Delta_3, \Delta_5`$ | Estimands of RQ1, RQ2, RQ3 and RQ5 |

**Figure 3.10 — The formal problem as a pipeline**

```mermaid
flowchart LR
    S["Scenario stream S<br/>(x_t, y_t), t = 1..T<br/>boundary b (evaluator only)"] --> A["Phase A (once per seed)<br/>neural trajectory θ_t<br/>with delayed labels (latency L)"]
    A --> B0["Arm N<br/>λ = 1"]
    A --> B1["Arm F<br/>R₀ frozen"]
    A --> B2["Arm M-drift<br/>all groups, drift-timed"]
    A --> B3["Arm M-per<br/>all groups, scheduled"]
    A --> B4["14 knockout arms K-S"]
    A --> B5["Secondary arms<br/>M-lag, M-lf, M-reb"]
    B0 & B1 & B2 & B3 & B4 & B5 --> O["Per-window outcomes<br/>MCC, coverage, MCSC,<br/>V_r(w), F_r(w), states"]
    O --> E["Paired, seed-level<br/>estimands Δ₁ … Δ₅"]
```

### 3.5.8 What follows from the definitions alone

Some statements about the hybrid need no experiment, because they follow from the definitions. It is important to know which, so that none of them is later reported as a finding. Two idealising conditions are used:
- **(i) Common threshold:** $`\tau_\lambda = \tau_N = \tau`$.
- **(ii) Score on the rule's side:** a resolved attack rule gives $`p_R(x) \ge \tau`$, and a resolved benign rule gives $`p_R(x) \le \tau`$. (Both are equal to $`\tau`$ only for a rule with a confidence of 0.5 or less.)

The design is built so that both conditions hold (protocol 1.4); consequence 3 and the note after it say why that was necessary.

**Property 1 (agreement changes nothing).** Under (i) and (ii), if the class of the covering rules equals the neural decision, then the hybrid decision equals the neural decision. *Reason:* both scores lie on the same side of $`\tau`$, and so does any weighted average of them that gives the detector some weight ($`\lambda > 0`$).

**Property 2 (only disagreement can change a decision).** Under (i) and (ii), the hybrid differs from the neural detector only on covered rows where rule and detector disagree, and there only if the rule is strong enough. For an attack decision overruled by a benign rule, the condition is, for $`\lambda < 1`$,

```math
\lambda\, p_N(x) + (1-\lambda)\, p_R(x) < \tau
\quad\Longleftrightarrow\quad
p_R(x) < \frac{\tau - \lambda\, p_N(x)}{1-\lambda} .
```

**Property 3 (every changed decision is either help or harm).** The task is binary, so where rule and detector disagree exactly one of them is right. Let $`B`$ be the number of changed decisions on which the rule is right, and $`H`$ the number on which it is wrong. Under (i) and (ii),

```math
n_{\text{correct}}(\text{hybrid}) - n_{\text{correct}}(N) = B - H .
```

Harmful authority acts through $`H`$ and protective authority through $`B`$. $`H`$ also contains errors of *fresh* rules, since even a rule with a precision of 0.90 is wrong on one row in ten. Only the *increase* in harm after a drift bears on staleness. (The identity is for counts of correct decisions. MCC is not additive in this way, so it is not an identity for $`\Delta_1`$ or $`\Delta_5`$.)

**Property 4 (recovery is shared out exactly).** The Shapley values of the four groups add up to the whole difference between the maintained and the frozen arm:

```math
\sum_{g \in G} \varphi_g = v(G) - v(\emptyset) = v(M\text{-drift}) - v(F) .
```

**Property 5 (identical rules, identical decisions).** Two rule-layer arms with the same neural trajectory, the same initial rules and the same $`\lambda`$ share the same threshold and the same neural score. They can decide differently only on rows where their active rules give a different resolved cover or a different symbolic score. Rows on which the active rules act identically in both arms therefore contribute no differing decision.

Table 3.13 sums up the five properties.

**Table 3.13 — The five properties, and what each rules out**

| # | Property | Stated under (i) and (ii)? | What it rules out |
|---|---|---|---|
| 1 | Agreement changes nothing | Yes | A changed decision on a row where rule and detector agree |
| 2 | Only disagreement can change a decision | Yes | A changed decision on an uncovered row, or by a rule too weak to cross the threshold |
| 3 | Every changed decision is either help or harm | Yes | A changed decision that is neutral. The identity holds for counts, not for MCC |
| 4 | Recovery is shared out exactly | No | Recovery that no operator group is credited with |
| 5 | Identical rules, identical decisions | No | Different decisions of two rule-layer arms on rows where their active rules act identically |

**Figure 3.11 — The fate of one row under conditions (i) and (ii)**

```mermaid
flowchart TD
    A["Row x_t"] --> B{"Resolved-covered?"}
    B -- No --> N1["Hybrid = neural decision"]
    B -- Yes --> C{"Rule class equals<br/>neural decision?"}
    C -- Yes --> N2["Hybrid = neural decision<br/>(Property 1)"]
    C -- No --> D{"Does the fused score<br/>cross the threshold?"}
    D -- No --> N3["Hybrid = neural decision:<br/>the rule is outvoted"]
    D -- Yes --> E{"Is the rule right?"}
    E -- Yes --> P["Help: counted in B<br/>(protective authority)"]
    E -- No --> H["Harm: counted in H<br/>(harmful authority)"]
    classDef good fill:#e6f4ea,stroke:#137333,color:#202124
    classDef bad fill:#fdecea,stroke:#c5221f,color:#202124
    class P good
    class H bad
```

**How strong is a rule?** Property 2 fixes how far a rule can overrule the detector at each weight. Table 3.14 evaluates the most extreme case, a rule with a symbolic score of 0 or 1, at a common threshold of 0.5.

**Table 3.14 — Reach of rule authority at each weight (calculated; common threshold 0.5, maximally confident rule)**

| $`\lambda`$ (neural weight) | A benign rule can overrule an attack decision up to a neural probability of | An attack rule can overrule a benign decision down to a neural probability of |
|---|---|---|
| 0.5 | 1.00 (any value below it) | 0.00 (any value) |
| 0.7 | 0.71 | 0.29 |
| 0.9 | 0.56 | 0.44 |

At $`\lambda = 0.5`$ and a threshold of 0.5, a fully confident rule can overrule the detector however sure the detector is, short of absolute certainty. At another threshold only one kind of rule can: the benign rule above 0.5, the attack rule below it. In the study, the threshold differed from seed to seed, and this mattered (§7.2.2). At a weight of 0.9, a rule can overrule the detector only when the detector is nearly undecided. The factor levels of $`\lambda`$ therefore span the range from *equal authority* to *tie-breaker*.

Figure 3.12 draws Table 3.14. The gap between the lines is the range of neural probabilities at which a fully confident rule of the other class can overrule the detector.

**Figure 3.12 — The reach of a fully confident rule narrows as the neural weight grows (calculated; values of Table 3.14)**

```mermaid
%%{init: {"themeVariables": {"xyChart": {"plotColorPalette": "#3b82d0, #d9622b, #4c9a6a"}}}}%%
xychart-beta
    title "Reach of a fully confident rule, common threshold 0.5"
    x-axis ["λ = 0.5", "λ = 0.7", "λ = 0.9"]
    y-axis "Neural probability" 0 --> 1
    line [1.00, 0.71, 0.56]
    line [0.00, 0.29, 0.44]
```

*Upper line: how high the neural probability can be and still be overruled by a benign rule. Lower line: how low it can be and still be overruled by an attack rule.*

**What this means for the four states.** The states of Table 1.9 limit how *often* a rule and the detector disagree. They do not settle who is right when they do, because validity is measured over all covered rows and help or harm arises only on the rows of disagreement. If every disagreement changes the decision, the net effect on the rows of one rule is

```math
B - H = n \left( \mathrm{acc}_{\text{rule}} - \mathrm{acc}_{\text{detector}} \right),
```

where $`n`$ is the number of its covered rows and the accuracies are measured on them. A rule therefore helps where it is *more accurate than the detector*, whatever its state.

**Table 3.15 — The four rule states and their possible effect on decisions, relative to the neural detector alone (under conditions (i) and (ii); thresholds of the frozen protocol)**

| State | How often rule and detector disagree | Possible effect on decisions |
|---|---|---|
| Valid and faithful | On about one covered row in ten at most | Small in either direction: the rule mainly supplies an account, not a correction |
| Valid but unfaithful | Often | **Can help**, if the detector is less accurate on these rows. Can still harm, if the detector is better still |
| Faithful but invalid | On about one covered row in ten at most | Usually small in either direction. But a benign rule is invalid below 98% correct, so rule and detector can also be right together on 97% of the rows, and the few disagreements can hold a whole attack family. In SC4 this state did the greatest harm in the main scenarios (§7.2.3) |
| Invalid and unfaithful | Often | **Can harm**, if the detector is more accurate on these rows. Can still help, if the detector is worse still |

**Table 3.16 — Why the state alone does not decide the sign (invented numbers; 1,000 covered rows; every disagreement changes the decision)**

| State | Rule correct | Rule agrees with detector | Detector correct | Help $`B`$ | Harm $`H`$ | Net |
|---|---|---|---|---|---|---|
| Valid but unfaithful | 850 | 800 | 650 | 200 | 0 | +200 |
| Valid but unfaithful | 850 | 850 | 1,000 | 0 | 150 | −150 |
| Invalid and unfaithful | 600 | 600 | 1,000 | 0 | 400 | −400 |
| Invalid and unfaithful | 700 | 500 | 200 | 500 | 0 | +500 |
| Faithful but invalid | 750 | 930 | 820 | 0 | 70 | −70 |

The second and fourth rows are the counter-intuitive ones. They show why the thesis measures the *cost* of rule authority directly and does not infer it from rule states.

Three consequences are carried into the design.

1. **Invalidity alone does not cost anything relative to the detector.** A rule that is wrong exactly where the detector is wrong changes no decision; what counts is whether the detector is the more accurate of the two. The cost of staleness is therefore expected to appear mainly when the detector has learned something that the rule has not, that is, *after* neural adaptation. This sharpens RQ1: its two measures are not alternatives but jointly determine where a cost can arise.
2. **Part of the RQ5 expectation is true by definition.** At the level of single rows, a rule can only help where it disagrees with the detector and is right. What remains empirical is how often such rows occur, whether help outweighs harm, and whether a rule's *state in the previous window* predicts it. Only the empirical part may be reported as a finding.
3. **All arms must share one threshold.** Suppose $`\tau_\lambda`$ were selected separately for each $`\lambda`$, as an earlier draft had it. Where a neural score falls between $`\tau_N`$ and $`\tau_\lambda`$, the hybrid and the neural-only arm could decide differently **even on rows no rule covers**. A comparison of $`N`$ with a hybrid would then contain a threshold effect as well as a rule effect. Comparisons between rule-layer arms would be unaffected when they share trajectory, initial rules and $`\lambda`$ (Property 5). The pre-region subtraction in $`\Delta_1`$ would remove the threshold effect only as far as it is constant over time, and $`\Delta_5`$ contains no such subtraction. The frozen design therefore uses the neural-only threshold for every arm, and reports re-selected thresholds as a sensitivity analysis.

**Condition (ii) has to be built in as well.** Confidence refresh may lower the confidence of a retained rule. If the confidence itself were the score, and an attack rule were refreshed to a symbolic score of 0.30 and the neural score were 0.55, then at $`\lambda = 0.5`$ and a threshold of 0.5 the fused score would be 0.425. The decision would become *benign* although rule and detector both say *attack*. The score of §3.5.4 rules this out, because it always lies on the rule's own side of $`\tau`$.

---

## 3.6 The five sub-problems

Table 3.17 gives the five sub-problems side by side. The subsections then take each in turn.

**Table 3.17 — The five sub-problems at a glance**

| | P1 (RQ1) | P2 (RQ2) | P3 (RQ3) | P4 (RQ4) | P5 (RQ5) |
|---|---|---|---|---|---|
| Asks | How do rules age, and what does it cost? | Which operations recover the cost? | Trigger or schedule? | What happens to the trade-off? | Does rule authority help or harm? |
| Compares | F with N | 16 coalitions | M-drift with M-per | Every maintained arm with F | M-drift with N |
| Region | Post minus pre | Post | Post | Post, by window | Post |
| Outcome | MCC; per-rule validity and fidelity | MCC; MCSC | MCC; MCSC | MCC and coverage | MCC |
| Kind of answer | Test, plus trajectories | Test, plus attribution | Equivalence test | Estimation | Test, plus moderators |
| Cannot show | Why a rule failed | The effect of an operation outside these four groups | The value of drift detection as such | Whether people benefit from coverage | The effect of other ways to share authority |

### P1 — Staleness and its cost (RQ1)

*Problem.* Measure, rule by rule and window by window, how validity and fidelity evolve after drift when the rule layer is frozen. Measure what the stale rule layer costs relative to the same adaptive detector without rules.

*Why a difference-in-differences.* Fusing rules can cost detection **before** any drift, for example if fusion with fresh rules is itself slightly harmful. The post-region difference $`N - F`$ alone would then mix the cost of fusing *fresh* rules with the cost of *stale* rules. Subtracting the pre-region difference isolates the change from before to after the boundary (Amendment 1, D-2). Reading that change as the cost of *staleness* assumes that fusing fresh rules would have cost the same after the drift as before it. N and F alone cannot test that assumption. The post-only difference is still reported, labelled the **cost of rule authority**.

Figure 3.13 shows how four scores become one estimand, and where the assumption enters.

**Figure 3.13 — From four MCC values to the cost of staleness**

```mermaid
flowchart LR
    N1["MCC of N, pre region"] --> G1["Pre-region gap:<br/>cost of fusing fresh rules"]
    F1["MCC of F, pre region"] --> G1
    N2["MCC of N, post region"] --> G2["Post-region gap:<br/>cost of rule authority"]
    F2["MCC of F, post region"] --> G2
    G1 --> D["Δ₁ = post gap minus pre gap:<br/>cost of staleness"]
    G2 --> D
    X["Assumed: fresh rules would have cost<br/>the same after the drift as before"] -. "needed for this reading" .-> D
```

**Figure 3.14 — Schematic of the difference-in-differences (invented shape, not data)**

```mermaid
%%{init: {"themeVariables": {"xyChart": {"plotColorPalette": "#3b82d0, #d9622b, #4c9a6a"}}}}%%
xychart-beta
    title "Schematic only: how Δ₁ is read (not results)"
    x-axis ["pre-1", "pre-2", "pre-3", "post-1", "post-2", "post-3", "post-4"]
    y-axis "MCC (schematic)" 0 --> 1
    line [0.90, 0.90, 0.90, 0.74, 0.82, 0.86, 0.88]
    line [0.89, 0.89, 0.89, 0.70, 0.72, 0.73, 0.74]
```

*Reading the schematic.* The upper line is the neural-only arm $`N`$ and the lower line is the frozen-rule hybrid $`F`$. Before the boundary the gap between them is small; this is the pre-region cost of fusion. After the boundary $`N`$ adapts and recovers while $`F`$ is held back by stale rules. $`\Delta_1`$ is the post-region gap minus the pre-region gap. **The values are invented to show the reading; they are not results.**

### P2 — Which operations recover the cost (RQ2)

*Problem.* Among the four operator groups, attribute the recovery of post-region detection (and of MCSC) to each group.

*Why Shapley over knockouts.* The groups interact. Reactivation can act only on rules that something else withdrew; addition can replace an incumbent. A single-group ablation therefore depends on which other groups are present. The Shapley value averages each group's marginal contribution over all $`2^3 = 8`$ coalitions of the other groups, using all $`2^4 = 16`$ arms. Because reactivation depends largely on withdrawal, Shapley credit can tilt toward withdrawal; the conjunctive claim rule (Chapter 4) guards against reading that tilt as dominance.

Table 3.18 shows how much each of the eight comparisons counts. The effect of a group added to frozen rules and its effect when all others are on weigh most.

**Table 3.18 — Weight of the eight comparisons in the Shapley value of one group (calculated from the formula in §3.5.6)**

| Other groups already on | Number of such coalitions | Weight of each comparison | Weight of the row |
|---|---|---|---|
| 0 (frozen rules) | 1 | 1/4 | 1/4 |
| 1 | 3 | 1/12 | 1/4 |
| 2 | 3 | 1/12 | 1/4 |
| 3 (all the others) | 1 | 1/4 | 1/4 |

**Figure 3.15 — The 16 coalitions of operator groups (knockout lattice)**

```mermaid
flowchart BT
    E["∅ = F (frozen)"]
    A["{add}"]
    W["{wd}"]
    R["{re}"]
    C["{cr}"]
    AW["{add, wd}"]
    AR["{add, re}"]
    AC["{add, cr}"]
    WR["{wd, re}"]
    WC["{wd, cr}"]
    RC["{re, cr}"]
    AWR["{add, wd, re}"]
    AWC["{add, wd, cr}"]
    ARC["{add, re, cr}"]
    WRC["{wd, re, cr}"]
    ALL["{add, wd, re, cr} = M-drift"]
    E --> A & W & R & C
    A --> AW & AR & AC
    W --> AW & WR & WC
    R --> AR & WR & RC
    C --> AC & WC & RC
    AW --> AWR & AWC
    AR --> AWR & ARC
    AC --> AWC & ARC
    WR --> AWR & WRC
    WC --> AWC & WRC
    RC --> ARC & WRC
    AWR & AWC & ARC & WRC --> ALL
```

### P3 — Trigger against schedule, for a rule layer (RQ3)

*Problem.* Determine whether opening maintenance opportunities at drift-signal events gives a different post-region outcome from opening them on a fixed schedule, under the same cap and the same evidence rule. The numbers actually opened may differ, and are reported.

*Why equivalence testing.* For model retraining, the literature often finds schedules at least as good as triggers, with exceptions (Chapter 2, §2.9). The informative question is therefore whether the two are **equivalent within a margin that matters**, not merely whether they differ. A two one-sided tests (TOST) procedure (Schuirmann, 1987) supports a positive claim of equivalence.

*Confound fixed by design.* In the primary drift-triggered arm, the drift signal is the same one that triggers neural updates. An $`M`$-drift advantage is therefore an advantage of **maintenance timed with detector updates by the supervised signal**, not of drift detection as such. Two secondary arms help interpret it. $`M`$-lag delays each $`M`$-drift opportunity by 10,000 rows; $`M`$-lf uses a label-free input-shift signal that does not trigger neural updates.

Table 3.19 sets the four arms side by side. Only the first two carry the test.

**Table 3.19 — The four arms of the timing question: what differs and what does not**

| | M-drift | M-per | M-lag | M-lf |
|---|---|---|---|---|
| Opportunities open | At events of the supervised drift signal | At equally spaced clocks with a random phase | 10,000 rows after each opened M-drift opportunity | At events of a label-free input-shift signal |
| Tied to the neural updates? | Yes: one signal triggers both | No | Only through M-drift, and later | No: its signal triggers no update |
| Cap and evidence rule | The same | The same | The same | The same |
| Role in RQ3 | Primary | Primary comparator | Secondary: helps to interpret | Secondary: helps to interpret |

*The cap is the same, but the numbers of opportunities that M-drift and M-per actually open may differ. They are reported.*

### P4 — The accuracy–transparency trajectory (RQ4)

*Problem.* Describe how each maintenance policy moves the hybrid's detection quality and its rule coverage over time, relative to the frozen arm.

*Why trajectories, not a ratio.* Coverage differences can be near zero, which makes a ratio unstable. The thesis reports the two areas between trajectories, and their joint uncertainty.

Figure 3.16 shows how the two areas are formed, and Table 3.20 how their signs are read.

**Figure 3.16 — From trajectories to the two reported areas**

```mermaid
flowchart LR
    A["MCC per window,<br/>maintained arm and F"] --> D1["Difference in<br/>each window"]
    D1 --> S1["Area between the<br/>MCC trajectories"]
    B["Coverage per window,<br/>maintained arm and F"] --> D2["Difference in<br/>each window"]
    D2 --> S2["Area between the<br/>coverage trajectories"]
    S1 --> R["Reported side by side,<br/>with their joint uncertainty"]
    S2 --> R
    R -. "not formed" .-> X["A ratio of the two:<br/>unstable near zero"]
```

**Table 3.20 — How the signs of the two areas, each taken against frozen rules, are read (by definition; not results)**

| | Coverage area negative | Coverage area positive |
|---|---|---|
| **MCC area positive** | Better detection, with fewer rows decided with rules. This is the expected direction (Table 1.15) | Better detection, with more rows decided with rules |
| **MCC area negative** | Worse detection, with fewer rows decided with rules | Worse detection, with more rows decided with rules |

### P5 — When rule authority helps (RQ5)

*Problem.* Determine the sign and size of the maintained hybrid's difference from the neural-only detector, and how it varies with:
- rule provenance (distilled from the detector, or induced from labels);
- authority weight $`\lambda`$;
- label latency;
- detector capacity.

*Why the sign is open.* In spam filtering, frozen hand-written rules fused with an adaptive learner helped (Cormack & Lynam, 2007; one mailbox). With rules *distilled from* the detector, the rules may add little the detector does not already know, except where they are valid but unfaithful.

**Figure 3.17 — What each moderator is expected to change, in terms of help (B) and harm (H) (hypotheses, not findings)**

```mermaid
flowchart LR
    M1["Provenance:<br/>label-induced instead of distilled"] --> E1["More disagreement with the detector:<br/>B and H may both rise"]
    M2["Neural weight λ higher"] --> E2["Fewer decisions overruled:<br/>B and H both shrink"]
    M3["Label latency longer"] --> E3["Detector and rules both corrected later:<br/>sign not predicted"]
    M4["Detector capacity higher"] --> E4["Fewer detector errors for rules<br/>to correct: B may shrink"]
```

---

## 3.7 What counts as an answer

Each sub-problem has an answer whatever the data show. Table 3.21 lists the possible outcomes and the statement each licenses. The full outcome-to-claim map is in §4.12.8; it has been binding since the design was frozen on 22 December 2026, and was last amended on 25 December 2026, before any outcome of this study was seen.

**Table 3.21 — Outcomes and what they license**

| Sub-problem | Possible outcome | Statement licensed |
|---|---|---|
| P1 | $`\Delta_1 > 0`$, rejected under Holm | "Stale rule authority costs detection beyond the cost of fusion itself" |
| P1 | Not rejected | "Under these drifts, staleness did not measurably cost detection beyond the cost of fusion". One more sentence then says whether maintenance improved on frozen rules, made no measurable difference, or did harm |
| P1 | $`\Delta_1 < 0`$, rejected under Holm | The same, and: "rule authority cost less after the shift than before it" |
| P2 | $`\Delta_1 > 0`$ shown, but HR does not reject | "Stale rule authority costs detection, and this maintenance did not measurably improve on frozen rules" |
| P2 | $`\Delta_1 > 0`$ shown, and HR rejects in the direction of recovery | "Maintaining the rules improves detection over frozen rules after the shift" |
| P2 | $`\Delta_1 > 0`$ shown, and HR rejects in the direction of harm | "Stale rule authority costs detection, and maintaining the rules made detection worse" |
| P2 | H2 rejects with $`\Delta_2 > 0`$, the single-group contrast agrees, and $`\varphi_{G_{wd}}`$ is the largest | "Withdrawal contributed more to the recovery than any other operator group", provided HR shows a recovery. "Most of the recovery" also needs its share to be shown to exceed one half |
| P2 | H2 rejects with $`\Delta_2 < 0`$ | The same rule with the groups exchanged: "Addition and refinement contributed more to the recovery than any other operator group" if its conditions hold; otherwise "more credit, but not robustly" |
| P2 | H2 rejects with $`\Delta_2 > 0`$, but another condition fails | "Withdrawal receives more Shapley credit than addition, but not robustly" |
| P2 | Not rejected | Attribution reported as estimated; no dominance wording |
| P3 | Equivalent | "Timing by the drift signal gave no benefit over a fixed schedule as large as the margin (0.03 MCC)" |
| P3 | Superior / inferior | "Signal-timed maintenance outperformed a schedule" / "A schedule outperformed signal-timed maintenance" |
| P3 | Inconclusive | "The study could not distinguish the two within ±0.03 MCC" |
| P4 | Any | The estimated trajectories and their joint uncertainty |
| P5 | H5 rejected under Holm with $`\Delta_5 > 0`$ / not rejected / rejected with $`\Delta_5 < 0`$ | "Maintained rule authority helped / made no detectable difference / harmed", with moderators |

**Figure 3.18 — How the thesis headline is selected (simplified from the frozen map)**

```mermaid
flowchart TD
    Q1{"H1: is the cost of<br/>staleness positive?"} -- No --> C["Pattern C:<br/>staleness not shown to cost<br/>detection beyond fusion"]
    Q1 -- Yes --> Q2{"Does maintenance recover it?<br/>(HR, under Holm)"}
    Q2 -- Yes --> Q3{"H5: is maintained hybrid<br/>below neural-only<br/>(rejected under Holm)?"}
    Q3 -- "No" --> A["Pattern A:<br/>staleness costs, maintenance improves<br/>on frozen rules, no loss shown<br/>against neural-only"]
    Q3 -- "Yes" --> B["Pattern B (cautionary):<br/>staleness costs, maintenance reduces<br/>but does not remove it"]
    Q2 -- "No" --> B2["Pattern D: recovery not shown<br/>Pattern E: maintenance did harm"]
    A & B & B2 & C --> O["Overlays: RQ2 dominance wording, RQ3 four-way outcome,<br/>scope qualifiers (Amendment 2), and the exact data: 'on average across<br/>the pooled streams', listed by dataset. Wider wording only if the own<br/>tests of SC6 and SC7, or of SC5, support it"]
```

**Table 3.22 — Answers that would not count as answers**

| Tempting statement | Why it is not accepted |
|---|---|
| "The frozen hybrid did worse after the drift, so staleness is costly" | The deficit may have existed before the drift; only $`\Delta_1`$ may be called the cost of staleness |
| "The difference was not significant, so trigger and schedule are the same" | Only a rejected TOST licenses "equivalent"; otherwise the result is inconclusive |
| "Withdrawal has the largest Shapley value, so it dominates" | The full claim rule must hold, including a shown recovery |
| "Coverage fell, so the system became less understandable" | Coverage is not comprehension |
| "Rules helped on rows where they were right and the detector was wrong" | True by definition (§3.5.8) |
| "It worked on six built scenarios, so it generalises" | The six come from two datasets by the same makers; only SC5 is recorded traffic from another environment, with staged attacks |

**Note on the branch "recovery not shown".** Earlier drafts of the map did not name this case. Writing this chapter exposed the gap, and the protocol closes it with patterns D and E and a hypothesis, HR, that tests recovery directly.

---

## 3.8 Why the problem cannot be answered by simpler means

Several simpler designs suggest themselves. Each fails because of a specific confound. Table 3.23 lists them. Not all are removed: the amount of maintenance is only capped, and the before/after comparison rests on an assumption (§3.6).

**Table 3.23 — Confounds, and how the design removes or limits them**

| Simpler design | Confound | What the design does about it |
|---|---|---|
| Compare a hybrid with maintained rules to a hybrid with frozen rules, each with its own training run | The neural detectors differ between runs. A single pair of runs cannot separate their effect from that of the rules, and many pairs would be needed | One **shared neural trajectory** per seed, fixed before any rule-layer arm runs (Phase A / Phase B) |
| Retrain the neural model and regenerate the rules together | Rule effects and model effects are confounded | The neural trajectory is computed **without** any rule layer and read-only thereafter |
| Compare drift-triggered maintenance to a schedule with no budget cap | The triggered arm may simply do more maintenance | Same **cap** on opportunities and same **evidence rule** in both arms; realised counts reported. The cap limits the amount of maintenance and does not make it equal: the schedule used more of it (§6.11.6) |
| Measure staleness only as firing rates | Rules that fire often can be wrong; rules that rarely fire can be right | Per-rule **validity** (matured labels) and **fidelity** (current detector) |
| Remove one operator at a time | Interactions are ignored; no common baseline | All **16 coalitions**, with the empty set equal to frozen rules |
| Evaluate post-drift MCC only | Mixes the cost of fusion with the cost of staleness | **Difference-in-differences**, which assumes that fusing fresh rules would cost the same after the change as before it |
| Use windows or rules as replicates | Not independent; inflates confidence | **Seed** as the inferential unit; the stream, where several streams repeat a design |
| Report whichever framing the results favour | Interpretation after the fact | **Outcome-to-claim map** fixed in advance |
| Let the detector or scheduler see the drift boundary | Information leakage | The boundary is **evaluator-only** |

**Figure 3.19 — The causal structure the design must respect**

```mermaid
flowchart LR
    D["Drift in traffic"] --> E["Neural error rises"]
    E --> U["Neural update<br/>(shared trajectory)"]
    D --> RV["Rule validity falls"]
    U --> RF["Rule fidelity changes<br/>(detector or covered traffic moved)"]
    D --> RF
    RV --> H["Hybrid decisions"]
    RF --> H
    U --> H
    M["Rule maintenance policy<br/>(the treatment)"] --> RL["Rule layer state"]
    RL --> H
    E -. "M-drift timing<br/>shares this signal" .-> M
    H --> Y["Outcomes: MCC, coverage,<br/>MCSC, validity, fidelity"]
    classDef treat fill:#fdecea,stroke:#c5221f,color:#202124
    class M treat
```

**Reading the figure.** Without a fixed trajectory there would be further arrows, from the rule layer back to the detector and from run-to-run luck to both. Holding the neural trajectory fixed cuts every path from the treatment back into the detector. The only remaining path from the maintenance policy to the outcomes runs through the rule layer.

---

## 3.9 Boundaries of the problem

### 3.9.1 Assumptions

**Table 3.24 — Assumptions on which every finding depends**

| # | Assumption | Source | If violated |
|---|---|---|---|
| A1 | Labels are complete and correct, released after a fixed delay | Amendment 2, S2 | Validity and every maintained arm are mis-specified; claims do not transfer to label-scarce or noisy-label settings. In one system in production, 8–12% of the labels returned by operators were wrong (SiteGuard; §2.5.2.5) |
| A2 | Drift is non-adversarial | Amendment 2, S3 | No claim about attackers adapting to the rules or detector |
| A3 | Attack prevalence is held near-constant in controlled scenarios | Amendment 2, S1 | No claim about prevalence change |
| A4 | Binary flow classification | Amendment 2, S4 | No claim about multiclass detection |
| A5 | Conjunctive rules of at most four conditions, fused convexly | Amendment 2, S4 | No claim about other rule classes or authority-sharing mechanisms |
| A6 | Logical (row) time for the constructed scenarios, on CIC-IDS2017 and on CSE-CIC-IDS2018 | Amendment 2, S6; study protocol, §11.6 | No wall-clock or deployment-time claim |
| A7 | Inference is conditional on each fixed stream | Study protocol, §5.5 | Seed-level intervals describe algorithmic variability, not a population of environments |

**Figure 3.20 — Which assumption carries which question**

```mermaid
flowchart LR
    A1["A1 complete, correct,<br/>delayed labels"] --> R1["RQ1"]
    A1 --> R2["RQ2"]
    A1 --> R3["RQ3"]
    A1 --> R4["RQ4"]
    A1 --> R5["RQ5"]
    A2["A2 non-adversarial drift"] --> ALL["Scope of every claim"]
    A3["A3 constant prevalence"] --> ALL
    A4["A4 binary flows"] --> ALL
    A5["A5 rule class and fusion"] --> ALL
    A6["A6 logical time"] --> ALL
    A7["A7 fixed streams"] --> ALL
```

### 3.9.2 Conditions that would narrow or kill the problem

A published or preprinted study that did any of the following would require the affected research question to be reassessed, and the reassessment to be reported rather than hidden:
- **(a)** runs frozen-rule and maintained-rule arms on a shared adaptive detector, with rule-layer quality outcomes over time (affects RQ1);
- **(b)** compares drift-triggered with budget-matched periodic *rule-layer* maintenance (affects RQ3);
- **(c)** runs combinatorial operator knockouts against a frozen-rule arm (affects RQ2);
- **(d)** empirically implements governed symbolic forgetting in intrusion detection (affects RQ2 and the framing). *Governed* means that a rule loses or regains authority on evidence about that rule's current quality, through a recorded and reversible step;
- **(e)** measures what removing rules contributes on its own, beside an adapting neural detector, in intrusion detection (affects RQ2).

Amendment 4 added the definition in (d) and the whole of (e). None of the built detectors opened so far meets either. CRISPR-AF (Muruganandham et al., 2026), the last one unread, was read on 23 December 2026: it evicts signatures for disuse, not on evidence that they are wrong, and has no neural partner (§2.11.2.3). MARTO (Manimekalai & Lavanya, 2025) comes closest to (e): it switches rule retirement off on its own, but has no identified adapting neural partner. Krishna and Reddy (2026) have such a partner, but do not test removal, and describe no record of it and no way back. Utsha et al. (2025), found and read on 24 December 2026, meet none of the five: their neural encoder is fixed, and pruning is an optional step whose effect on detection is not reported (§2.7.4.4).

Figure 3.21 shows which question each condition touches. Table 3.25 shows how close the works named above come to the two conditions on removal.

**Figure 3.21 — The five conditions, and what each would reopen**

```mermaid
flowchart LR
    CA["(a) Frozen and maintained arms on<br/>a shared adaptive detector, with<br/>rule quality measured over time"] --> R1["RQ1"]
    CB["(b) Drift-triggered against budget-matched<br/>periodic rule maintenance"] --> R3["RQ3"]
    CC["(c) Combinatorial operator knockouts<br/>against frozen rules"] --> R2["RQ2"]
    CD["(d) Governed symbolic forgetting,<br/>implemented in intrusion detection"] --> R2
    CD --> FR["The framing"]
    CE["(e) Removal tested on its own beside<br/>an adapting neural detector"] --> R2
    R1 --> Z["Reassessed, and the<br/>reassessment reported"]
    R2 --> Z
    R3 --> Z
    FR --> Z
```

**Table 3.25 — The nearest works to conditions (d) and (e), as described in this section**

| Work | What comes close | What is missing |
|---|---|---|
| CRISPR-AF (Muruganandham et al., 2026) | It evicts signatures | Evidence that an evicted signature is wrong: the reason is disuse. A neural partner |
| MARTO (Manimekalai & Lavanya, 2025) | It switches rule retirement off on its own; the closest to (e) | An identified adapting neural partner |
| Krishna and Reddy (2026) | It has an adapting neural partner | A test of removal, a record of it, and a way back |
| Utsha et al. (2025) | Pruning is an optional step | An adapting neural partner: the encoder is fixed. A reported effect of pruning on detection |

### 3.9.3 Residual uncertainty about the gap

**Table 3.26 — Unread items that could narrow one research question**

| Item | Why unread | Could affect |
|---|---|---|
| HOIDS (De Paola et al., 2026) | Closed; copy requested | The comparator design |
| Scopus | No institutional access; Web of Science was searched on 22 December 2026 with seven queries | Any |

Young & Ji (2025), pClass, GENEFIS, PANFIS, CLEX and Lebichot et al. stood in this table until 22 December 2026. They have since been opened, and none meets a kill condition (§2.1.11.1). CRISPR-AF and Delany & Bridge (2007), read on 23 December 2026, meet none either.

The search is re-run between mid-January and mid-February 2027, and again before submission.

---

## 3.10 Summary

**Table 3.27 — The problem at a glance**

| Element | Statement |
|---|---|
| System | Hybrid flow-level NIDS: an adaptive neural detector plus a validated rule layer sharing decision authority by convex fusion on covered rows |
| Phenomenon | Rule staleness under drift with delayed labels, measured as per-rule validity and fidelity |
| Where harm can arise | Only on covered rows where rule and detector disagree and the rule is wrong (§3.5.8, under its two conditions) |
| Gap | No controlled empirical evidence on five questions (RQ1–RQ5) on a shared adaptive trajectory against neural-only, frozen-rule and budget-matched periodic comparators, plus operator knockouts |
| Not claimed | Any novelty of mechanism; anything about human comprehension; robustness to attack |
| Answer form | Paired, seed-level estimands with tests, margins, multiplicity control and an outcome-to-claim map, all fixed in the frozen protocol before any outcome of this study |
| Boundaries | Assumptions A1–A7; kill conditions (a)–(e); unread items in Table 3.26 |
