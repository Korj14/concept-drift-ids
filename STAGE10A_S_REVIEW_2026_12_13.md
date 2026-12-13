# Review of S v0.2 against implementation plan §R

13 December 2026 · Review evidence for the candidate at bcd95bac · No approval or release authority

The governing [current state](STAGE10A_CURRENT_STATE_AND_RESUME.md) remains on stage10a-governance. This review is scoped to the implementation branch. It leaves the primary arms, statistical family, checkpoints and frozen manifests unchanged.

## Findings for scientific review

1. **Confirmation feasibility.** With uninterrupted availability, an opportunity at t starts validation at t+1. The 10,000th validation label matures at t+15,000. The implementation maintains the old rules at t+15,001 and uses a strict one-clock gap before confirmation origins start at t+15,002. Confirmation then publishes at t+30,002. For the first periodic slot (27,706), this is 57,708, beyond the second slot (55,412). The fourth slot (110,824) cannot publish by 138,529 even without supersession. If all first and third slots select candidates with full blocks, at most two periodic slots publish. The gap is an implementation convention requiring an explicit clock definition. Recommend keeping these clocks, counting pending and censored slots separately, and interpreting the result as a combined delay and confirmation comparison. Do not shift slots to improve success.
2. **Withdrawal estimand.** Under WD2, pending and insufficient states immediately stop voting. WD1 demotion also immediately stops voting. Both restore on a pass. On identical checks they can therefore give identical authority even when retirement counts differ. The code reports paired state histories. It cannot establish a detection effect from delayed withdrawal. Recommend retaining the status comparison and explicitly treating voting sensitivity as unresolved. A policy retaining a vote on the first adequate failure would be a distinct prospective scientific choice requiring approval before use.
3. **Horizon.** The H5 implementation takes the most recent 5,000 mature rows at the scheduled opportunity for each arm and a disjoint 5,000 validation rows. Retain thresholds and count class scarcity. Confirm whether drift generation must instead be restricted to the current replay subset. No primary change.
4. **Bootstrap.** Use the first four SHA-256 bytes in big-endian order for the proposed seed. Require reproduction of the recorded 100-draw gate before calculating the 1,000-draw diagnostic. At a pass probability of 0.9 the conditional Monte Carlo standard errors are approximately 0.030 and 0.0095 under independent resampling. These quantify simulation noise only. The 0.05 flag is descriptive.
5. **Explanation metrics.** Separate no vote from unresolved conflict. Preserve undefined denominators. Use half-open prediction intervals and count semantic voting-set changes separately from revision replacement. The prototype reports semantic churn. The final evaluator still needs revision-level churn, timing joins, sealed input binding and comparison tables. Keep all evaluator boundaries outside training.
6. **Reporting.** Preserve all five seeds, failed attempts and every scheduled opportunity. Report paired descriptive differences. No extra hypothesis tests, substitutions or retuning.

## Bounded prior-art check

- [ADAWU-IDS](https://doi.org/10.1007/s44443-026-00964-4) overlaps adaptive drift response in network IDS.
- [DEA-IDS](https://www.mdpi.com/1424-8220/26/19/6200) overlaps drift-aware selection and cross-domain adaptation.
- [Maseno et al.](https://doi.org/10.1007/s11416-026-00664-7) address explanation reliability auditing in IDS.
- [Model update for intrusion detection](https://www.sciencedirect.com/science/article/pii/S0167404823003619) studies delayed labeling and active learning for model updates.

The defensible question concerns independently confirmed symbolic rules and their voting histories under identical delayed labels and shared neural trajectories. The search does not establish priority or replace a designated reviewer's signoff.

## Integration boundary

The controller prepares disjoint input custody, verifies all five original files as bytes and provisions IPC. Child-byte verification requires a separately sealed directory and checkpoint chain. No code here starts a daemon or loads a checkpoint. Remaining host work includes independent process launch and isolation, custody of child snapshots and optimizer/RNG evidence, and verification of the Phase C firewall. Host work can proceed independently of adjudicating the WD2 interpretation. Use the existing phase authorization once those conditions are actually met.

## Implementation evidence after a2657fec

The implementation branch now includes these interfaces. This section describes the code under review and confers no scientific approval.

| Process | Interface | Evidence and isolation |
| --- | --- | --- |
| Controller after worker exit | `tools.stage10.stage10a_phase_a_join.join_snapshot` | Supply the controller's input binding, run and commit identities, ordered anchor IDs, verified configuration, isolated child directory and quiescent shared trajectory. Check six streams, active checkpoint clocks, replay selection, child file hashes and the exact escrow journal including its terminal record. Preserve the returned digest outside writer custody. |
| Escrow-side projection | `project_mature_prefix` in the same module | Verify the controller's snapshot pin. Export a detached byte string of 133,530 matured targets and projection metadata. The controller must authenticate the projection and deliver its canonical SHA-256 independently. Never give the consumer the original target file. |
| Read-only Phase B | `stage10a_phase_b_inputs.phase_b_inputs` | Check the pin, features and shared evidence. Pass the resulting arguments to each consumer with its own initial state and read-only model resolver. The prefix limits which labels exist. The operators still enforce maturity at each logical clock. |
| Sealing | `stage10a_s_reporting.arm_digest` | Pin each completed trajectory before transferring evaluator data. This digest includes timing and identifies an individual run. It is unsuitable as a deterministic cross-run timing comparison. |
| Isolated evaluator after authorized unblinding | `evaluate_sealed_arm` and `paired_summary` | Recompute from the pinned arm, full features, targets and predictions. Compare corresponding R and S arms within the same snapshot. Each failed, blocked or invalid seed needs an explicit disposition and reason. Incomplete pairs retain individual rows and yield no aggregate. |

The journal proves record agreement given trusted isolation. It cannot prove the timing of operating-system writes, authenticate its own controller, or verify the optimizer and RNG state. The controller must still enforce worker exit, immutable copies, separate permissions and the evaluator barrier. A live privileged deployment and independent review remain outstanding. No model or real experimental output was used for these tests.
