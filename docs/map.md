# Map

**For a new chat, or a new person.** Where everything is, what to read for which task, and what was learned that the other documents do not say in one place. For the current state, read [`status.md`](status.md); for the rules of work, [`CLAUDE.md`](../CLAUDE.md). If this page and another document differ, the other document holds.

## 1. The study in ten lines

- A network intrusion detector in two parts: a **neural detector** that keeps adapting, and a **rule layer** distilled from it that shares each decision. Traffic changes over time (concept drift), and labels arrive 5,000 flows late.
- The question: what do rules cost once they are out of date, and what is maintaining them worth?
- **Phase A:** for each scenario and seed, the detector runs once over the stream and is recorded. **Phase B:** every rule-layer arm is replayed on that same recording, so arms differ only in their rules.
- **Arms:** N (no rules), F (frozen rules), M-drift (maintained at drift signals), M-per (maintained on a schedule), M-lag, M-lf, M-reb (the whole layer rebuilt), and 14 knockouts of four operator groups: add, withdraw, reactivate, refresh confidence. An adaptive random forest runs beside them as an outside reference.
- **Questions:** RQ1 the cost of stale rules; RQ2 which operation recovers it; RQ3 signal against schedule; RQ4 detection against explanation; RQ5 whether maintained rules help at all.
- **Scenarios:** SC1–SC4 are streams built from CIC-IDS2017. SC6 and SC7 repeat two of them on CSE-CIC-IDS2018. SC5 is a sample of APPRAISE (500 flows per hour), in the original time order; its attacks were staged. SC5, SC6 and SC7 are repeated on eight further streams each: a claim beyond one stream needs their confirmation.
- **Main outcome:** MCC after the change. 40 to 120 seeds per scenario. What may be claimed for each pattern of results is fixed in advance (protocol §8.7).
- **Known and conceded:** drift-triggered updates, evolving rules, versioned rules, and trigger against schedule for *models*. None of these is claimed as new.
- **Expected:** stale rules cost something; trigger and schedule come out about equal. A null result is reported as such.
- **The result is mixed** (26 December 2026): stale rules cost detection in SC2 and SC4, not shown elsewhere; maintenance won back about two thirds of the deficit in SC2 and nearly all in SC4, and the hybrid still stayed behind the detector alone; the maintained hybrid was ahead of the detector alone only in SC5, which further streams did not confirm, and by a meaningless amount in SC6; signal and schedule were equivalent in detection in the five scenarios where this could be tested. Over six scenarios, the chance of at least one false claim could reach 0.81. Read [`status.md`](status.md) for the short version and thesis [Chapter 6](../thesis/06-results.md), §6.20, for the answers with their limits.

## 2. What to read for which task

| Task | Read | Skip |
|---|---|---|
| **Any** | [`status.md`](status.md), this page, [`loose-ends.md`](loose-ends.md) §§1–4 | – |
| **Stages 4 to 6, runs** | Thesis [Chapter 5](../thesis/05-implementation.md) for the program and its times; [`study-protocol.md`](study-protocol.md) §§8.5, 8.6, 9 and 10; the first lines of `rulelayer/run.py` and `rulelayer/programme.py`, which list the commands | Thesis Chapter 2 |
| Understand *why* a design choice was made | Thesis [Chapter 4](../thesis/04-proposed-solution.md), which explains the protocol with figures and worked examples; Chapter 3, [§3.5](../thesis/03-problem-statement.md), for exact formulas and for properties that make good unit tests; [`design-review.md`](design-review.md) for errors already found and fixed | – |
| Write or defend the gap | [`research-gap.md`](research-gap.md); thesis [Chapter 3](../thesis/03-problem-statement.md) and [§2.13](../thesis/02-literature-review/2.13-synthesis.md) | – |
| Look up one paper | Search its author in [`references.md`](../thesis/references.md). The entry gives how far it was read and the sections that use it | Reading Chapter 2 through (about 100,000 words; its long version, tag `chapter2-long`, has 260,000). Works cited only there are marked in the entry |
| Look up a past decision | [`decision-log.md`](decision-log.md), newest last | – |
| **Write or change any sentence that claims something** | [`evidence.md`](evidence.md): Part 1 for the words that each kind of evidence allows, Part 2 for the claims with their proof, §2.6 for sentences that must not come back. Then run `python results/check_claims.py` | – |
| Interpret results (Stage 7) | Thesis [Chapter 8](../thesis/08-conclusion.md) for the short version, [Chapter 7](../thesis/07-discussion.md) for the meaning, [Chapter 6](../thesis/06-results.md), §§6.7 and 6.20 first, for the numbers; protocol §8, above all §8.7; thesis §§2.8–2.11 | – |

