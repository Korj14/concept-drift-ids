# Loose ends

Everything from Stages 1 and 2 that could not be closed, as of 23 December 2026. The gap and design changes that follow Round 7 have been made (decision log), so this list is next. An item leaves the list only with proof: a document, a commit or a recorded decision. Closed items move to the last section.

**Who** names the person who has to act. "Claude" items need no input, only time or access.

## 1. Could change the gap or the design

| # | Item | Why it is open | What closes it | Who | Needed before |
|---|---|---|---|---|---|
| L3 | **Independent review of the design** | Postponed by the owner | A reviewer completes Part 1 of [`design-review.md`](design-review.md) | Owner | Best before Stage 5 |
| L4 | **HOIDS** (De Paola et al., 2026), doi 10.1016/j.jnca.2026.104556. A hybrid online detector; bears on the comparator design | Closed access. The library has no ScienceDirect. The owner e-mailed the authors on 23 December. On hold until the paper arrives | The full text, then a reading | Owner, then Claude | Submission |

## 2. Literature coverage

| # | Item | Why it is open | What closes it | Who | Needed before |
|---|---|---|---|---|---|
| L6 | **Re-run of the search** | Due later | One run between mid-January and mid-February 2027, one before submission | Claude | Those dates |
| L7 | **Scopus and Lens** | No institutional access; Lens repeats its verification step | Access, or a stated limitation | Owner | Submission |
| L8 | **Regional databases and late-2026 conference programmes** | Only partly covered | Included in the re-run (L6), or a stated limitation | Claude | Submission |
| L9 | **Forward citations** of Visman and Oluwakemi et al. | Not in the index used. The other five were swept on 23 December | Repeated during the re-run (L6) | Claude | Submission |
| L10 | **Works read only as abstracts:** Olaymi, Qian et al. (O-EBRB), Pawlicki et al., Keinan et al., and the LNCS version of Simonetto et al. (the workshop version was read) | Tried again through the library on 23 December, which now works. These are outside its subscription | An author's copy; or the reading level stays stated | Claude | Submission |
| L11 | **Watch list:** the QuickSign group, and new work on maintaining distilled rules | Continuing | Checked at each re-run | Claude | Each re-run |

## 3. Records and passages in the thesis

| # | Item | Why it is open | What closes it | Who | Needed before |
|---|---|---|---|---|---|
| L13 | **61 passages** in 21 entries that could not be compared with their source. The largest: Simonetto et al. (18, read in the workshop version), Alencar et al. (7), HOIDS (4). Also check the class counts of Irwin & Friedman (2008), which do not add up | The source could not be opened | Opened, reworded or removed | Claude | Submission |
| L14 | **4 background works** of which only the opening lines were read: McCloskey & Cohen, Page, Shapley, Umer et al. | Outside the library's subscription. JSTOR offers Page for free reading with a personal account | Each opened | Claude | Submission |
| L16 | **Full texts searched, not read through.** On 23 December 25 key IEEE and ACM papers were opened: one read in full, 24 searched. About 70 less important ones stay at abstract level | Time | The works a chapter leans on are read in full | Claude | Submission |
| L17 | **No de-duplicated count of search records and no exclusion log** | Not kept during rounds 1–6; cannot be rebuilt | Stays a stated limitation (thesis §2.1.13) | – | – |

## 4. Review by people

| # | Item | What closes it | Who | Needed before |
|---|---|---|---|---|
| L18 | Chapters 1–4 have not been read by the owner. Claude read them through and corrected them on 23 December | The owner reads them once the other loose ends are settled (owner's decision, 23 December) | Owner | Submission |
| L19 | Nobody outside the project has reviewed Stage 1, and all citation checks were made by Claude | A supervisor or colleague reviews the gap and samples the citations | Owner | Submission |

## 5. Housekeeping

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

Reduced, not closed:

| # | Before | Now | What happened |
|---|---|---|---|
| L10 | 13 works | 5 | INSOMNIA, the AMRules journal version, Ventorim Nunes et al., Helios and Axon opened in full text; FedTrident searched. SFC-NIDS and DyNA-IDS dropped: the thesis does not cite them |
| L13 | 286 (first given as 283) | 61 | 175 compared with a source opened since, 48 removed with their references, 2 with a placeholder |
| L14 | 29 | 4 | 25 read at abstract level, in part, or searched in full |
| L9 | 7 works | 2 | 5 swept with OpenAlex: 19 citing works, none maintains a rule layer under drift |
