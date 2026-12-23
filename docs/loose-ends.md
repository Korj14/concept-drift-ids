# Loose ends

Everything from Stages 1 and 2 that could not be closed, as of 23 December 2026. The changes to the gap and the design that Round 7 called for have been made (decision log). An item leaves the list only with proof: a document, a commit or a recorded decision. Closed items move to the last section.

**Who** names the person who has to act. "Claude" items need no input, only time or access.

## 1. Could change the gap or the design

| # | Item | Why it is open | What closes it | Who | Needed before |
|---|---|---|---|---|---|
| L4 | **HOIDS** (De Paola et al., 2026), doi 10.1016/j.jnca.2026.104556. A hybrid online detector; bears on the comparator design | Closed access. The library has no ScienceDirect. The owner e-mailed the authors on 23 December. On hold until the paper arrives | The full text, then a reading | Owner, then Claude | Submission |
| L28 | **Two comparisons that reviewers are likely to ask for:** an arm that rebuilds the whole rule layer from the current detector at each update, and an established adaptive method from the literature | Found on 23 December, after the freeze. All arms are now versions of our own system | The owner's decision. If yes: a dated amendment of the protocol before any outcome exists, and the code in Stage 3 | Owner, then Claude | The experiments (Stage 5); best before coding |
| L29 | **APPRAISE (SC5) hardly changes over time**, and its one attack wave ends before maintenance can respond ([`design-review.md`](design-review.md), Part 3) | Measured on 23 December, after the freeze. SC5 is the only natural environment, and the gap (§8) makes the second dataset a condition for Q1 | The owner's decision. Proposed: keep SC5 as the calm case and add a third dataset (LUFlow or CSE-CIC-IDS2018), by a rule written before the choice: change clearly above noise, lasting longer than one maintenance transaction | Owner, then Claude | Coding of the scenarios |
| L30 | **No early check that an effect can appear at all.** The protocol uses no pilot data (§8.5) | If the detector is near-perfect after the change, stale rules may cost nothing, and this would be seen only after all runs | The owner's decision. Proposed: a small check on CIC-IDS2017 rows that no scenario uses, frozen rules against no rules only, with a go or no-go rule written first. Needs an amendment | Owner, then Claude | The experiments (Stage 5) |
| L31 | **Oversized packets in CIC-IDS2017** mark most Hulk and DDoS rows (Pietikäinen 2026) | Published on 8 December 2026. Known to the project since 23 December | Add the paper to the thesis, and decide on a sensitivity run without the packet-length features | Claude | The amendment, if one is made |

## 2. Literature coverage

| # | Item | Why it is open | What closes it | Who | Needed before |
|---|---|---|---|---|---|
| L6 | **Re-run of the search** | Due later | One run between mid-January and mid-February 2027, one before submission | Claude | Those dates |
| L7 | **Scopus and Lens** | No institutional access; Lens repeats its verification step | Access, or a stated limitation | Owner | Submission |
| L8 | **Regional databases and late-2026 conference programmes** | Only partly covered | Included in the re-run (L6), or a stated limitation | Claude | Submission |
| L9 | **Forward citations** of Visman and Oluwakemi et al. | Not in the index used. The other five were swept on 23 December | Repeated during the re-run (L6) | Claude | Submission |
| L10 | **Works on which only an abstract could be read:** Olaymi, Qian et al. (O-EBRB), Pawlicki et al., Keinan et al., and the LNCS version of Simonetto et al. (the workshop version was read) | Tried again through the library on 23 December, which now works. These are outside its subscription | An author's copy; or the reading level stays stated | Claude | Submission |
| L11 | **Watch list:** the QuickSign group, and new work on maintaining distilled rules | Continuing | Checked at each re-run | Claude | Each re-run |

## 3. Records and passages in the thesis

| # | Item | Why it is open | What closes it | Who | Needed before |
|---|---|---|---|---|---|
| L17 | **No de-duplicated count of search records and no exclusion log** | Not kept during rounds 1–6; cannot be rebuilt | Stays a stated limitation (thesis §2.1.13) | – | – |

## 4. Housekeeping

| # | Item | What closes it | Who | Needed before |
|---|---|---|---|---|
| L23 | The abstract is provisional, Chapters 5–8 are unwritten, and Chapter 2 is long | Written with Stages 3–7; Chapter 2 is condensed at the end | Claude | Stage 7 |

## Closed

Closed on 22 and 23 December 2026. The proof is in the commits "Close loose ends: sources read, references settled" and "Close more loose ends: corrected dataset, passages, citations".

| # | Item | Result |
|---|---|---|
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
