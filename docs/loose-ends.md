# Loose ends

Everything from Stages 1 and 2 that could not be closed, as of 22 December 2026. The gap and design changes that follow Round 7 have been made (decision log), so this list is next. An item leaves the list only with proof: a document, a commit or a recorded decision. Closed items move to the last section.

**Who** names the person who has to act. "Claude" items need no input, only time or access.

## 1. Could change the gap or the design

| # | Item | Why it is open | What closes it | Who | Needed before |
|---|---|---|---|---|---|
| L1 | **CRISPR-AF** (Muruganandham et al., 2026), [doi 10.1016/j.procs.2026.08.338](https://doi.org/10.1016/j.procs.2026.08.338). A firewall that maintains its own signature memory; bears on kill condition (d), hence RQ2 | Open access, but the publisher blocks automated access | The PDF in `private/literature-review/sources/`, then a full reading | Owner downloads, Claude reads | Any claim about RQ2 |
| L2 | **How APPRAISE was labelled** (§3.1 of the paper). Claude's reading: separate attacker and legitimate networks, labelled manually, no procedure described | The protocol (§11.4) requires a person | The owner reads §3.1 and confirms or contradicts | Owner | Any SC5 run (Stage 5) |
| L3 | **Independent review of the design** | Postponed by the owner | A reviewer completes Part 1 of [`design-review.md`](design-review.md) | Owner | Best before Stage 5 |
| L4 | **HOIDS** (De Paola et al., 2026), doi 10.1016/j.jnca.2026.104556. A hybrid online detector; bears on the comparator design | Closed access; the owner has requested a copy | The full text, then a reading | Owner, then Claude | Submission |
| L5 | **Delany & Bridge (2007)**: compares retention and forgetting policies | Only the abstract could be opened | The chapter (ICCBR 2007, LNCS 4626) | Owner or Claude | Submission |
| L25 | **The corrected dataset is not downloaded,** so its row counts are unknown. SC1–SC4 may not all be buildable from it | It needs the owner's approval of the download | The files, their hash and the supply counts | Owner approves, Claude does it | The corrected-data runs (Stage 5) |

## 2. Literature coverage

| # | Item | Why it is open | What closes it | Who | Needed before |
|---|---|---|---|---|---|
| L6 | **Re-run of the search** | Due later | One run between mid-January and mid-February 2027, one before submission | Claude | Those dates |
| L7 | **Scopus and Lens** | No institutional access; Lens repeats its verification step | Access, or a stated limitation | Owner | Submission |
| L8 | **Regional databases and late-2026 conference programmes** | Only partly covered | Included in the re-run (L6), or a stated limitation | Claude | Submission |
| L9 | **Forward citations** of Frost et al., Matsuno, Suzuki, Visman, RuleGuild, HOIDS and Oluwakemi et al. | Not swept | A sweep during the re-run (L6) | Claude | Submission |
| L10 | **Works read only as abstracts:** Helios, Axon, FedTrident, Olaymi, Qian et al., Pawlicki et al., SFC-NIDS, DyNA-IDS, Keinan et al., and the LNCS version of Simonetto et al. (the workshop version was read) | No full text through the library | The full texts, or the reading level stays stated | Claude | Submission |
| L11 | **Watch list:** the QuickSign group, and new work on maintaining distilled rules | Continuing | Checked at each re-run | Claude | Each re-run |

## 3. Records and passages in the thesis

| # | Item | Why it is open | What closes it | Who | Needed before |
|---|---|---|---|---|---|
| L12 | **7 references without a confirmed record** ("No record found" and not "Identified since" in [`references.md`](../thesis/references.md)): five Chinese records, one Russian and one Portuguese thesis | Seen in a university or CNKI catalogue, not in Crossref or Google Scholar. The Portuguese one is known by its number only | Each catalogue record opened again, or the reference is removed | Claude | Submission |
| L13 | **166 passages** in 84 entries that could not be compared with their source. The largest: Simonetto et al. (18, read in the workshop version) | The source could not be opened | Opened, reworded or removed | Claude | Submission |
| L14 | **14 background works** known only from their record (5) or a one-line summary (9) | No abstract was available | Each opened | Claude | Submission |
| L16 | **Full texts searched, not read through** | Time | The works a chapter leans on are read in full | Claude | Submission |
| L17 | **No de-duplicated count of search records and no exclusion log** | Not kept during rounds 1–6; cannot be rebuilt | Stays a stated limitation (thesis §2.1.13) | – | – |

## 4. Review by people

| # | Item | What closes it | Who | Needed before |
|---|---|---|---|---|
| L18 | Chapters 1–4 have not been read by the owner | The owner reads them | Owner | Submission |
| L19 | Nobody outside the project has reviewed Stage 1, and all citation checks were made by Claude | A supervisor or colleague reviews the gap and samples the citations | Owner | Submission |
| L20 | The university's rules for the thesis (format, length, use of AI) are not recorded | The rules, noted in [`status.md`](status.md) | Owner | Stage 7 |

## 5. Housekeeping

| # | Item | What closes it | Who | Needed before |
|---|---|---|---|---|
| L21 | The public repository has no licence and no citation file | The owner chooses a licence | Owner | Publication |
| L22 | No backup is recorded for `private/` and `data/`, which are not on GitHub | The owner confirms one | Owner | Stage 3 |
| L23 | The abstract is provisional, Chapters 5–8 are unwritten, and Chapter 2 is long | Written with Stages 3–7; Chapter 2 is condensed at the end | Claude | Stage 7 |

## Closed

Closed on 22 December 2026. The proof is in the commit "Close loose ends: sources read, references settled".

| # | Item | Result |
|---|---|---|
| L24 | Liu et al. (2022), the error study of CIC-IDS2017 | Read in full. It supports the cleaning rules and the planned analysis on corrected data in protocol 1.1. No change needed (thesis §2.12) |
| L15 | 32 bundled entries | Split, merged, or moved to a separate list of 14 groups that are not used as evidence |

Reduced, not closed:

| # | Before | Now | What happened |
|---|---|---|---|
| L10 | 13 works | 10 | INSOMNIA, the AMRules journal version and Ventorim Nunes et al. read in full |
| L12 | 42 | 7 | 18 identified, 18 removed; one bundled thesis became a single entry without a record |
| L13 | 286 (first given as 283) | 166 | 88 compared with a source opened since, 30 removed with their references, 2 with a placeholder |
| L14 | 29 | 14 | 15 read at abstract level or in part |
