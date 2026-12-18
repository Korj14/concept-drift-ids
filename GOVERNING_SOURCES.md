# Governing Source Register

This file records the exact project-source documents governing future work. The documents themselves remain in the project Sources area; their raw bytes are not duplicated into the Git repository.

## Current authority set

| Priority | Source document | SHA-256 | Size (bytes) | Role |
| ---: | --- | --- | ---: | --- |
| 1 | `MAIN - Concept_Drift_NIDS_Research_Gap_Doctrine.docx` (revision of 18 December 2026: research gap v2, with Amendments 1 and 2 in Sections 11.8 and 11.9) | `358f9e1b49355e39fdf1e1180a1b831542e22463bc5bb01586a413b2ccdfbb1e` | 65,523 | Highest scientific authority: research gap, causal logic, retrospective-assumption doctrine, publication-level control standard, evidentiary conditions |
| 2 | `Reconciled_Pre-Stage_3_and_Stage_3_Implementation_Plan_Post_Stage9_Stage9_5_Gate.docx` (post-Stage-9 §R/§V, revised 18 December 2026 for research gap v2, wording aligned with MAIN 19 December 2026) | `e859f2d45ce2bd4d49797f4567b8cf1c0d9eead17ee20510316c8fd5dcb6ee3c` | 72,569 | Authoritative operational protocol, including retrospective audit, B robustness closure, pre-C/D freeze gates and later validation obligations |

## Repository-resident governing specification (adopted 18 December 2026)

| Scope | Document | SHA-256 (current) | Size (bytes) | Role |
| --- | --- | --- | ---: | --- |
| Research gap, research questions, novelty boundary, claim rules, design requirements | [`docs/research-gap-v2.md`](docs/research-gap-v2.md) | `9f5a9e0858134af913914b35d3acf3a331e045a0aa28dce919c45596c136c491` | 27,725 | Governing as MAIN's repository copy (MAIN Sections 3 and 11). By the user's adjudication of 18 December 2026 it superseded the MAIN gap wording dated before that day |

MAIN was revised on 18 December 2026 to carry this gap: Section 3 holds the exact wording, and the new Section 11 holds the research questions, corrections, design requirements, claim rules and residual risks. The Reconciled plan was revised to match. MAIN and this specification are consistent. A wording check on 19 December 2026 made the specification's §2 reproduce MAIN Section 3 word for word and removed paraphrases that had dropped qualifiers. MAIN keeps priority 1. This specification is the detailed repository copy of the estimands, construct definitions and design requirements. If the two ever diverge, that is a stop for explicit adjudication.

