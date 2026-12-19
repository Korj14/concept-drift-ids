# SC5 source audit, part 1: UGR'16 label extracts

**Date:** 19 December 2026. **Status:** source facts only. No detector was trained, no arm was scored, and no v2 outcome exists.
**Selection record:** [`sc5-dataset-selection.md`](sc5-dataset-selection.md). **Receipt:** [`data/manifests/v2_sc5_ugr16_extract_receipt_v1.json`](../../../data/manifests/v2_sc5_ugr16_extract_receipt_v1.json) gives every file's URL, size and SHA-256, with per-file rows, labels and time ranges.

## 1. What was obtained

- **Files.** With the user's permission, 127 files were downloaded from the producer's site (`https://nesg.ugr.es/nesg-ugr16/download/...`): 3,171,007,185 bytes in all, kept in the git-ignored `data/raw/ugr16/`.
  - **Per-label extract archives:** 104, one per label type and week. Each holds only the flows the producer gave that label.
  - **Per-minute attack-timing files:** 23 (`attack_ts_<week>.csv`).
- **Checks.** Every size matched the server's Content-Length. Archives were read in memory and never unpacked to disk.
- **What is not yet obtained.** The full weekly labelled CSVs, which hold the background flows, have not been downloaded: 22 archives of 0.6–15.2 GB each, about 239 GB compressed.
- **April week 1 (1–3 April 2016)** is listed by the producer, but both of its files return HTTP 404.

## 2. Format

- **Row format.** Every one of the 328,880,751 rows has 13 comma-separated fields and no header row. The order matches nfdump's CSV export: end time, duration, source and destination address, source and destination port, protocol, TCP flags, forwarding status, type of service, packets, bytes and label. The producer does not document the column names, so they are inferred from nfdump.
- **Timestamps.** `YYYY-MM-DD HH:MM:SS`, at 1-second resolution.
- **Addresses** fall in ranges such as 42.219.x.x, consistent with the nfanon anonymisation reported by secondary sources.
- **Label strings, as found:** `dos`, `scan11`, `scan44`, `nerisbotnet`, `anomaly-spam`, `anomaly-sshscan`, `anomaly-udpscan` and `blacklist`. They match the timing files' column names. The `background` string is not in the extracts and is confirmed only when a weekly file is read.

## 3. Label volumes (rows)

| Label | Calibration, 18 Mar – 26 Jun | Test, 27 Jul – 29 Aug | Target (selection §6) |
|---|---:|---:|---|
| anomaly-sshscan | 105,280,174 | 64 | attack |
| anomaly-spam | 23,844,985 | 77,617,019 | attack |
| anomaly-udpscan | 0 | 990,231 | attack |
| dos (injected) | 0 | 9,256,105 | attack |
| scan44 (injected) | 0 | 4,521,175 | attack |
| scan11 (injected) | 0 | 1,002,679 | attack |
| nerisbotnet (injected) | 0 | 1,681,529 | attack |
| blacklist | 86,672,847 | 18,013,943 | benign |

- **The attack labels are very bursty in time.**
  - SSH scans: about 105 million rows between 10 and 22 April, and a few dozen rows in other weeks.
  - Spam: large in late March, in April week 3, in May week 4 and in June week 4 (14.3 million rows), then very large in August weeks 1–2.
  - UDP scans: only on 1 August.
- **The injected attacks** run from 27 July (just before midnight) to 9 August, 11:49. The botnet ends on 8 August, 23:59.
- **Background volume is unknown** until the weekly files are read. Secondary sources put the whole dataset at about 17 billion flows, so attacks are likely a small share overall, with large local bursts.

## 4. Chronology

- **Two blocks, not one continuous span.**
  - *Calibration:* 18 March to 26 June. Within it, 1–5 April is missing (4–5 April is not covered by any week, and April week 1's files are unavailable).
  - *Gap:* nothing from 27 June to 26 July.
  - *Test:* 27 July to 29 August, 09:27; the last file covers only the morning of 29 August.
- **Rows are not in time order within files.** 53,802,806 adjacent pairs run backwards; nfdump writes flows per collector file, not globally by time. The stream therefore has to be sorted by timestamp, with a fixed tie-break, because many flows share a second.
- **Misdated rows:** 133 rows of the March week 5 blacklist file are dated 16–17 May, apparently a collector clock fault. No other file has rows dated more than a week from its main mass.

## 5. Void conditions (selection §5)

| Condition | Result |
|---|---|
| 1. Producer terms forbid this research use | **Not met.** The producer publishes no licence or terms, only a copyright notice and the reference to cite. Nothing forbids research use. We will cite, and we will not redistribute |
| 2. Labelled files unobtainable, or byte identity unfixable | **Not met** for the extracts: all 127 are hashed. The weekly files are fixed by hash when they are obtained |
| 3. Calibration months hold no attack-labelled flows | **Not met.** Calibration holds 23.8 million spam rows and 105.3 million SSH-scan rows |
| 4. Published files lack the documented labels | **Not met** for the extracts. `background` is confirmed when the first weekly file is read |

The selection of UGR'16 stands.

## 6. Corrections to the selection record

The selection record is a frozen record, so it is not edited. These corrections apply to it:
- It describes "a continuous natural chronology of about four months". In fact there are two blocks: 18 March to 26 June, less 1–5 April, and 27 July to 29 August, separated by a one-month gap. Natural time order holds within each block. The rationale stands, because UGR'16 is still the only production-network candidate with months of natural order. The gap must be handled explicitly in the SC5 protocol.
- The detected UDP scans occur only in the test block (1 August), not in both sets.
- The selection record says the injected attacks are "confined to the test months". More precisely, they are confined to 27 July – 9 August.

## 7. Consequences for the SC5 scenario protocol

These are fixed now. They keep the commitment that weeks are never chosen from label counts, which are now known:
- **No week selection.** SC5 uses every available week, all 22 with labelled CSVs, reduced by one fixed, label-blind sampling rate. That rate is set from total row counts alone.
- **Stream order.** Sort by timestamp, breaking ties by producer file order and then line order. This makes the order deterministic and independent of labels.
- **Volume.** The weekly archives total about 239 GB compressed, against about 77 GB of free disk. They will be streamed one at a time: download, hash, sample, then delete the archive and keep only the hash and the sample. This needs the user's separate permission, with file names and sizes stated when asking.
- **Prevalence.** Attack prevalence changes sharply and naturally over time. MAIN §11.9 excludes prior-probability shift from the study's claims, so SC5 results carry the mechanism label "natural drift of production ISP background traffic, with scheduled injection of synthetic attacks" and a statement that prevalence varies naturally.
- **Disclosure.** The protocol author has seen the per-week label counts before fixing the SC5 train, development and stream split. The G1 reviewer is asked to check that the split rule does not exploit them.

## 8. Not yet confirmed

- the `background` label string;
- background volumes and total flow counts per week;
- the producer's column names;
- whether the weekly CSVs repeat the extracts' rows exactly. Each extract should be a subset of its week's file; this is checked when the weekly files are read.
