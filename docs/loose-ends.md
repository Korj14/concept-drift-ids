# Loose ends

Everything that could not be closed, as of 26 December 2026. The changes to the gap and the design that Round 7 called for have been made (decision log). An item leaves the list only with proof: a document, a commit or a recorded decision. Closed items move to the last section.

**Who** names the person who has to act. "Claude" items need no input, only time or access.

## 1. Could change the gap or the design

| # | Item | Why it is open | What closes it | Who | Needed before |
|---|---|---|---|---|---|
| L4 | **HOIDS** (De Paola et al., 2026), doi 10.1016/j.jnca.2026.104556. A hybrid online detector; bears on the comparator design | Closed access. The library has no ScienceDirect. The owner e-mailed the authors on 23 December. On hold until the paper arrives | The full text, then a reading | Owner, then Claude | Submission |

## 2. Literature coverage

| # | Item | Why it is open | What closes it | Who | Needed before |
|---|---|---|---|---|---|
| L6 | **Re-run of the search** | Due later | One run between mid-January and mid-February 2027, one before submission. It includes the citations of Utsha et al. (2025) and new neuro-symbolic queries in IEEE Xplore, because the seven rounds missed that paper | Claude | Those dates |
| L36 | **Numbers quoted from two works rest on reading notes**: Qi et al. (2026), aggregate confidence error 0.030 and detection rates; MARTO (Manimekalai and Lavanya, 2025), F1 94.2 against 88.6 | Neither full text could be opened on 26 December; the publisher's page of the first was out of service | Both numbers compared with the full texts | Claude; the owner's sign-in for the second | Submission |
| L7 | **Scopus and Lens** | No institutional access; Lens repeats its verification step | Access, or a stated limitation | Owner | Submission |
| L8 | **Regional databases and late-2026 conference programmes** | Only partly covered | Included in the re-run (L6), or a stated limitation | Claude | Submission |
| L9 | **Forward citations** of Visman and Oluwakemi et al. | Not in the index used. The other five were swept on 23 December | Repeated during the re-run (L6) | Claude | Submission |
| L10 | **Works on which only an abstract could be read:** Olaymi, Qian et al. (O-EBRB), Pawlicki et al., Keinan et al., and the LNCS version of Simonetto et al. (the workshop version was read) | Tried again through the library on 23 December, which now works. These are outside its subscription | An author's copy; or the reading level stays stated | Claude | Submission |
| L11 | **Watch list:** the QuickSign group, and new work on maintaining distilled rules | Continuing | Checked at each re-run | Claude | Each re-run |
| L32 | **Works from the same reference list as Utsha et al., not read or read only in part:** Kalutharage et al. (2024 and 2025) and the survey by Acharya, not read; DynaFlow and NS-ZTFedIDS, abstract only; Guo et al. and the survey by Hakim, in part. Also two works that Utsha et al. cite for rule updates (Chen & Liu 2025; Yang & Kim 2025), not found by title in Crossref | Found on 24 December. Nothing read so far points to a kill condition | A reading of each, or a stated limitation | Claude | Submission |

## 3. Records and passages in the thesis

| # | Item | Why it is open | What closes it | Who | Needed before |
|---|---|---|---|---|---|
| L17 | **No de-duplicated count of search records and no exclusion log** | Not kept during rounds 1–6; cannot be rebuilt | Stays a stated limitation (thesis §2.1.13) | – | – |

## 4. Housekeeping

| # | Item | What closes it | Who | Needed before |
|---|---|---|---|---|
| L34 | **The preprint is in this repository only.** Version 2 of 26 December is the one to submit; version 1 holds false statements and must not be. arXiv needs the owner's account and, for a first submission, an endorsement; Zenodo needs an account and gives a DOI at once | A submission by the owner; then the number or DOI is added to `preprint/README.md` and `README.md` | Owner, then Claude | As soon as possible: a date in an outside archive is harder to dispute than one in a repository |
| L35 | **Checking programs are not public.** The second construction of the streams, the recomputation of the results and the exploratory calculations are in the private repository (`private/tools/`). `evidence.md` marks these proofs as not public yet | A decision; then copies in this repository, outside `rulelayer/` | Owner, then Claude | Submission |

## Closed

Closed between 22 and 26 December 2026. Unless the row says otherwise, the proof is in the commits "Close loose ends: sources read, references settled" and "Close more loose ends: corrected dataset, passages, citations".