Hash history:
- `439c1929…` (20,459 bytes) at adoption (PR #27);
- `b1e7abaf…` (20,430 bytes) after the project title was recorded in §8, with no change to the gap, RQs or requirements (PR #28);
- `4d6c8bd1…` (23,077 bytes) after Amendment 1 (§11): four operator groups, and the RQ1 primary as a difference-in-differences (PR #31);
- `eaedc8a1…` (26,647 bytes) after Amendment 2 (§12): scope and definitions (PR #32);
- `d3fec7b0…` (26,818 bytes) after the documentation restructure (18 December 2026): the file moved from `RESEARCH_GAP_V2_GOVERNING_SPECIFICATION_2026_12_18.md` to `docs/research-gap-v2.md`, and its pointer to the retired 16 December proposal became a permanent link. No wording of the gap changed;
- current hash after alignment with MAIN (19 December 2026): §2 now reproduces MAIN Section 3 verbatim, in place of a list layout with the questions rephrased. The status note, the contribution statement, the Stage-9 correction (§5 item 6), kill condition (d) and a D3 example now follow MAIN's wording. No research question, estimand or design requirement changed.

Update-rule assessment for this change:
1. The hash is recorded above.
2. Directives are compared in §5–§7 of the specification.
3. Classification: a prospective scope revision of the research question set. It is neither a restart-triggering defect in accepted evidence nor a retroactive change to it.
4. All frozen artifacts are preserved.
5. `METHODOLOGY_LEDGER.md` carries the entry.
6. This register is committed before any further scientific milestone.

### Superseded current-authority identities

These were the current authority set before the 18 December 2026 revision. They governed every artifact frozen between their registration and that date: Stage 8, Stage 9, Stage 9.5, and the Stage 10A/B/C protocols and manifests. Archived copies are kept under `private/history/`.

| Source document | SHA-256 | Size (bytes) | Period |
| --- | --- | ---: | --- |
| `MAIN - Concept_Drift_NIDS_Research_Gap_Doctrine.docx` (doctrine of 7 October 2026) | `c3f1fed692ff0478c221925fca5c311380617a993e7ebf0021af2e05a362ab66` | 58,895 | until 18 December 2026 |
| `MAIN - Concept_Drift_NIDS_Research_Gap_Doctrine.docx` (v2 revision, before Amendment 1) | `d48ac985d67ae06058d1f2bf7c5c1875ae0ac07a31bdd04b9f99e17d70dc6e24` | 63,917 | 18 December 2026, until Amendment 1 the same day; governed no frozen artifact |
| `MAIN - Concept_Drift_NIDS_Research_Gap_Doctrine.docx` (with Amendment 1) | `a7e0f2e4d55a9c9e837ab794be9438e5c3cc46a34b9ab62df0fdfdb344b5f52c` | 64,645 | 18 December 2026, until Amendment 2 the same day; governed no frozen artifact |
| `MAIN - Concept_Drift_NIDS_Research_Gap_Doctrine.docx` (with Amendments 1–2) | `c53a2c418fe6bb4771cc0ac84f3c333fb515b81ccfe22e9eebd7e23153401328` | 65,601 | 18 December 2026, until its two repository-copy pointers were updated to `docs/research-gap-v2.md` the same day; governed no frozen artifact |
| `Reconciled_Pre-Stage_3_and_Stage_3_Implementation_Plan.docx` (registered priority 2) | `05378ef14437f037bab0aa77853a16980b4fc60ac303398acc1cc293bdd32bdb` | 56,775 | until the post-Stage-9 §R/§V revision |
| `Reconciled_..._Post_Stage9_Stage9_5_Gate.docx` (post-Stage-9 §R/§V; cited by the resume, but never registered here before 18 December 2026) | `94107be9dd29d054e5586a203919f933e47e199f145927863999990f621ca8c7` | 71,456 | until 18 December 2026 |
| `Reconciled_..._Post_Stage9_Stage9_5_Gate.docx` (revised for research gap v2) | `2e948eff45d709204f2d7d15951d6333ae350c3e0670fce73464f51ee16f1070` | 72,434 | 18 December 2026, until its wording was aligned with MAIN on 19 December 2026; governed no frozen artifact |

The 94107be9 plan was the operative priority-2 source cited by the resume, but this register still listed 05378ef1. That register lag is closed by this revision.

## Historical authority set for already-frozen A/B evidence

The following hashes were the governing source identities when the frozen Stage-3/System-A/System-B artifacts were created. They remain historically correct provenance and MUST NOT be rewritten inside accepted manifests:

| Source document | Historical SHA-256 | Historical size |
| --- | --- | ---: |
| `MAIN - Concept_Drift_NIDS_Research_Gap_Doctrine.docx` | `f0700fc28e5c49ee50a6fab73db870725006ba52541a0d9cf4b285ccbe143a8f` | 55,780 |
| `Reconciled_Pre-Stage_3_and_Stage_3_Implementation_Plan.docx` | `83d1e101a525e840a1235743ac5fc050ca560f228df047bee17a84e80cbf3082` | 50,623 |

The revised documents were created after corrected System-B v2 evidence had been frozen. Their directives therefore govern new diagnostics, robustness analyses and future C/D work prospectively. They do not retroactively alter A/B treatment identities.

## Precedence

If the operational plan conflicts with MAIN on scientific validity, causal isolation, trigger semantics, preprocessing, information timing, inference, symbolic lifecycle, reproducibility, or external-validity limits, MAIN governs.

Where MAIN is silent on implementation detail, the Reconciled plan governs.

## Update rule

When either source document changes:

1. compute and record the new raw-file SHA-256;
2. compare the changed directives against repository code, manifests, protocols, analysis plans, and governance files;
3. document whether the change is a restart-triggering defect, an additive sensitivity/diagnostic, or a later generalization obligation;
4. preserve previously frozen experimental artifacts rather than silently rewriting them;
5. update `METHODOLOGY_LEDGER.md` and the experimental-control register;
6. commit the revised source register before the next scientific milestone is accepted.

A source-document update does not automatically invalidate prior evidence. Its implications must be assessed explicitly against the freeze point at which that evidence was produced.
