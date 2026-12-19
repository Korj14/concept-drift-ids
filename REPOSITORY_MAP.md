# Repository map

This page only says where things are. Project state is in [the current state](docs/current-state.md). Authority and rules are in the documents it names.

## Naming

- **Upper-case files at the root are frozen records.** Accepted code, CI or frozen manifests cite them by exact path, and most also by hash. Moving or renaming one would break replay of accepted results, so they keep their historical names. Read them through the groups below.
- **Everything else lives in [`docs/`](docs/).** Names are lower-case and hyphenated, and say what the document is: `<subject>-<kind>.md`. There are no dates. A version number appears only where sibling versions coexist.
- **New documents go in `docs/`.** A record of finished work goes in `docs/records/<stage>/`.

## Start here

| You want | Go to |
|---|---|
| Where the project stands and what happens next | [`docs/current-state.md`](docs/current-state.md), the only state authority. The copy on `stage10a-governance` wins any conflict |
| The research gap, questions and claim rules | MAIN, `private/governing/MAIN - Concept_Drift_NIDS_Research_Gap_Doctrine.docx` (not in Git), and its repository copy [`docs/research-gap-v2.md`](docs/research-gap-v2.md) |
| The v2 study design: arms, hypotheses, analysis, gates | [`docs/v2-study-protocol.md`](docs/v2-study-protocol.md) |
| Which document versions govern, with hashes | [`GOVERNING_SOURCES.md`](GOVERNING_SOURCES.md) |
| Why something was decided | [`METHODOLOGY_LEDGER.md`](METHODOLOGY_LEDGER.md), the full append-only record. On the integration branch, [`docs/decision-history.md`](https://github.com/Korj14/concept-drift-ids/blob/stage10a-migration-integration/docs/decision-history.md) indexes it by commit |
| How MAIN and the plan changed between versions | [`docs/source-versions.md`](https://github.com/Korj14/concept-drift-ids/blob/stage10a-migration-integration/docs/source-versions.md) (integration branch) |
| Literature review results | [`LITERATURE_WATCH.md`](LITERATURE_WATCH.md), the dated search log and verdicts. Full notes, papers and search records are in `private/literature-review/` (not in Git) |
| Instructions for Claude sessions | [`CLAUDE.md`](https://github.com/Korj14/concept-drift-ids/blob/stage10a-migration-integration/CLAUDE.md) (integration branch) |
| Setup and the Python environment | [`README.md`](README.md) |

## Private material (git-ignored, local only)

| Folder | Holds |
|---|---|
| `private/governing/` | The governing Word documents: MAIN and the Reconciled implementation plan |
| `private/history/` | Superseded versions of those documents, named by date and hash prefix |
| `private/literature-review/` | Literature-review notes, papers and search records |
| `private/audits/` | Private audit material |

## Registers and policies (root, maintained)

| File | Role |
|---|---|
| [`GOVERNING_SOURCES.md`](GOVERNING_SOURCES.md) | Register of governing sources, the authority order and hash history |
| [`METHODOLOGY_LEDGER.md`](METHODOLOGY_LEDGER.md) | Every methodological decision, append-only |
| [`RESEARCH_DOCTRINE.md`](RESEARCH_DOCTRINE.md) | Repository mirror of the MAIN research gap; CI checks its wording |
| [`EXPERIMENT_CONTROL_REGISTER.md`](EXPERIMENT_CONTROL_REGISTER.md) | Frozen experimental controls |
| [`Q1_ADVERSARIAL_AUDIT_REGISTER.md`](Q1_ADVERSARIAL_AUDIT_REGISTER.md) | Reviewer attacks and their dispositions |
| [`LITERATURE_WATCH.md`](LITERATURE_WATCH.md) | Literature search log, append-only |
| [`REPOSITORY_GOVERNANCE.md`](REPOSITORY_GOVERNANCE.md) | Branch, commit and evidence-handling rules |
| [`VISUALIZATION_POLICY.md`](VISUALIZATION_POLICY.md) | Figure rules |

## Design and stage records, by stage

| Stage | Records |
|---|---|
| Before Stage 3 | [`docs/records/pre-stage-3-readiness.md`](docs/records/pre-stage-3-readiness.md) |
| Stages 3–5: System A (neural) and System B (rules) | `SYSTEM_A_PROTOCOL.md`; `SYSTEM_B_*.md` (protocol, Q1 audit, robustness plan, R0.v2 correction plan, v2 evaluation protocol); `STAGE5_HANDOFF.md` |
| C/D design, frozen before Stage 8 | `C_D_*.md` (stream-time contract, drift monitor, neural adaptation, fusion threshold, final analysis, adversarial design audit); `D_SYMBOLIC_LIFECYCLE_PROTOCOL.md`; `D_TRIGGER_ABLATION_PROTOCOL.md`; `STATISTICAL_ANALYSIS_PLAN.md` (the Stage-8 analysis plan) |
| Stages 6–7: control plane and symbolic lifecycle | `STAGE6_*.md`, `STAGE7_*.md` |
| Stage 8: primary C/D experiment | `STAGE8_PRIMARY_EXECUTION_PROTOCOL.md`, its results interpretation, the Phase-C correction, and the symbolic mechanism audit (protocol, interpretation, corrections v1.1 and v1.2) |
| Stage 9: robustness | `STAGE9_PRESPECIFIED_ROBUSTNESS_PROTOCOL.md`, `STAGE9_IMPLEMENTATION.md`, `STAGE9_V1_1_EXECUTION_CORRECTION.md`, `STAGE9_ROBUSTNESS_INTERPRETATION.md` |
| Stage 9.5: independent assurance | Protocol `STAGE9_5_Q1_INDEPENDENT_ASSURANCE_PROTOCOL.md`. Work-package freezes, closures and corrections are in `STAGE9_5_*.md` at the root. Final disposition: [`docs/records/stage-9.5/terminal-acceptance.md`](docs/records/stage-9.5/terminal-acceptance.md). Other closures, blockers and point corrections are in [`docs/records/stage-9.5/`](docs/records/stage-9.5/). Retrospective: `STAGE9_5_ASSURANCE_DIVERSION_RETROSPECTIVE.md` |
| Stage 10 replication plan before v2 (frozen, not current) | Master `STAGE10_PLUS_MASTER_REPLICATION_SENSITIVITY_PROTOCOL_V1_1.md` (v1 kept as history); scenario protocols `STAGE10A_GOLDENEYE_…`, `STAGE10B_GRADUAL_BENIGN_…`, `STAGE10C_UNSEEN_BOT_…`; S-method candidate `STAGE10A_RS_S_METHOD_FREEZE_CANDIDATE_V0_2_2026_11_01.md`. Stage-10A engineering reviews and the second-environment eligibility criteria (which v2 uses for SC5): [`docs/records/stage-10a/`](docs/records/stage-10a/) |
| v2 study (current) | [`docs/research-gap-v2.md`](docs/research-gap-v2.md), [`docs/v2-study-protocol.md`](docs/v2-study-protocol.md); SC5 dataset selection: [`docs/records/v2/sc5-dataset-selection.md`](docs/records/v2/sc5-dataset-selection.md) and its source audit, [`docs/records/v2/sc5-ugr16-source-audit.md`](docs/records/v2/sc5-ugr16-source-audit.md) |

## Code, data and results

| Path | Holds |
|---|---|
| [`src/concept_drift_ids/`](src/concept_drift_ids/) | The package. By filename prefix: `preprocessing`, `frozen_preprocessing`, `scenario_*`, `stream_profile`, `data_audit` (data and scenarios); `system_a*`, `neural` (System A); `system_b*`, `symbolic` (System B); `cd_*` (C/D runtime, arms, lifecycle, Stage 8); `cd_stage9_*` (Stage 9); `stage10a_*` (Stage 10A); `governance.py` (hash pins for the governing sources) |
| [`run.py`](run.py), [`run_stage9.py`](run_stage9.py), [`scripts/`](scripts/) | Entry points for the accepted Stage-8 and Stage-9 runs |
| [`tools/stage9_5/`](tools/stage9_5/), [`tools/stage10/`](tools/stage10/) | Assurance and Stage-10 tooling |
| [`tests/`](tests/) | Unit tests at the top level; `tests/stage9_5/` and `tests/stage10/` by stage. `tests/test_governance_sources.py` pins the governing-source hashes |
| [`data/manifests/`](data/manifests/) | Frozen run configurations, scenario and protocol manifests, and assurance registers as JSON |
| [`data/rules/`](data/rules/), [`data/robustness/`](data/robustness/), [`data/transport/`](data/transport/) | R0 rule sets, robustness inputs, checkpoint-transport records |
| `data/raw/`, `data/interim/`, `artifacts/` | Original CIC-IDS2017 files and heavy local outputs (git-ignored) |
| [`results/frozen/`](results/frozen/) | Accepted Stage-8 and Stage-9 outputs. Never edit |
| [`results/robustness/`](results/robustness/), [`results/audits/`](results/audits/) | System-B robustness evaluations; assurance and audit outputs |
| [`.github/workflows/`](.github/workflows/) | CI. `stage3-unit.yml` is the "Research contract"; `stage9-unit.yml`, `stage9-5-*.yml` and `stage10*.yml` cover their stages |

## Branches

| Branch | Role |
|---|---|
| `stage10a-governance` | State authority and governance documents. Governance changes reach it through topic-branch pull requests |
| `stage10a-migration-integration` | Governance merged with the implementation. Also holds `CLAUDE.md`, `docs/decision-history.md`, `docs/source-versions.md` and Stage-10A code |
| `main` | The accepted Stage-9.5 milestone of 31 October 2026 |

## Renamed and retired documents

Older records and the frozen root documents cite documents by their former names. Use this table to resolve them. Each former name links to its last version at that path.

### Renamed (18 December 2026)

| Former name | Now |
|---|---|
| [`STAGE10A_CURRENT_STATE_AND_RESUME.md`](https://github.com/Korj14/concept-drift-ids/blob/56b59faa71be2d4195a600855cad65be925d62d9/STAGE10A_CURRENT_STATE_AND_RESUME.md) | [`docs/current-state.md`](docs/current-state.md) |
| [`RESEARCH_GAP_V2_GOVERNING_SPECIFICATION_2026_12_18.md`](https://github.com/Korj14/concept-drift-ids/blob/56b59faa71be2d4195a600855cad65be925d62d9/RESEARCH_GAP_V2_GOVERNING_SPECIFICATION_2026_12_18.md) | [`docs/research-gap-v2.md`](docs/research-gap-v2.md) |
| [`V2_STUDY_PROTOCOL.md`](https://github.com/Korj14/concept-drift-ids/blob/56b59faa71be2d4195a600855cad65be925d62d9/V2_STUDY_PROTOCOL.md) | [`docs/v2-study-protocol.md`](docs/v2-study-protocol.md) |
| [`PRE_STAGE_3_READINESS.md`](https://github.com/Korj14/concept-drift-ids/blob/56b59faa71be2d4195a600855cad65be925d62d9/PRE_STAGE_3_READINESS.md) | [`docs/records/pre-stage-3-readiness.md`](docs/records/pre-stage-3-readiness.md) |
| [`STAGE9_5_Q1_FORMAL_CLOSURE.md`](https://github.com/Korj14/concept-drift-ids/blob/56b59faa71be2d4195a600855cad65be925d62d9/STAGE9_5_Q1_FORMAL_CLOSURE.md) | [`docs/records/stage-9.5/formal-closure-candidate.md`](docs/records/stage-9.5/formal-closure-candidate.md) |
| [`STAGE9_5_TERMINAL_ACCEPTANCE_ADMINISTRATIVE_RECONCILIATION_2026_10_31.md`](https://github.com/Korj14/concept-drift-ids/blob/56b59faa71be2d4195a600855cad65be925d62d9/STAGE9_5_TERMINAL_ACCEPTANCE_ADMINISTRATIVE_RECONCILIATION_2026_10_31.md) | [`docs/records/stage-9.5/terminal-acceptance.md`](docs/records/stage-9.5/terminal-acceptance.md) |
| [`STAGE9_5_REPOSITORY_INTEGRATION_CLOSURE_2026_10_31.md`](https://github.com/Korj14/concept-drift-ids/blob/56b59faa71be2d4195a600855cad65be925d62d9/STAGE9_5_REPOSITORY_INTEGRATION_CLOSURE_2026_10_31.md) | [`docs/records/stage-9.5/repository-integration-closure.md`](docs/records/stage-9.5/repository-integration-closure.md) |
| [`STAGE9_5_PR21_INTEGRATION_DISPOSITION_2026_10_31.md`](https://github.com/Korj14/concept-drift-ids/blob/56b59faa71be2d4195a600855cad65be925d62d9/STAGE9_5_PR21_INTEGRATION_DISPOSITION_2026_10_31.md) | [`docs/records/stage-9.5/pr21-merge-exception.md`](docs/records/stage-9.5/pr21-merge-exception.md) |
| [`STAGE9_5_WORK_PACKAGE_ORDER_CONFORMANCE_CORRECTION.md`](https://github.com/Korj14/concept-drift-ids/blob/56b59faa71be2d4195a600855cad65be925d62d9/STAGE9_5_WORK_PACKAGE_ORDER_CONFORMANCE_CORRECTION.md) | [`docs/records/stage-9.5/work-package-order-correction.md`](docs/records/stage-9.5/work-package-order-correction.md) |
| [`STAGE9_5_7_CLAIM_SOURCE_APPEND_ONLY_COMPATIBILITY_V1_1.md`](https://github.com/Korj14/concept-drift-ids/blob/56b59faa71be2d4195a600855cad65be925d62d9/STAGE9_5_7_CLAIM_SOURCE_APPEND_ONLY_COMPATIBILITY_V1_1.md) | [`docs/records/stage-9.5/9.5-7-v1.1-claim-source-compatibility-correction.md`](docs/records/stage-9.5/9.5-7-v1.1-claim-source-compatibility-correction.md) |
| [`STAGE9_5_9_POST_RECOVERY_AUDIT_STATE_RECONCILIATION_V1_2.md`](https://github.com/Korj14/concept-drift-ids/blob/56b59faa71be2d4195a600855cad65be925d62d9/STAGE9_5_9_POST_RECOVERY_AUDIT_STATE_RECONCILIATION_V1_2.md) | [`docs/records/stage-9.5/9.5-9-v1.2-post-recovery-state-reconciliation.md`](docs/records/stage-9.5/9.5-9-v1.2-post-recovery-state-reconciliation.md) |
| [`STAGE9_5_6_HISTORICAL_RERUN_IDENTITY_REPLAY_BLOCKER.md`](https://github.com/Korj14/concept-drift-ids/blob/56b59faa71be2d4195a600855cad65be925d62d9/STAGE9_5_6_HISTORICAL_RERUN_IDENTITY_REPLAY_BLOCKER.md) | [`docs/records/stage-9.5/9.5-6-blocker-rerun-identity-replay.md`](docs/records/stage-9.5/9.5-6-blocker-rerun-identity-replay.md) |
| [`STAGE9_5_6_LARGE_ARTIFACT_ARCHIVE_BLOCKER.md`](https://github.com/Korj14/concept-drift-ids/blob/56b59faa71be2d4195a600855cad65be925d62d9/STAGE9_5_6_LARGE_ARTIFACT_ARCHIVE_BLOCKER.md) | [`docs/records/stage-9.5/9.5-6-blocker-large-artifact-archive.md`](docs/records/stage-9.5/9.5-6-blocker-large-artifact-archive.md) |
| [`STAGE9_5_1_V1_1_HASH_SEMANTICS_CORRECTION.md`](https://github.com/Korj14/concept-drift-ids/blob/56b59faa71be2d4195a600855cad65be925d62d9/STAGE9_5_1_V1_1_HASH_SEMANTICS_CORRECTION.md) | [`docs/records/stage-9.5/9.5-1-v1.1-hash-semantics-correction.md`](docs/records/stage-9.5/9.5-1-v1.1-hash-semantics-correction.md) |
| [`STAGE9_5_1_V1_2_1_STATIC_CLEANUP.md`](https://github.com/Korj14/concept-drift-ids/blob/56b59faa71be2d4195a600855cad65be925d62d9/STAGE9_5_1_V1_2_1_STATIC_CLEANUP.md) | [`docs/records/stage-9.5/9.5-1-v1.2.1-static-cleanup.md`](docs/records/stage-9.5/9.5-1-v1.2.1-static-cleanup.md) |
| [`STAGE9_5_2_V1_1_SUMMARY_SCHEMA_CORRECTION.md`](https://github.com/Korj14/concept-drift-ids/blob/56b59faa71be2d4195a600855cad65be925d62d9/STAGE9_5_2_V1_1_SUMMARY_SCHEMA_CORRECTION.md) | [`docs/records/stage-9.5/9.5-2-v1.1-summary-schema-correction.md`](docs/records/stage-9.5/9.5-2-v1.1-summary-schema-correction.md) |
| [`STAGE9_5_4_V1_1_R0_MUTATION_FIXTURE_CORRECTION.md`](https://github.com/Korj14/concept-drift-ids/blob/56b59faa71be2d4195a600855cad65be925d62d9/STAGE9_5_4_V1_1_R0_MUTATION_FIXTURE_CORRECTION.md) | [`docs/records/stage-9.5/9.5-4-v1.1-r0-mutation-fixture-correction.md`](docs/records/stage-9.5/9.5-4-v1.1-r0-mutation-fixture-correction.md) |
| [`STAGE9_5_5_SUPPLEMENTAL_7_8_STATIC_ASSURANCE_CLOSURE.md`](https://github.com/Korj14/concept-drift-ids/blob/56b59faa71be2d4195a600855cad65be925d62d9/STAGE9_5_5_SUPPLEMENTAL_7_8_STATIC_ASSURANCE_CLOSURE.md) | [`docs/records/stage-9.5/9.5-5-supplemental-static-closure.md`](docs/records/stage-9.5/9.5-5-supplemental-static-closure.md) |
| [`STAGE9_5_5_SUPPLEMENTAL_V1_7_DELTA_STATIC_FREEZE.md`](https://github.com/Korj14/concept-drift-ids/blob/56b59faa71be2d4195a600855cad65be925d62d9/STAGE9_5_5_SUPPLEMENTAL_V1_7_DELTA_STATIC_FREEZE.md) | [`docs/records/stage-9.5/9.5-5-supplemental-v1.7-delta-freeze.md`](docs/records/stage-9.5/9.5-5-supplemental-v1.7-delta-freeze.md) |
| [`STAGE9_5_5_SUPPLEMENTAL_V1_8_BASELINE_ISOLATION_CORRECTION.md`](https://github.com/Korj14/concept-drift-ids/blob/56b59faa71be2d4195a600855cad65be925d62d9/STAGE9_5_5_SUPPLEMENTAL_V1_8_BASELINE_ISOLATION_CORRECTION.md) | [`docs/records/stage-9.5/9.5-5-supplemental-v1.8-baseline-isolation-correction.md`](docs/records/stage-9.5/9.5-5-supplemental-v1.8-baseline-isolation-correction.md) |
| [`STAGE9_5_5_V1_2_ASSURANCE_HARDENING.md`](https://github.com/Korj14/concept-drift-ids/blob/56b59faa71be2d4195a600855cad65be925d62d9/STAGE9_5_5_V1_2_ASSURANCE_HARDENING.md) | [`docs/records/stage-9.5/9.5-5-v1.2-assurance-hardening.md`](docs/records/stage-9.5/9.5-5-v1.2-assurance-hardening.md) |
| [`STAGE9_5_5_V1_3_SYNTAX_CORRECTION.md`](https://github.com/Korj14/concept-drift-ids/blob/56b59faa71be2d4195a600855cad65be925d62d9/STAGE9_5_5_V1_3_SYNTAX_CORRECTION.md) | [`docs/records/stage-9.5/9.5-5-v1.3-syntax-correction.md`](docs/records/stage-9.5/9.5-5-v1.3-syntax-correction.md) |
| [`STAGE9_5_5_V1_4_ESCAPE_REPAIR.md`](https://github.com/Korj14/concept-drift-ids/blob/56b59faa71be2d4195a600855cad65be925d62d9/STAGE9_5_5_V1_4_ESCAPE_REPAIR.md) | [`docs/records/stage-9.5/9.5-5-v1.4-escape-repair.md`](docs/records/stage-9.5/9.5-5-v1.4-escape-repair.md) |
| [`STAGE9_5_6_REPLAY_EQUIVALENCE_CORRECTION_PROTOCOL.md`](https://github.com/Korj14/concept-drift-ids/blob/56b59faa71be2d4195a600855cad65be925d62d9/STAGE9_5_6_REPLAY_EQUIVALENCE_CORRECTION_PROTOCOL.md) | [`docs/records/stage-9.5/9.5-6-v1-replay-equivalence-protocol.md`](docs/records/stage-9.5/9.5-6-v1-replay-equivalence-protocol.md) |
| [`STAGE9_5_9_HOSTILE_REVIEW_CLOSURE.md`](https://github.com/Korj14/concept-drift-ids/blob/56b59faa71be2d4195a600855cad65be925d62d9/STAGE9_5_9_HOSTILE_REVIEW_CLOSURE.md) | [`docs/records/stage-9.5/9.5-9-hostile-review-closure.md`](docs/records/stage-9.5/9.5-9-hostile-review-closure.md) |
| [`STAGE9_5_9_HOSTILE_REVIEW_IMPLEMENTATION.md`](https://github.com/Korj14/concept-drift-ids/blob/56b59faa71be2d4195a600855cad65be925d62d9/STAGE9_5_9_HOSTILE_REVIEW_IMPLEMENTATION.md) | [`docs/records/stage-9.5/9.5-9-hostile-review-freeze.md`](docs/records/stage-9.5/9.5-9-hostile-review-freeze.md) |
| [`STAGE9_5_9_STAGE10_V1_1_BINDING_CORRECTION_V1_3.md`](https://github.com/Korj14/concept-drift-ids/blob/56b59faa71be2d4195a600855cad65be925d62d9/STAGE9_5_9_STAGE10_V1_1_BINDING_CORRECTION_V1_3.md) | [`docs/records/stage-9.5/9.5-9-v1.3-master-v1.1-binding-correction.md`](docs/records/stage-9.5/9.5-9-v1.3-master-v1.1-binding-correction.md) |
| [`STAGE9_5_9_V1_1_GIT_BLOB_IDENTITY_CORRECTION.md`](https://github.com/Korj14/concept-drift-ids/blob/56b59faa71be2d4195a600855cad65be925d62d9/STAGE9_5_9_V1_1_GIT_BLOB_IDENTITY_CORRECTION.md) | [`docs/records/stage-9.5/9.5-9-v1.1-git-blob-identity-correction.md`](docs/records/stage-9.5/9.5-9-v1.1-git-blob-identity-correction.md) |
| [`STAGE9_5_V1_4_1_SCANNER_SYNTAX_CORRECTION.md`](https://github.com/Korj14/concept-drift-ids/blob/56b59faa71be2d4195a600855cad65be925d62d9/STAGE9_5_V1_4_1_SCANNER_SYNTAX_CORRECTION.md) | [`docs/records/stage-9.5/scanner-v1.4.1-syntax-correction.md`](docs/records/stage-9.5/scanner-v1.4.1-syntax-correction.md) |
| [`STAGE9_5_V1_5_1_SCANNER_SERIALIZATION_CORRECTION.md`](https://github.com/Korj14/concept-drift-ids/blob/56b59faa71be2d4195a600855cad65be925d62d9/STAGE9_5_V1_5_1_SCANNER_SERIALIZATION_CORRECTION.md) | [`docs/records/stage-9.5/scanner-v1.5.1-serialization-correction.md`](docs/records/stage-9.5/scanner-v1.5.1-serialization-correction.md) |
| [`STAGE9_5_V1_6_1_SCANNER_CLASSIFICATION_CORRECTION.md`](https://github.com/Korj14/concept-drift-ids/blob/56b59faa71be2d4195a600855cad65be925d62d9/STAGE9_5_V1_6_1_SCANNER_CLASSIFICATION_CORRECTION.md) | [`docs/records/stage-9.5/scanner-v1.6.1-classification-correction.md`](docs/records/stage-9.5/scanner-v1.6.1-classification-correction.md) |
| [`STAGE9_5_V1_8_1_TEST_FIXTURE_CORRECTION.md`](https://github.com/Korj14/concept-drift-ids/blob/56b59faa71be2d4195a600855cad65be925d62d9/STAGE9_5_V1_8_1_TEST_FIXTURE_CORRECTION.md) | [`docs/records/stage-9.5/scanner-v1.8.1-test-fixture-correction.md`](docs/records/stage-9.5/scanner-v1.8.1-test-fixture-correction.md) |
| [`STAGE9_5_V1_9_1_LITERAL_CONTAINER_DEDUP_CORRECTION.md`](https://github.com/Korj14/concept-drift-ids/blob/56b59faa71be2d4195a600855cad65be925d62d9/STAGE9_5_V1_9_1_LITERAL_CONTAINER_DEDUP_CORRECTION.md) | [`docs/records/stage-9.5/scanner-v1.9.1-literal-container-dedup-correction.md`](docs/records/stage-9.5/scanner-v1.9.1-literal-container-dedup-correction.md) |
| [`STAGE9_5_V1_10_1_SOURCE_SPECIFIC_PRECEDENCE_CORRECTION.md`](https://github.com/Korj14/concept-drift-ids/blob/56b59faa71be2d4195a600855cad65be925d62d9/STAGE9_5_V1_10_1_SOURCE_SPECIFIC_PRECEDENCE_CORRECTION.md) | [`docs/records/stage-9.5/scanner-v1.10.1-precedence-correction.md`](docs/records/stage-9.5/scanner-v1.10.1-precedence-correction.md) |
| [`STAGE9_5_V1_11_1_GUARD_PROVENANCE_CORRECTION.md`](https://github.com/Korj14/concept-drift-ids/blob/56b59faa71be2d4195a600855cad65be925d62d9/STAGE9_5_V1_11_1_GUARD_PROVENANCE_CORRECTION.md) | [`docs/records/stage-9.5/scanner-v1.11.1-guard-provenance-correction.md`](docs/records/stage-9.5/scanner-v1.11.1-guard-provenance-correction.md) |
| [`STAGE10A_CROSS_PROCESS_ESCROW_SYNTHETIC_REVIEW_2026_10_31.md`](https://github.com/Korj14/concept-drift-ids/blob/56b59faa71be2d4195a600855cad65be925d62d9/STAGE10A_CROSS_PROCESS_ESCROW_SYNTHETIC_REVIEW_2026_10_31.md) | [`docs/records/stage-10a/escrow-cross-process-synthetic-review.md`](docs/records/stage-10a/escrow-cross-process-synthetic-review.md) |
| [`STAGE10A_SYNTHETIC_ESCROW_APPEND_WITNESS_REVIEW_2026_10_31.md`](https://github.com/Korj14/concept-drift-ids/blob/56b59faa71be2d4195a600855cad65be925d62d9/STAGE10A_SYNTHETIC_ESCROW_APPEND_WITNESS_REVIEW_2026_10_31.md) | [`docs/records/stage-10a/escrow-same-process-synthetic-review.md`](docs/records/stage-10a/escrow-same-process-synthetic-review.md) |
| [`STAGE10A_G2_EXTERNAL_LAUNCH_SIGNATURE_GATE_2026_10_31.md`](https://github.com/Korj14/concept-drift-ids/blob/56b59faa71be2d4195a600855cad65be925d62d9/STAGE10A_G2_EXTERNAL_LAUNCH_SIGNATURE_GATE_2026_10_31.md) | [`docs/records/stage-10a/g2-launch-signature-gate.md`](docs/records/stage-10a/g2-launch-signature-gate.md) |
| [`STAGE10A_G2_KERNEL_ACCESS_PREFLIGHT_REVIEW_2026_10_31.md`](https://github.com/Korj14/concept-drift-ids/blob/56b59faa71be2d4195a600855cad65be925d62d9/STAGE10A_G2_KERNEL_ACCESS_PREFLIGHT_REVIEW_2026_10_31.md) | [`docs/records/stage-10a/g2-kernel-access-preflight.md`](docs/records/stage-10a/g2-kernel-access-preflight.md) |
| [`STAGE10A_G2_PRIVILEGED_ESCROW_BACKEND_2026_11_01.md`](https://github.com/Korj14/concept-drift-ids/blob/56b59faa71be2d4195a600855cad65be925d62d9/STAGE10A_G2_PRIVILEGED_ESCROW_BACKEND_2026_11_01.md) | [`docs/records/stage-10a/g2-privileged-escrow-backend.md`](docs/records/stage-10a/g2-privileged-escrow-backend.md) |
| [`STAGE10A_INDEPENDENT_TRACE_ENVELOPE_CANDIDATE_2026_10_31.md`](https://github.com/Korj14/concept-drift-ids/blob/56b59faa71be2d4195a600855cad65be925d62d9/STAGE10A_INDEPENDENT_TRACE_ENVELOPE_CANDIDATE_2026_10_31.md) | [`docs/records/stage-10a/trace-envelope-candidate.md`](docs/records/stage-10a/trace-envelope-candidate.md) |
| [`STAGE10A_MATCHED_STATE_PRE_RELEASE_ENGINEERING_REVIEW_2026_10_31.md`](https://github.com/Korj14/concept-drift-ids/blob/56b59faa71be2d4195a600855cad65be925d62d9/STAGE10A_MATCHED_STATE_PRE_RELEASE_ENGINEERING_REVIEW_2026_10_31.md) | [`docs/records/stage-10a/matched-state-engineering-review.md`](docs/records/stage-10a/matched-state-engineering-review.md) |
| [`STAGE10A_NEURAL_GATEWAY_INTEGRATION_2026_11_01.md`](https://github.com/Korj14/concept-drift-ids/blob/56b59faa71be2d4195a600855cad65be925d62d9/STAGE10A_NEURAL_GATEWAY_INTEGRATION_2026_11_01.md) | [`docs/records/stage-10a/neural-gateway-integration.md`](docs/records/stage-10a/neural-gateway-integration.md) |
| [`STAGE10A_PRODUCTION_SCHEMA_REVIEW_CANDIDATE_2026_10_31.md`](https://github.com/Korj14/concept-drift-ids/blob/56b59faa71be2d4195a600855cad65be925d62d9/STAGE10A_PRODUCTION_SCHEMA_REVIEW_CANDIDATE_2026_10_31.md) | [`docs/records/stage-10a/production-schema-review.md`](docs/records/stage-10a/production-schema-review.md) |
| [`STAGE10A_RELEASE_GATE_DEPENDENCY_ADJUDICATION_2026_10_31.md`](https://github.com/Korj14/concept-drift-ids/blob/56b59faa71be2d4195a600855cad65be925d62d9/STAGE10A_RELEASE_GATE_DEPENDENCY_ADJUDICATION_2026_10_31.md) | [`docs/records/stage-10a/release-gate-dependencies.md`](docs/records/stage-10a/release-gate-dependencies.md) |
| [`STAGE10A_RELEASE_READINESS_REVIEW_2026_10_31.md`](https://github.com/Korj14/concept-drift-ids/blob/56b59faa71be2d4195a600855cad65be925d62d9/STAGE10A_RELEASE_READINESS_REVIEW_2026_10_31.md) | [`docs/records/stage-10a/release-readiness-review.md`](docs/records/stage-10a/release-readiness-review.md) |
| [`STAGE10A_R_METHOD_RECONCILIATION_AND_EXECUTION_GATE_CANDIDATE_2026_10_31.md`](https://github.com/Korj14/concept-drift-ids/blob/56b59faa71be2d4195a600855cad65be925d62d9/STAGE10A_R_METHOD_RECONCILIATION_AND_EXECUTION_GATE_CANDIDATE_2026_10_31.md) | [`docs/records/stage-10a/r-method-reconciliation.md`](docs/records/stage-10a/r-method-reconciliation.md) |
| [`STAGE10A_S10_04_SECOND_ENVIRONMENT_ELIGIBILITY_V1.md`](https://github.com/Korj14/concept-drift-ids/blob/56b59faa71be2d4195a600855cad65be925d62d9/STAGE10A_S10_04_SECOND_ENVIRONMENT_ELIGIBILITY_V1.md) | [`docs/records/stage-10a/second-environment-eligibility.md`](docs/records/stage-10a/second-environment-eligibility.md) |
| [`STAGE10A_SHARED_WRITER_SYNTHETIC_ENGINEERING_CONTRACT_2026_10_31.md`](https://github.com/Korj14/concept-drift-ids/blob/56b59faa71be2d4195a600855cad65be925d62d9/STAGE10A_SHARED_WRITER_SYNTHETIC_ENGINEERING_CONTRACT_2026_10_31.md) | [`docs/records/stage-10a/shared-writer-contract.md`](docs/records/stage-10a/shared-writer-contract.md) |
| [`STAGE10A_STAGE8_LAYOUT_PROVENANCE_SCHEMA_CANDIDATE_2026_10_31.md`](https://github.com/Korj14/concept-drift-ids/blob/56b59faa71be2d4195a600855cad65be925d62d9/STAGE10A_STAGE8_LAYOUT_PROVENANCE_SCHEMA_CANDIDATE_2026_10_31.md) | [`docs/records/stage-10a/provenance-layout-schema.md`](docs/records/stage-10a/provenance-layout-schema.md) |
| [`docs/history.md`](https://github.com/Korj14/concept-drift-ids/blob/4b8aea4cf24bf528f27bbacae7f67081904c6401/docs/history.md) | [`docs/decision-history.md`](https://github.com/Korj14/concept-drift-ids/blob/stage10a-migration-integration/docs/decision-history.md) |
| [`STAGE10A_S_REVIEW_2026_12_13.md`](https://github.com/Korj14/concept-drift-ids/blob/4b8aea4cf24bf528f27bbacae7f67081904c6401/STAGE10A_S_REVIEW_2026_12_13.md) | [`docs/records/stage-10a/s-method-v0.2-review.md`](https://github.com/Korj14/concept-drift-ids/blob/stage10a-migration-integration/docs/records/stage-10a/s-method-v0.2-review.md) |

The 22 Stage-9.5 point corrections that sat in `archive/stage9_5/` on the integration branch moved to `docs/records/stage-9.5/` under the same new names. That folder's index was replaced by this map.

### Retired (deleted from the tree)

Each was wholly replaced by a newer document. Its last version stays readable at the link.

| Former document | Why it was retired |
|---|---|
| [`STAGE10A_GAP_REVISION_AND_S_REGISTRY_ADDITIONS_PROPOSAL_2026_12_16.md`](https://github.com/Korj14/concept-drift-ids/blob/56b59faa71be2d4195a600855cad65be925d62d9/STAGE10A_GAP_REVISION_AND_S_REGISTRY_ADDITIONS_PROPOSAL_2026_12_16.md) | Superseded by the research gap v2 specification, which lists and corrects its errors |
| [`STAGE10A_RS_PROSPECTIVE_METHOD_V0_1.md`](https://github.com/Korj14/concept-drift-ids/blob/56b59faa71be2d4195a600855cad65be925d62d9/STAGE10A_RS_PROSPECTIVE_METHOD_V0_1.md) | Superseded by S-method candidate v0.2, which declares it superseded |
| [`archive/stage10a/STAGE10A_CURRENT_STATE_PRE_COMPACTION_2026_11_01.md`](https://github.com/Korj14/concept-drift-ids/blob/56b59faa71be2d4195a600855cad65be925d62d9/archive/stage10a/STAGE10A_CURRENT_STATE_PRE_COMPACTION_2026_11_01.md) | Earlier snapshot of the resume; the current state document replaces it (single resume) |
| [`STAGE9_5_ASSURANCE_DIVERSION_RETROSPECTIVE_WORKING_NOTES.md`](https://github.com/Korj14/concept-drift-ids/blob/56b59faa71be2d4195a600855cad65be925d62d9/STAGE9_5_ASSURANCE_DIVERSION_RETROSPECTIVE_WORKING_NOTES.md) | Temporary working notes; they said to replace them with the reviewer-facing retrospective at closure, which was done |