| # | Item | Result |
|---|---|---|
| L23 | Front matter, Chapters 7 and 8, and the length of Chapter 2 | Closed on 26 December. Chapters 7 and 8 and the abstract are written. Chapter 2 went from about 260,000 to about 100,000 words; the long version stays under the tag `chapter2-long` (decision log) |
| L28 | Two comparisons that reviewers are likely to ask for | Closed on 24 December: the owner decided to add both. M-reb rebuilds the whole rule layer; an adaptive random forest is the outside reference (protocol 1.3, §§4, 4.1) |
| L30 | No early check that an effect can appear | Closed on 24 December: the owner decided to add it. Protocol 1.3, §10.1. Run on 25 December 2026: *go* |
| – | Utsha et al. (2025), a relevant paper that the search missed | Read in full on 24 December. It meets no kill condition. The gap wording concedes what it does (gap, Amendment 9; thesis §2.7.4.4) |
| L33 | One stream per scenario, one new attack, labels checked on ten seeds only, 42 tests without a common adjustment | Closed on 25 December, as far as the public data allow: protocol 1.4 (§§8.2–8.4, 11.5, 11.7, 11.8). What stays is stated there as a limit: SC1–SC4 have one stream each, and all attacks are staged |
| L29 | APPRAISE (SC5) hardly changes over time | Closed on 24 December. LUFlow and CSE-CIC-IDS2018 were measured in full against a rule written first, and neither passed as a stream in natural order. SC5 stays as the calm case. SC6 and SC7, which repeat SC3 and SC4 on CSE-CIC-IDS2018, were added (protocol 1.2, §11.6). What remains is a stated limit: no natural stream with a large, lasting change |
| L31 | Oversized packets in CIC-IDS2017 (Pietikäinen 2026) | Closed on 24 December. Added to the thesis (§2.12.3). No extra run is planned: the attack rows of SC6 and SC7 hold no such packets, so they show whether the results need that trace |
| L24 | Liu et al. (2022), the error study of CIC-IDS2017 | Read in full. It supports the cleaning rules and the planned analysis on corrected data in protocol 1.1. No change needed (thesis §2.12) |
| L15 | 32 bundled entries | Split, merged, or moved to a separate list of 14 groups that are not used as evidence |
| L25 | The corrected CIC-IDS2017 | Obtained on 23 December; hash and row counts recorded (thesis §2.12.3). All four scenarios can be built. No design change |
| L1 | CRISPR-AF | Read in full on 23 December. It meets no kill condition; RQ2 stands (gap, Amendment 5; thesis §2.11.2.3) |
| L27 | Outdated count in the gap document | Corrected by Amendment 5: 22 studies, 3 for the trigger. Amendment 7 then raised it to 24, still 3 for the trigger |
| L5 | Delany & Bridge (2007) | Read in full on 23 December. It meets no kill condition; the evidence for RQ2 stays mixed (thesis §2.11.1.4) |
| L12 | References without a confirmed record | None left: 19 were identified, and 24 were removed, the last five by the owner's decision of 23 December |
| L2 | How APPRAISE was labelled | The owner read §3.1 on 23 December: attacks came from separate attacking machines, labelling was manual, and nothing contradicts the rule. SC5 is no longer conditional (decision log) |
| L22 | Backup of `private/` and `data/` | Closed on 23 December. `private/` is now a repository of its own, pushed to a private GitHub repository. By the owner's decision `data/` is not backed up: the datasets are public and can be downloaded again |
| L20 | University rules for the thesis | Closed by the owner on 23 December: not relevant |
| L21 | Licence and citation file | Closed by the owner on 23 December: not relevant |
| L26 | The feature list for the corrected dataset | Fixed on 23 December, before any run: the 68 columns that match the 68 protocol features (thesis §2.12.3) |
| L18 | The owner's reading of Chapters 1–4 | Read and accepted by the owner on 23 December (decision log) |
| L3, L19 | Outside review of the design and of Stage 1 | Dropped by the owner on 23 December: the study does without one. The thesis states it as a limitation |
| L13 | 61 passages that could not be compared with their source | Settled on 23 December: 57 compared with a source opened since, reworded to what could be read, or removed. The other 4 only say that HOIDS is unread (L4). The class counts of Irwin & Friedman still do not add up; the paper could not be opened again, and the thesis says so |
| L14 | 4 background works read only in their opening lines | Closed on 23 December without the originals, which are behind paywalls: the library's sign-in site has an expired security certificate. The content cited from McCloskey & Cohen, Page and Shapley was confirmed in later works that describe it; for Umer et al. the publisher's abstract was read. `references.md` says so |
| L16 | Full texts searched, not read through | The 29 works the chapters lean on most were read in full on 23 December. No kill condition is met; the corrections are in Amendment 8. Less important works keep their stated reading level |

Reduced, not closed:

| # | Before | Now | What happened |
|---|---|---|---|
| L10 | 13 works | 5 | INSOMNIA, the AMRules journal version, Ventorim Nunes et al., Helios and Axon opened in full text; FedTrident searched. SFC-NIDS and DyNA-IDS dropped: the thesis does not cite them |
| L9 | 7 works | 2 | 5 swept with OpenAlex: 19 citing works, none maintains a rule layer under drift |