## 3. Where things are

| What | Where |
|---|---|
| The specification, frozen; it changes only by a dated amendment | [`study-protocol.md`](study-protocol.md), Git tag `design-v1.4` |
| The governing gap, questions and kill conditions, with Amendments 1–11 | [`research-gap.md`](research-gap.md) |
| The thesis: introduction, review, problem, solution, implementation, results, discussion and conclusion | [`thesis/`](../thesis/00-front-matter.md). All of it in one file, for reading: [`thesis.pdf`](../thesis/thesis.pdf). It is made from the chapters by a script in `private/tools/`; the chapters hold if the two differ |
| The preprint, version 2 (Git tag `preprint-v2`; version 1 is kept under `preprint-v1`): PDF, source, charts. A published version is not edited; a change becomes the next version | [`preprint/`](../preprint/README.md); the package for arXiv and the steps to submit it are in `private/preprint/` |
| The condensed paper with the results, a draft for a supervisor | [`paper/`](../paper/README.md); the list of what was included and left out, and its two checks, are in `private/paper/` |
| The code (frozen, tag `code-v1.0`), its tests and the pinned versions | [`rulelayer/`](../rulelayer/), [`tests/`](../tests/), [`requirements.txt`](../requirements.txt) |
| Counts and hashes of the scenario streams | [`rulelayer/manifest.json`](../rulelayer/manifest.json); the streams themselves are in `data/streams/` |
| The results: all numbers, the fixed sentences, values per window, exploratory values | [`results/`](../results/README.md). A script in `private/tools/` turns them into the tables of Chapter 6 |
| Charts of the thesis, and the one script that draws them all | [`thesis/figures/`](../thesis/figures/make_figures.py) |
| Notes of every search round, and 34 papers as PDF | `private/literature-review/` (a separate private repository) |
| Small check scripts, including recounts of the datasets and the second program for the results. Written by the same AI assistant as the study's program | `private/tools/` |
| CIC-IDS2017, original: eight CSV files | `data/raw/cicids2017/` |
| CIC-IDS2017, corrected (Liu et al. 2022): a zip, and five CSV files in `csv/` | `data/raw/cicids2017_improved/` |
| APPRAISE: one zip, read without unpacking | `data/raw/appraise/a.zip` |
| CSE-CIC-IDS2018, corrected: one zip of 10.4 GB, read without unpacking | `data/raw/csecicids2018_improved/` |
| LUFlow, all days. Measured and not used | `data/raw/luflow/` |
| Earlier project. No code, run or number of it is used. It did shape the design, and this is disclosed in thesis §4.13.3: never write that nothing was taken from it | Branch `archive`; its large files are outside this folder |

`private/` and `data/` exist on the owner's computer only, or in the private repository. Neither may enter this public one.

## 4. Stage 3: what was built, and where it is specified

| Part | Protocol | Must be shown |
|---|---|---|
| Scenario builder, SC1–SC7: cleaning, pools, order, hashes | §11.1, §11.2, §11.5, §11.6 | Pool counts equal the protocol; rebuilt twice, same hashes. For SC6 and SC7 read the days one at a time: 63 million rows do not fit in memory |
| Further streams of SC5, SC6 and SC7; SC4 and SC7 with other new attacks | §11.7, §11.8 | Same recipe; no row shared with the scenario or among them; with another attack, every other row keeps its place |
| Corrected-data variant of SC1–SC4 | End of §11.5; feature list in the decision log, "Loose ends, second pass"; thesis §2.12.3 | Same recipe; a scenario that is too small is reported, not shrunk |
| Preprocessing, detector B1 (MLP), one threshold τ | §5.1 | Fitted on training and development data only |
| Detector B2 (FT-Transformer) and its fallback | §6 | The fallback is decided on synthetic timing, before experiments |
| Initial rules R0 | §5.1 | An empty rule layer is allowed, and reported |
| Neural adaptation: ADWIN, cooldown, follow-up update | §5.2 | Only a *rise* in error counts |
| Label-free monitor | §5.3 | Never triggers a neural update |
| Order of events at one row; evidence windows; the gate, with three verdicts | §5.4 | Pass, fail and *undecided* |
| Seeds and named random streams | §5.2, §5.5 | Names listed in the code and frozen with it |
| Lifecycle operator, four groups, fusion score | §3, §5.6 | All groups off equals F; all on equals M-drift; an effect without a group makes the test fail |
| Rebuild arm M-reb | §3, §4 | Same clocks, evidence and candidates as M-drift; its only effect is `rebuilt`; an empty layer equals N |
| Adaptive random forest (reference) | §4.1 | Same features, same label latency; library defaults |
| Early check: streams EC1 and EC2, verdict code, sealing | §10.1 | Built in Stage 3, **run in Stage 4: *go***. Gives out one word. Its error rates are simulated again |
| Factor modules: P2 rules, λ, accept-all, latency, horizon, B2 | §6 | None may be dropped |
| Outcomes per window, region, rule and arm | §7 | Undefined scores follow the stated rules |
| Tests, Holm, equivalence, synthesis, claim map | §8 | A null stream gives nulls; a planted effect is found |
| Seed-number rule | §8.5 | Simulated error rates, including effects carried by few seeds |
| Records and sealing of outcomes | §9 | Nobody sees an outcome until the verification of Stage 6 has passed |

**In Stage 3 the code was tested on synthetic data only.** Building the scenario streams used real rows; no detector was trained on them. The timing for the compute plan (Stage 4) also comes from synthetic data: thesis [Chapter 5](../thesis/05-implementation.md), §5.12.

**Saves much computing:** all 14 knockouts, and M-reb, share M-drift's clocks and evidence, so candidates are generated and validated once per opportunity and reused. Only what each arm publishes differs.

**Choices the protocol leaves open.** They were found by a cold reading on 23 December 2026. All were settled on 24 December 2026, with others found on the way: decision log, "Stage 3: the choices that the protocol leaves open".

## 5. Traps

**When running**
- **The code is frozen.** Any change to a program file, to the list of streams (`rulelayer/manifest.json`) or to `requirements.txt` changes the fingerprint, and every run on a real scenario is refused. A correction needs an entry in the decision log. If it touches the part that makes the runs, all runs are repeated (protocol §9).
- **Memory, not the processor, is the limit** of the owner's computer (14 GB). Each worker needs about 1 GB, and the run on the graphics card about 6 GB of reserved memory. Three or four workers are safe beside a browser. If a worker is killed, its run starts again by itself, with one worker fewer.
- **Commands, in order:** `python -m rulelayer.run check EC1 8000-8039` and the same for `EC2 9000-9039`; then `python -m rulelayer.programme check`, `run`, `verify`, `analyse`. Each goes on where it stopped. After a no-go, `decide "…"` records the owner's decision. Right after the verdict, and after every `decide`, copy `outputs/study/early-check.json` into `private/` and commit it: it holds no value, and it is the only file whose loss would stop the study. `run --part graphics` and `run --part processor` can go on side by side.
- **Never print a sealed value.** Everything under `outputs/study/sealed/` stays closed until the verification has passed. The status records say all that may be known.

**In the data:** SC7 with LOIC-UDP as the new attack has a flawed feature: the counter of header bytes ran over in 960 of 2,000 attack rows ([`design-review.md`](design-review.md), Part 4). SC5 hardly changes over time, so it is unlikely to show a benefit of maintenance ([`design-review.md`](design-review.md), Part 3). In CIC-IDS2017 and CSE-CIC-IDS2018 the attacks are scripted and nearly uniform, so scores close to perfect before the change are to be expected and are no sign of a bug by themselves. The 23 February 2018 file holds 2,609 flows dated 21 or 22 February, so a day is always taken from the file name. All raw files and streams were audited on 24 December 2026: [`design-review.md`](design-review.md), Part 4.

**In the code**
- **The rule layer can be nearly all-powerful, or powerless.** With weight λ on the detector, a benign rule is outvoted only if the detector's score p is at least τ·(1 + u·(1 − λ)/λ), where u = (c − 0.5)/0.5. At λ = 0.5, τ = 0.5 and c = 0.98 that is p ≥ 0.98; with a slightly higher τ it is impossible. This follows from §5.6 and is no error, but log *changed decisions* (§7) from the start.
- **A null by construction.** In one published study the rule term cancelled out, so rules could never change a decision (Castro-Maldonado et al., thesis §2.9). A synthetic test must show that a rule *can* change one.
- **One large benign rule** may carry most of the coverage. Results can then be close to all-or-nothing within a seed.
- **Reactivation needs an earlier withdrawal.** Some knockouts are therefore identical by structure (§3). Test for this; do not report it as a finding.
- **Raw files:** CIC-IDS2017 headers have leading spaces, `Fwd Header Length` appears twice, and the three "Web Attack" labels contain a broken character (U+FFFD). Keep values as text for hashing. The corrected dataset names its columns differently.

- **A detection inside the cooldown** can occur only when the label latency is 0. A test of that rule needs L = 0.

**In the design, learned from other studies' weaknesses**
- Tuning thresholds on the evaluated stream (LUCID, Visman, Chungata et al.): nothing here is tuned on a scenario.
- A schedule that happens to retrain at the drift points (Dasari): the schedule's phase is random.
- Calling an unequal number of updates "timing" (several studies): same cap, and realised counts are reported.
- Immediate labels, which flatter drift detectors (Ceschin et al.): labels are late, and latency is a factor.

**Outdated in the protocol,** in places that quote history (§§13–15): decisions are described as they stood on their date. Amendment 9 of the gap document does not touch the design; Amendment 10 came with protocol 1.4.

## 6. What the literature review found, in short

- **No study does what this one does.** That is a finding of a finite search, not proof. HOIDS (De Paola et al. 2026) is the one important paper still unread.
- **Nearest neighbours:** Young & Ji 2025 (evolving against fixed rules for flows, not over time); Visman 2026 (frozen, scheduled and triggered rule updates, for alerts, in a retrained non-neural classifier); LUCID 2026 (triggered against scheduled updates of a tree in a switch); IDSForge 2026 (rules that only grow); DeepWeave 2026 (rules beside a detector, static); Utsha et al. 2025 (rules updated from threat intelligence, beside a fixed network); Shahzad 2026 (the idea of governed forgetting, without an experiment).
- **Trigger against schedule, for models:** of 23 studies with a verdict, 6 favour the schedule, 6 find rough parity with fewer updates for the trigger, 3 favour the trigger, 5 are mixed, 3 favour a learned controller.
- **Adding against removing rules:** the evidence is mixed. Removal mostly contributes less than learning, with exceptions (MARTO, AVFDR on some streams).
- **CIC-IDS2017 has known errors.** §11.1 removes the ones that matter most here, and a corrected version is run as a check.
