# What the results say

Written by the program, with the wordings of protocol 8.7.

## SC1

- Data: SC1, a constructed stream from CIC-IDS2017; 40 seeds.
- This scenario is exploratory. It cannot set a headline.
- Pattern B. Stale rule authority costs detection. Maintenance reduces the cost of rule authority but does not remove it, and RQ4 quantifies the trade it buys.
- Every tested hypothesis: H1 positive, +0.003, 95% interval [+2e-04, +0.005]; HR positive, +0.003, 95% interval [+0.001, +0.005]; the interval that matches the test, 98.3%, is [+0.001, +0.005]; H2 positive, +0.002, 95% interval [+3e-04, +0.004]; the interval that matches the test, 97.5%, is [+9e-05, +0.004]; H3 equivalent, +7e-05, 95% interval [-3e-04, +5e-04]; the interval that matches the test, 98%, is [-4e-04, +0.001]; H5 negative, -0.001, 95% interval [-0.002, -0.001]; the interval that matches the test, 98.8%, is [-0.002, -0.001]; H2m negative, -0.060, 95% interval [-0.070, -0.051]; H3m equivalent, -0.004, 95% interval [-0.009, +0.002].
- Withdrawing rules that failed validation contributed the largest share of the improvement over frozen rules. Its Shapley value is +0.002 MCC; the next is confidence refresh with +0.001, a difference of +0.001.
- In terms of class-balanced correct rule coverage, addition contributed more than withdrawal, partly by construction.
- Timing rule maintenance by the supervised drift signal gave no benefit as large as 0.03 MCC over a fixed schedule, in line with much of the model-retraining literature. Up to 7.2% of all seeds could behave differently without one having been seen.
- Timing rule maintenance by the supervised drift signal gave no benefit as large as 0.05 in class-balanced correct rule coverage over a fixed schedule, in streams where maintenance itself showed no measurable gain in it. Against frozen rules, signal-timed maintenance made it worse (-0.016, 95% interval [-0.031, -0.001]). Up to 7.2% of all seeds could behave differently without one having been seen.
- Chance of a false claim within one scenario: at most 0.05 in each family and 0.10 over both; counting the labels superior and inferior, 0.06 for detection, 0.075 for explanation and 0.135 over both.
- The tests of a single scenario are not adjusted across scenarios: over six confirmatory scenarios the chance of at least one false claim could reach 0.81.
- Scope of every headline: labels that arrive late but complete, drift that is not adversarial, binary flow detection, and transparency understood as rule coverage.
- With signal-timed maintenance, rules decided 96.1% of the rows after the change.
- Cost of rule authority after the change, the detector alone minus frozen rules, MCC: +0.004, 95% interval [+0.002, +0.007]. Only the difference between after and before (H1) is the cost of staleness.
- Gain of maintenance over frozen rules, MCC: timed by the signal +0.003, 95% interval [+0.001, +0.005]; on a schedule +0.003, 95% interval [+0.001, +0.005].
- Gain of maintenance over frozen rules, class-balanced correct rule coverage: timed by the signal -0.016, 95% interval [-0.031, -0.001]; on a schedule -0.013, 95% interval [-0.028, +0.002].
- Division of the difference between maintained and frozen rules among the operator groups (Shapley values, MCC): addition +8e-05, 95% interval [-3e-04, +5e-04]; withdrawal +0.002, 95% interval [+0.001, +0.003]; reactivation 0 in every seed; confidence refresh +0.001, 95% interval [+3e-04, +0.002]. Reactivation can act only on rules that another group has withdrawn, and a rule that is learned again counts as an addition: its share is partly a matter of construction, and Shapley credit passes part of its effect to the groups it depends on.
- Withdrawal as the only group minus addition as the only group, MCC: +0.003, 95% interval [+0.001, +0.005].
- Without the rows that equal a training row in every feature except times, 31.2% of the benign rows and 43.3% of the attack rows remain before the change, and 47.3% of the benign rows and 43.6% of the attack rows after it. On these, with each class at the share it has among all rows, because MCC depends on that share: H1 +0.007, 95% interval [+0.002, +0.012]; HR +0.008, 95% interval [+0.004, +0.012]; H2 +0.005, 95% interval [+0.002, +0.008]; H3 +0.001, 95% interval [-9e-05, +0.001]; H5 +2e-04, 95% interval [-0.001, +0.002]; H2m +0.006, 95% interval [-0.001, +0.012]; H3m -0.006, 95% interval [-0.010, -0.002]. Estimates only.
- Single rules maintained against the whole layer rebuilt, MCC: +3e-04, 95% interval [+9e-06, +0.001] (an estimate, not adjusted).
- The detector alone detected better than an adaptive random forest with default settings (+0.066, 95% interval [+0.033, +0.099]; 10 seeds, an estimate without a test).
- The maintained hybrid detected better than an adaptive random forest with default settings (+0.065, 95% interval [+0.031, +0.099]; 10 seeds, an estimate without a test).
- Late labels are a known handicap for a forest with drift detectors.
- Corrected data, H1: -0.002, 95% interval [-0.002, -0.001]; the same 40 seeds on the original data: +0.003, 95% interval [+2e-04, +0.005]. The sign differs.
- Corrected data, HR: +2e-06, 95% interval [-2e-06, +5e-06]; the same 40 seeds on the original data: +0.003, 95% interval [+0.001, +0.005].
- Corrected data, H2: -9e-07, 95% interval [-3e-06, +9e-07]; the same 40 seeds on the original data: +0.002, 95% interval [+3e-04, +0.004]. The sign differs.
- Corrected data, H3: -5e-04, 95% interval [-0.001, -3e-04]; the same 40 seeds on the original data: +7e-05, 95% interval [-3e-04, +5e-04]. The sign differs.
- Corrected data, H5: +0.002, 95% interval [+0.002, +0.002]; the same 40 seeds on the original data: -0.001, 95% interval [-0.002, -0.001]. The sign differs.
- Corrected data, H2m: -9e-05, 95% interval [-2e-04, +5e-05]; the same 40 seeds on the original data: -0.060, 95% interval [-0.070, -0.051].
- Corrected data, H3m: -0.003, 95% interval [-0.004, -0.001]; the same 40 seeds on the original data: -0.004, 95% interval [-0.009, +0.002].
- The same tests on the corrected data, 40 seeds: pattern none (original, 40 seeds: B). Other outcomes than on the original data with as many seeds: H1 negative (original: positive); HR not evaluable (original: positive); H2 not evaluable (original: positive); H3 not evaluable (original: equivalent); H5 positive (original: negative); H2m not evaluable (original: negative); H3m not evaluable (original: equivalent).

## SC2

- Data: SC2, a constructed stream from CIC-IDS2017; 40 seeds.
- Pattern B. Stale rule authority costs detection. Maintenance reduces the cost of rule authority but does not remove it, and RQ4 quantifies the trade it buys.
- Every tested hypothesis: H1 positive, +0.024, 95% interval [+0.013, +0.034]; the interval that matches the test, 98.3%, is [+0.010, +0.037]; HR positive, +0.016, 95% interval [+0.007, +0.024]; the interval that matches the test, 97.5%, is [+0.006, +0.025]; H2 negative, -0.006, 95% interval [-0.010, -0.002]; H3 equivalent, +0.002, 95% interval [+3e-04, +0.003]; the interval that matches the test, 98%, is [+4e-05, +0.004]; H5 negative, -0.010, 95% interval [-0.013, -0.007]; the interval that matches the test, 98.8%, is [-0.014, -0.006]; H2m not shown, -0.024, 95% interval [-0.051, +0.004]; H3m equivalent, -0.005, 95% interval [-0.017, +0.006].
- Most of the improvement over frozen rules comes from adding and refining rules, and more than from withdrawing rules that failed validation. This agrees with most prior ablations; the evidence is mixed. Its Shapley value is +0.010 MCC; the next is withdrawal with +0.004, a difference of +0.006.
- In terms of class-balanced correct rule coverage, no difference between withdrawal and addition was shown.
- Timing rule maintenance by the supervised drift signal gave no benefit as large as 0.03 MCC over a fixed schedule, in line with much of the model-retraining literature. Up to 7.2% of all seeds could behave differently without one having been seen.
- Timing rule maintenance by the supervised drift signal gave no benefit as large as 0.05 in class-balanced correct rule coverage over a fixed schedule, in streams where maintenance itself showed no measurable gain in it. The two are equivalent on average, but seed-dependent (1 outlying seeds).
- Chance of a false claim within one scenario: at most 0.05 in each family and 0.10 over both; counting the labels superior and inferior, 0.06 for detection, 0.075 for explanation and 0.135 over both.
- The tests of a single scenario are not adjusted across scenarios: over six confirmatory scenarios the chance of at least one false claim could reach 0.81.
- Adjusted over all six confirmatory scenarios as well, family by family, these results still hold: H1, HR, H3, H5, H3m; no longer: H2.
- Scope of every headline: labels that arrive late but complete, drift that is not adversarial, binary flow detection, and transparency understood as rule coverage.
- With signal-timed maintenance, rules decided 92.5% of the rows after the change.
- Cost of rule authority after the change, the detector alone minus frozen rules, MCC: +0.026, 95% interval [+0.015, +0.037]. Only the difference between after and before (H1) is the cost of staleness.
- Gain of maintenance over frozen rules, MCC: timed by the signal +0.016, 95% interval [+0.007, +0.024]; on a schedule +0.014, 95% interval [+0.005, +0.022].
- Gain of maintenance over frozen rules, class-balanced correct rule coverage: timed by the signal -0.006, 95% interval [-0.014, +0.003]; on a schedule -0.001, 95% interval [-0.010, +0.009].
- Division of the difference between maintained and frozen rules among the operator groups (Shapley values, MCC): addition +0.010, 95% interval [+0.006, +0.015]; withdrawal +0.004, 95% interval [-0.001, +0.010]; reactivation +3e-06, 95% interval [-1e-06, +6e-06]; confidence refresh +0.001, 95% interval [+1e-04, +0.002]. Reactivation can act only on rules that another group has withdrawn, and a rule that is learned again counts as an addition: its share is partly a matter of construction, and Shapley credit passes part of its effect to the groups it depends on.
- Withdrawal as the only group minus addition as the only group, MCC: -0.006, 95% interval [-0.010, -0.002].
- Without the rows that equal a training row in every feature except times, 43.5% of the benign rows and 55.4% of the attack rows remain before the change, and 43.6% of the benign rows and 58.7% of the attack rows after it. On these, with each class at the share it has among all rows, because MCC depends on that share: H1 +0.042, 95% interval [+0.023, +0.061]; HR +0.028, 95% interval [+0.013, +0.044]; H2 -0.011, 95% interval [-0.018, -0.004]; H3 +0.004, 95% interval [+0.001, +0.007]; H5 -0.016, 95% interval [-0.020, -0.012]; H2m -0.034, 95% interval [-0.062, -0.007]; H3m -0.008, 95% interval [-0.023, +0.007]. Estimates only.
- Single rules maintained against the whole layer rebuilt, MCC: -0.001, 95% interval [-0.001, -4e-04] (an estimate, not adjusted).
- The detector alone detected better than an adaptive random forest with default settings (+0.027, 95% interval [+0.013, +0.041]; 10 seeds, an estimate without a test).
- The maintained hybrid against an adaptive random forest with default settings: no difference was established (+0.016, 95% interval [-0.001, +0.033]; 10 seeds, an estimate without a test).
- Late labels are a known handicap for a forest with drift detectors.
- Corrected data, H1: +0.035, 95% interval [+0.029, +0.041]; the same 40 seeds on the original data: +0.024, 95% interval [+0.013, +0.034].
- Corrected data, HR: +0.027, 95% interval [+0.022, +0.033]; the same 40 seeds on the original data: +0.016, 95% interval [+0.007, +0.024].
- Corrected data, H2: -0.025, 95% interval [-0.031, -0.020]; the same 40 seeds on the original data: -0.006, 95% interval [-0.010, -0.002].
- Corrected data, H3: +0.003, 95% interval [+0.002, +0.005]; the same 40 seeds on the original data: +0.002, 95% interval [+3e-04, +0.003].
- Corrected data, H5: -0.007, 95% interval [-0.008, -0.006]; the same 40 seeds on the original data: -0.010, 95% interval [-0.013, -0.007].
- Corrected data, H2m: -0.016, 95% interval [-0.020, -0.012]; the same 40 seeds on the original data: -0.024, 95% interval [-0.051, +0.004].
- Corrected data, H3m: -0.006, 95% interval [-0.013, +2e-04]; the same 40 seeds on the original data: -0.005, 95% interval [-0.017, +0.006].
- The same tests on the corrected data, 40 seeds: pattern B (original, 40 seeds: B). Other outcomes than on the original data with as many seeds: H2m negative (original: not shown).

## SC3

- Data: SC3, a constructed stream from CIC-IDS2017; 40 seeds.
- No core pattern is assigned: the drift signal did not lead to maintenance.
- H1: not shown (+0.001, 95% interval [-1e-04, +0.001]; the interval that matches the test, 98.8%, is [-3e-04, +0.001]).
- H5: negative (-0.002, 95% interval [-0.002, -0.002]; the interval that matches the test, 99%, is [-0.003, -0.001]).
- Every tested hypothesis: H1 not shown, +0.001, 95% interval [-1e-04, +0.001]; the interval that matches the test, 98.8%, is [-3e-04, +0.001]; H5 negative, -0.002, 95% interval [-0.002, -0.002]; the interval that matches the test, 99%, is [-0.003, -0.001].
- HR is not evaluable: the drift signal did not lead to maintenance. The estimate is -7e-06, 95% interval [-2e-05, +3e-06], without a test.
- H2 is not evaluable: the drift signal did not lead to maintenance. The estimate is +7e-06, 95% interval [-3e-06, +2e-05], without a test.
- H3 is not evaluable: the drift signal did not lead to maintenance. The estimate is -4e-04, 95% interval [-0.001, +2e-04], without a test.
- H2m is not evaluable: the drift signal did not lead to maintenance. The estimate is +1e-04, 95% interval [-2e-04, +5e-04], without a test.
- H3m is not evaluable: the drift signal did not lead to maintenance. The estimate is +0.022, 95% interval [+0.018, +0.025], without a test.
- H5 then describes rules that were not maintained after the boundary.
- Chance of a false claim within one scenario: at most 0.05 in each family and 0.10 over both; counting the labels superior and inferior, 0.06 for detection, 0.075 for explanation and 0.135 over both.
- The tests of a single scenario are not adjusted across scenarios: over six confirmatory scenarios the chance of at least one false claim could reach 0.81.
- Adjusted over all six confirmatory scenarios as well, family by family, these results still hold: H5.
- Scope of every headline: labels that arrive late but complete, drift that is not adversarial, binary flow detection, and transparency understood as rule coverage.
- With signal-timed maintenance, rules decided 98.2% of the rows after the change.
- Cost of rule authority after the change, the detector alone minus frozen rules, MCC: +0.002, 95% interval [+0.002, +0.002]. Only the difference between after and before (H1) is the cost of staleness.
- Gain of maintenance over frozen rules, MCC: timed by the signal -7e-06, 95% interval [-2e-05, +3e-06]; on a schedule +4e-04, 95% interval [-2e-04, +0.001].
- Gain of maintenance over frozen rules, class-balanced correct rule coverage: timed by the signal -1e-04, 95% interval [-5e-04, +2e-04]; on a schedule -0.022, 95% interval [-0.025, -0.018].
- Division of the difference between maintained and frozen rules among the operator groups (Shapley values, MCC): addition -7e-06, 95% interval [-2e-05, +3e-06]; withdrawal 0 in every seed; reactivation 0 in every seed; confidence refresh 0 in every seed. Reactivation can act only on rules that another group has withdrawn, and a rule that is learned again counts as an addition: its share is partly a matter of construction, and Shapley credit passes part of its effect to the groups it depends on.
- Withdrawal as the only group minus addition as the only group, MCC: +7e-06, 95% interval [-3e-06, +2e-05].
- Without the rows that equal a training row in every feature except times, 31.3% of the benign rows and 43.1% of the attack rows remain before the change, and 44.1% of the benign rows and 43.4% of the attack rows after it. On these, with each class at the share it has among all rows, because MCC depends on that share: H1 +0.002, 95% interval [+3e-04, +0.003]; HR -7e-06, 95% interval [-2e-05, +3e-06]; H2 +7e-06, 95% interval [-3e-06, +2e-05]; H3 +3e-04, 95% interval [-0.001, +0.001]; H5 -0.003, 95% interval [-0.004, -0.002]; H2m +3e-04, 95% interval [-4e-04, +0.001]; H3m +0.024, 95% interval [+0.019, +0.030]. Estimates only.
- Single rules maintained against the whole layer rebuilt: not evaluable, the drift signal did not lead to maintenance.
- The detector alone detected better than an adaptive random forest with default settings (+0.034, 95% interval [+0.025, +0.043]; 10 seeds, an estimate without a test).
- The maintained hybrid detected better than an adaptive random forest with default settings (+0.032, 95% interval [+0.024, +0.041]; 10 seeds, an estimate without a test).
- Late labels are a known handicap for a forest with drift detectors.
- Corrected data, H1: -0.001, 95% interval [-0.001, -0.001]; the same 40 seeds on the original data: +0.001, 95% interval [-1e-04, +0.001]. The sign differs.
- Corrected data, HR: -2e-06, 95% interval [-5e-06, +2e-06]; the same 40 seeds on the original data: -7e-06, 95% interval [-2e-05, +3e-06].
- Corrected data, H2: +2e-06, 95% interval [-2e-06, +5e-06]; the same 40 seeds on the original data: +7e-06, 95% interval [-3e-06, +2e-05].
- Corrected data, H3: -1e-04, 95% interval [-2e-04, -2e-05]; the same 40 seeds on the original data: -4e-04, 95% interval [-0.001, +2e-04].
- Corrected data, H5: +0.001, 95% interval [+0.001, +0.002]; the same 40 seeds on the original data: -0.002, 95% interval [-0.002, -0.002]. The sign differs.
- Corrected data, H2m: +4e-04, 95% interval [-2e-04, +0.001]; the same 40 seeds on the original data: +1e-04, 95% interval [-2e-04, +5e-04].
- Corrected data, H3m: +0.014, 95% interval [+0.010, +0.017]; the same 40 seeds on the original data: +0.022, 95% interval [+0.018, +0.025].
- The same tests on the corrected data, 40 seeds: pattern none (original, 40 seeds: none). Other outcomes than on the original data with as many seeds: H1 negative (original: not shown); H5 positive (original: negative).

## SC4

- Data: SC4, a constructed stream from CIC-IDS2017; 40 seeds.
- Pattern B. Stale rule authority costs detection. Maintenance reduces the cost of rule authority but does not remove it, and RQ4 quantifies the trade it buys.
- Every tested hypothesis: H1 positive, +0.062, 95% interval [+0.045, +0.079]; the interval that matches the test, 98.8%, is [+0.039, +0.084]; HR positive, +0.059, 95% interval [+0.042, +0.076]; the interval that matches the test, 98.3%, is [+0.038, +0.080]; H2 positive, +0.015, 95% interval [+0.011, +0.020]; the interval that matches the test, 97.5%, is [+0.010, +0.021]; H3 equivalent, +3e-04, 95% interval [-0.002, +0.002]; the interval that matches the test, 98%, is [-0.002, +0.003]; H5 negative, -0.004, 95% interval [-0.006, -0.003]; H2m negative, -0.378, 95% interval [-0.383, -0.372]; the interval that matches the test, 97.5%, is [-0.384, -0.371]; H3m superior, +0.063, 95% interval [+0.043, +0.082]; the interval that matches the test, 90%, is [+0.047, +0.079].
- Most of the improvement over frozen rules comes from withdrawing rules that failed validation, which hands their rows back to the adaptive detector, and more than from learning new rules. Its Shapley value is +0.036 MCC; the next is addition with +0.020, a difference of +0.015.
- In terms of class-balanced correct rule coverage, addition contributed more than withdrawal, partly by construction.
- Timing rule maintenance by the supervised drift signal gave no benefit as large as 0.03 MCC over a fixed schedule, in line with much of the model-retraining literature; but in the other measure: maintenance timed with detector updates by the supervised signal outperformed a fixed schedule in class-balanced correct rule coverage. For H3: Up to 7.2% of all seeds could behave differently without one having been seen.
- Chance of a false claim within one scenario: at most 0.05 in each family and 0.10 over both; counting the labels superior and inferior, 0.06 for detection, 0.075 for explanation and 0.135 over both.
- The tests of a single scenario are not adjusted across scenarios: over six confirmatory scenarios the chance of at least one false claim could reach 0.81.
- Adjusted over all six confirmatory scenarios as well, family by family, these results still hold: H1, HR, H2, H3, H5, H2m. Outside this adjustment, because it is a label from an interval and no test of its own: H3m superior.
- Scope of every headline: labels that arrive late but complete, drift that is not adversarial, binary flow detection, and transparency understood as rule coverage.
- With signal-timed maintenance, rules decided 82.2% of the rows after the change.
- Cost of rule authority after the change, the detector alone minus frozen rules, MCC: +0.063, 95% interval [+0.047, +0.080]. Only the difference between after and before (H1) is the cost of staleness.
- Gain of maintenance over frozen rules, MCC: timed by the signal +0.059, 95% interval [+0.042, +0.076]; on a schedule +0.059, 95% interval [+0.042, +0.076].
- Gain of maintenance over frozen rules, class-balanced correct rule coverage: timed by the signal -0.018, 95% interval [-0.027, -0.008]; on a schedule -0.080, 95% interval [-0.100, -0.061].
- Division of the difference between maintained and frozen rules among the operator groups (Shapley values, MCC): addition +0.020, 95% interval [+0.014, +0.026]; withdrawal +0.036, 95% interval [+0.025, +0.046]; reactivation -9e-06, 95% interval [-3e-05, +9e-06]; confidence refresh +0.003, 95% interval [-3e-04, +0.007]. Reactivation can act only on rules that another group has withdrawn, and a rule that is learned again counts as an addition: its share is partly a matter of construction, and Shapley credit passes part of its effect to the groups it depends on.
- Withdrawal as the only group minus addition as the only group, MCC: +0.016, 95% interval [+0.012, +0.021].
- Without the rows that equal a training row in every feature except times, 44.8% of the benign rows and 44.4% of the attack rows remain before the change, and 44.5% of the benign rows and 57.4% of the attack rows after it. On these, with each class at the share it has among all rows, because MCC depends on that share: H1 +0.114, 95% interval [+0.083, +0.146]; HR +0.112, 95% interval [+0.080, +0.144]; H2 +0.025, 95% interval [+0.018, +0.033]; H3 +0.003, 95% interval [-4e-04, +0.006]; H5 -0.004, 95% interval [-0.007, -0.002]; H2m -0.428, 95% interval [-0.434, -0.422]; H3m +0.076, 95% interval [+0.055, +0.097]. Estimates only.
- Single rules maintained against the whole layer rebuilt, MCC: +2e-04, 95% interval [-3e-04, +0.001] (an estimate, not adjusted).
- The detector alone detected worse than an adaptive random forest with default settings (-0.014, 95% interval [-0.016, -0.011]; 10 seeds, an estimate without a test).
- The maintained hybrid detected worse than an adaptive random forest with default settings (-0.017, 95% interval [-0.019, -0.015]; 10 seeds, an estimate without a test).
- Late labels are a known handicap for a forest with drift detectors.
- Corrected data, H1: +0.020, 95% interval [+0.006, +0.034]; the same 40 seeds on the original data: +0.062, 95% interval [+0.045, +0.079].
- Corrected data, HR: +0.014, 95% interval [+0.002, +0.025]; the same 40 seeds on the original data: +0.059, 95% interval [+0.042, +0.076].
- Corrected data, H2: +1e-04, 95% interval [+3e-05, +2e-04]; the same 40 seeds on the original data: +0.015, 95% interval [+0.011, +0.020].
- Corrected data, H3: -4e-04, 95% interval [-0.001, +0.001]; the same 40 seeds on the original data: +3e-04, 95% interval [-0.002, +0.002]. The sign differs.
- Corrected data, H5: -0.006, 95% interval [-0.010, -0.003]; the same 40 seeds on the original data: -0.004, 95% interval [-0.006, -0.003].
- Corrected data, H2m: -0.406, 95% interval [-0.410, -0.402]; the same 40 seeds on the original data: -0.378, 95% interval [-0.383, -0.372].
- Corrected data, H3m: +0.024, 95% interval [+0.002, +0.047]; the same 40 seeds on the original data: +0.063, 95% interval [+0.043, +0.082].
- The same tests on the corrected data, 40 seeds: pattern B (original, 40 seeds: B). Other outcomes than on the original data with as many seeds: H3m equivalent (original: superior).
- With ssh-patator as the new attack, 10 seeds: H1 +0.075, 95% interval [+0.038, +0.113] (scenario: +0.076, 95% interval [+0.038, +0.114]); HR +0.074, 95% interval [+0.038, +0.111] (scenario: +0.075, 95% interval [+0.038, +0.111]); H2 +0.020, 95% interval [+0.010, +0.030] (scenario: +0.020, 95% interval [+0.010, +0.031]); H3 +4e-04, 95% interval [-0.004, +0.005] (scenario: +0.004, 95% interval [-0.004, +0.012]); H5 -0.003, 95% interval [-0.005, -5e-04] (scenario: -0.003, 95% interval [-0.004, -0.002]); H2m -0.373, 95% interval [-0.382, -0.363] (scenario: -0.376, 95% interval [-0.385, -0.367]); H3m +0.051, 95% interval [+0.011, +0.090] (scenario: +0.042, 95% interval [-0.002, +0.086]). No estimate changes its sign.
- With slowloris as the new attack, 10 seeds: H1 +0.060, 95% interval [+0.031, +0.090] (scenario: +0.076, 95% interval [+0.038, +0.114]); HR +0.043, 95% interval [+0.019, +0.067] (scenario: +0.075, 95% interval [+0.038, +0.111]); H2 -0.026, 95% interval [-0.041, -0.011] (scenario: +0.020, 95% interval [+0.010, +0.031]); H3 +0.001, 95% interval [-0.006, +0.009] (scenario: +0.004, 95% interval [-0.004, +0.012]); H5 -0.018, 95% interval [-0.027, -0.010] (scenario: -0.003, 95% interval [-0.004, -0.002]); H2m -0.004, 95% interval [-0.021, +0.013] (scenario: -0.376, 95% interval [-0.385, -0.367]); H3m -0.019, 95% interval [-0.046, +0.009] (scenario: +0.042, 95% interval [-0.002, +0.086]). The sign differs for H2, H3m.
- With slowhttptest as the new attack, 10 seeds: H1 +0.072, 95% interval [+0.038, +0.107] (scenario: +0.076, 95% interval [+0.038, +0.114]); HR +0.063, 95% interval [+0.032, +0.094] (scenario: +0.075, 95% interval [+0.038, +0.111]); H2 +0.024, 95% interval [+0.011, +0.038] (scenario: +0.020, 95% interval [+0.010, +0.031]); H3 -0.002, 95% interval [-0.010, +0.007] (scenario: +0.004, 95% interval [-0.004, +0.012]); H5 -0.011, 95% interval [-0.023, +5e-04] (scenario: -0.003, 95% interval [-0.004, -0.002]); H2m -0.302, 95% interval [-0.322, -0.281] (scenario: -0.376, 95% interval [-0.385, -0.367]); H3m +0.012, 95% interval [-0.024, +0.047] (scenario: +0.042, 95% interval [-0.002, +0.086]). The sign differs for H3.
- These versions share all other rows with the scenario. They are estimates and enter no synthesis.

## SC5

- Data: SC5, natural traffic from APPRAISE; 40 seeds.
- Pattern C. Under these drifts, rule-layer staleness did not measurably cost detection beyond the cost of fusion itself. Maintenance made no measurable difference.
- The maintained hybrid was better than the detector alone (+0.005, 95% interval [+0.003, +0.008]; the interval that matches the test, 98.8%, is [+0.002, +0.008]).
- Every tested hypothesis: H1 not shown, -0.003, 95% interval [-0.005, -4e-04]; the interval that matches the test, 98.3%, is [-0.006, +2e-04]; HR not shown, +0.001, 95% interval [-0.001, +0.003]; the interval that matches the test, 98.3%, is [-0.001, +0.003]; H2 not shown, -0.001, 95% interval [-0.003, +0.001]; the interval that matches the test, 98.3%, is [-0.003, +0.001]; H3 equivalent, +2e-06, 95% interval [-0.001, +0.001]; the interval that matches the test, 98%, is [-0.001, +0.001]; H5 positive, +0.005, 95% interval [+0.003, +0.008]; the interval that matches the test, 98.8%, is [+0.002, +0.008]; H2m negative, -0.069, 95% interval [-0.094, -0.044]; H3m equivalent, -0.001, 95% interval [-0.007, +0.005].
- The attribution to operator groups is reported as estimated.
- In terms of class-balanced correct rule coverage, addition contributed more than withdrawal, partly by construction.
- Timing rule maintenance by the supervised drift signal gave no benefit as large as 0.03 MCC over a fixed schedule, in line with much of the model-retraining literature, in streams where maintenance itself showed no measurable gain. Up to 7.2% of all seeds could behave differently without one having been seen.
- Timing rule maintenance by the supervised drift signal gave no benefit as large as 0.05 in class-balanced correct rule coverage over a fixed schedule, in streams where maintenance itself showed no measurable gain in it. Against frozen rules, signal-timed maintenance made it worse (-0.025, 95% interval [-0.035, -0.015]). Against frozen rules, scheduled maintenance made it worse (-0.024, 95% interval [-0.032, -0.016]). Up to 7.2% of all seeds could behave differently without one having been seen.
- Further streams: 8 of 8 samples of other flows from the same recorded hours; 40 of the 40 planned runs are usable. Mean over the streams, with an interval that covers the draw of the traffic and the seeds: H1 +1e-04, 95% interval [-0.003, +0.003]; HR -3e-04, 95% interval [-0.004, +0.003]; H2 -1e-06, 95% interval [-0.002, +0.002]; H3 -9e-05, 95% interval [-0.001, +0.001], 90% interval [-0.001, +0.001]; H5 +0.001, 95% interval [-0.001, +0.003]; H2m -0.006, 95% interval [-0.032, +0.021]; H3m +0.003, 95% interval [-1e-04, +0.007], 90% interval [+0.001, +0.006].
- Division among the operator groups on the further streams (Shapley values, MCC, mean over the streams): addition -2e-04, 95% interval [-0.003, +0.002]; withdrawal -2e-04, 95% interval [-0.001, +0.001]; reactivation -6e-07, 95% interval [-7e-06, +6e-06]; confidence refresh -2e-05, 95% interval [-4e-05, +4e-06].
- H3, equivalent, was shown on the one stream of SC5. The further streams did not confirm it (-9e-05, 95% interval [-0.001, +0.001], 90% interval [-0.001, +0.001]). Maintenance showed no measurable gain there, so equivalence would be trivial.
- H5, positive, was shown on the one stream of SC5. The further streams did not confirm it (+0.001, 95% interval [-0.001, +0.003]).
- H2m, negative, was shown on the one stream of SC5. The further streams did not confirm it (-0.006, 95% interval [-0.032, +0.021]).
- H3m, equivalent, was shown on the one stream of SC5. The further streams did not confirm it (+0.003, 95% interval [-1e-04, +0.007], 90% interval [+0.001, +0.006]). Maintenance showed no measurable gain there, so equivalence would be trivial.
- Not confirmed is not refuted.
- Standard deviation between streams, and between the seeds of one stream: H1 0.002 and 0.006; HR 0.003 and 0.007; H2 0.000 and 0.006; H3 0.000 and 0.002; H5 0.002 and 0.003; H2m 0.018 and 0.057; H3m 0.000 and 0.012. The first is a rough value, from 8 streams.
- Chance of a false claim within one scenario: at most 0.05 in each family and 0.10 over both; counting the labels superior and inferior, 0.06 for detection, 0.075 for explanation and 0.135 over both.
- The tests of a single scenario are not adjusted across scenarios: over six confirmatory scenarios the chance of at least one false claim could reach 0.81.
- Adjusted over all six confirmatory scenarios as well, family by family, these results still hold: H3, H5, H2m, H3m.
- Scope of every headline: labels that arrive late but complete, drift that is not adversarial, binary flow detection, and transparency understood as rule coverage.
- With signal-timed maintenance, rules decided 95.1% of the rows after the change.
- Cost of rule authority after the change, the detector alone minus frozen rules, MCC: -0.004, 95% interval [-0.007, -0.002]. Only the difference between after and before (H1) is the cost of staleness.
- Gain of maintenance over frozen rules, MCC: timed by the signal +0.001, 95% interval [-0.001, +0.003]; on a schedule +0.001, 95% interval [-0.001, +0.003].
- Gain of maintenance over frozen rules, class-balanced correct rule coverage: timed by the signal -0.025, 95% interval [-0.035, -0.015]; on a schedule -0.024, 95% interval [-0.032, -0.016].
- Division of the difference between maintained and frozen rules among the operator groups (Shapley values, MCC): addition +0.001, 95% interval [-0.001, +0.003]; withdrawal -2e-06, 95% interval [-4e-04, +4e-04]; reactivation -4e-05, 95% interval [-7e-05, -2e-05]; confidence refresh +1e-05, 95% interval [-9e-05, +1e-04]. Reactivation can act only on rules that another group has withdrawn, and a rule that is learned again counts as an addition: its share is partly a matter of construction, and Shapley credit passes part of its effect to the groups it depends on.
- Withdrawal as the only group minus addition as the only group, MCC: -0.001, 95% interval [-0.002, +0.001].
- Without the rows that equal a training row in every feature except times, 14.9% of the benign rows and 3.9% of the attack rows remain before the change, and 15.3% of the benign rows and 20.7% of the attack rows after it. On these, with each class at the share it has among all rows, because MCC depends on that share: H1 -0.096, 95% interval [-0.127, -0.064]; HR +0.015, 95% interval [+0.009, +0.021]; H2 -0.013, 95% interval [-0.017, -0.008]; H3 +0.001, 95% interval [-0.001, +0.002]; H5 +0.026, 95% interval [+0.014, +0.038]; H2m +0.008, 95% interval [-0.017, +0.033]; H3m +0.010, 95% interval [-0.001, +0.022]. Estimates only.
- Single rules maintained against the whole layer rebuilt, MCC: +0.006, 95% interval [+0.004, +0.007] (an estimate, not adjusted).
- The detector alone against an adaptive random forest with default settings: no difference was established (+0.019, 95% interval [-0.006, +0.045]; 10 seeds, an estimate without a test).
- The maintained hybrid against an adaptive random forest with default settings: no difference was established (+0.024, 95% interval [-0.003, +0.050]; 10 seeds, an estimate without a test).
- Late labels are a known handicap for a forest with drift detectors.

## SC6

- Data: SC6, a constructed stream from CSE-CIC-IDS2018; 40 seeds.
- No core pattern is assigned: the drift signal did not lead to maintenance.
- H1: not shown (-3e-05, 95% interval [-6e-05, -7e-06]; the interval that matches the test, 98.8%, is [-7e-05, +8e-07]).
- H5: positive (+2e-05, 95% interval [+9e-06, +3e-05]; the interval that matches the test, 99%, is [+6e-06, +3e-05]).
- Every tested hypothesis: H1 not shown, -3e-05, 95% interval [-6e-05, -7e-06]; the interval that matches the test, 98.8%, is [-7e-05, +8e-07]; H5 positive, +2e-05, 95% interval [+9e-06, +3e-05]; the interval that matches the test, 99%, is [+6e-06, +3e-05].
- HR is not evaluable: the drift signal did not lead to maintenance. The estimate is 0 in every seed, without a test.
- H2 is not evaluable: the drift signal did not lead to maintenance. The estimate is 0 in every seed, without a test.
- H3 is not evaluable: the drift signal did not lead to maintenance. The estimate is +1e-05, 95% interval [-5e-08, +2e-05], without a test.
- H2m is not evaluable: the drift signal did not lead to maintenance. The estimate is 0 in every seed, without a test.
- H3m is not evaluable: the drift signal did not lead to maintenance. The estimate is -0.004, 95% interval [-0.006, -0.002], without a test.
- H5 then describes rules that were not maintained after the boundary.
- Further streams: 8 of 8 streams of the same design, with the benign traffic of other recorded days and other attack rows; 40 of the 40 planned runs are usable. Mean over the streams, with an interval that covers the draw of the traffic and the seeds: H1 -1e-04, 95% interval [-3e-04, +7e-05]; H5 +1e-04, 95% interval [-8e-05, +4e-04].
- On the further streams, HR: not evaluable (the drift signal did not lead to maintenance).
- On the further streams, H2: not evaluable (the drift signal did not lead to maintenance).
- On the further streams, H3: not evaluable (the drift signal did not lead to maintenance).
- On the further streams, H2m: not evaluable (the drift signal did not lead to maintenance).
- On the further streams, H3m: not evaluable (the drift signal did not lead to maintenance).
- On the further streams, the drift signal did not lead to maintenance. H5 describes rules there that were mostly not maintained, and confirms nothing.
- H5, positive, was shown on the one stream of SC6. The further streams cannot confirm it, because on all of them the rules were mostly not maintained (+1e-04, 95% interval [-8e-05, +4e-04]).
- Not confirmed is not refuted.
- Standard deviation between streams, and between the seeds of one stream: H1 0.000 and 0.000; H5 0.000 and 0.000. The first is a rough value, from 8 streams.
- Chance of a false claim within one scenario: at most 0.05 in each family and 0.10 over both; counting the labels superior and inferior, 0.06 for detection, 0.075 for explanation and 0.135 over both.
- The tests of a single scenario are not adjusted across scenarios: over six confirmatory scenarios the chance of at least one false claim could reach 0.81.
- Adjusted over all six confirmatory scenarios as well, family by family, these results still hold: H5.
- Scope of every headline: labels that arrive late but complete, drift that is not adversarial, binary flow detection, and transparency understood as rule coverage.
- With signal-timed maintenance, rules decided 98.5% of the rows after the change.
- Cost of rule authority after the change, the detector alone minus frozen rules, MCC: -2e-05, 95% interval [-3e-05, -9e-06]. Only the difference between after and before (H1) is the cost of staleness.
- Gain of maintenance over frozen rules, MCC: timed by the signal 0 in every seed; on a schedule -1e-05, 95% interval [-2e-05, +5e-08].
- Gain of maintenance over frozen rules, class-balanced correct rule coverage: timed by the signal 0 in every seed; on a schedule +0.004, 95% interval [+0.002, +0.006].
- Division of the difference between maintained and frozen rules among the operator groups (Shapley values, MCC): addition 0 in every seed; withdrawal 0 in every seed; reactivation 0 in every seed; confidence refresh 0 in every seed. Reactivation can act only on rules that another group has withdrawn, and a rule that is learned again counts as an addition: its share is partly a matter of construction, and Shapley credit passes part of its effect to the groups it depends on.
- Withdrawal as the only group minus addition as the only group, MCC: 0 in every seed.
- Without the rows that equal a training row in every feature except times, 8.9% of the benign rows and 7.9% of the attack rows remain before the change, and 27.2% of the benign rows and 7.5% of the attack rows after it. On these, with each class at the share it has among all rows, because MCC depends on that share: H1 -2e-04, 95% interval [-0.001, +6e-05]; HR 0 in every seed; H2 0 in every seed; H3 +1e-04, 95% interval [-3e-05, +3e-04]; H5 +4e-05, 95% interval [-3e-05, +1e-04]; H2m 0 in every seed; H3m -0.031, 95% interval [-0.039, -0.023]. Estimates only.
- Single rules maintained against the whole layer rebuilt: not evaluable, the drift signal did not lead to maintenance.
- The detector alone detected better than an adaptive random forest with default settings (+0.001, 95% interval [+0.001, +0.002]; 10 seeds, an estimate without a test).
- The maintained hybrid detected better than an adaptive random forest with default settings (+0.001, 95% interval [+0.001, +0.002]; 10 seeds, an estimate without a test).
- Late labels are a known handicap for a forest with drift detectors.

## SC7

- Data: SC7, a constructed stream from CSE-CIC-IDS2018; 40 seeds.
- Pattern C. Under these drifts, rule-layer staleness did not measurably cost detection beyond the cost of fusion itself. Maintenance made no measurable difference.
- The maintained hybrid was not measurably different from the detector alone (-3e-05, 95% interval [-6e-05, +4e-06]; the interval that matches the test, 98.8%, is [-7e-05, +1e-05]).
- Every tested hypothesis: H1 not shown, -4e-05, 95% interval [-7e-05, -7e-06]; the interval that matches the test, 98.8%, is [-7e-05, +2e-06]; HR not shown, +3e-05, 95% interval [-2e-05, +7e-05]; the interval that matches the test, 98.8%, is [-3e-05, +9e-05]; H2 not shown, -2e-05, 95% interval [-6e-05, +2e-05]; the interval that matches the test, 98.8%, is [-7e-05, +4e-05]; H3 equivalent, -4e-05, 95% interval [-7e-05, -3e-06]; the interval that matches the test, 98%, is [-8e-05, +4e-06]; H5 not shown, -3e-05, 95% interval [-6e-05, +4e-06]; the interval that matches the test, 98.8%, is [-7e-05, +1e-05]; H2m negative, -0.076, 95% interval [-0.083, -0.070]; the interval that matches the test, 97.5%, is [-0.084, -0.069]; H3m equivalent, +0.018, 95% interval [+0.009, +0.028]; the interval that matches the test, 90%, is [+0.011, +0.026].
- The attribution to operator groups is reported as estimated.
- In terms of class-balanced correct rule coverage, addition contributed more than withdrawal, partly by construction.
- Timing rule maintenance by the supervised drift signal gave no benefit as large as 0.03 MCC over a fixed schedule, in line with much of the model-retraining literature. Up to 7.2% of all seeds could behave differently without one having been seen.
- Timing rule maintenance by the supervised drift signal gave no benefit as large as 0.05 in class-balanced correct rule coverage over a fixed schedule. A small difference in favour of signal-timed maintenance was detected, below the margin. Up to 7.2% of all seeds could behave differently without one having been seen.
- Further streams: 8 of 8 streams of the same design, with the benign traffic of other recorded days and other attack rows; 40 of the 40 planned runs are usable. Mean over the streams, with an interval that covers the draw of the traffic and the seeds: H1 -1e-04, 95% interval [-2e-04, +1e-05]; HR -1e-04, 95% interval [-2e-04, -5e-05]; H2 +1e-04, 95% interval [+5e-05, +3e-04]; H3 -7e-05, 95% interval [-1e-04, -2e-05], 90% interval [-1e-04, -3e-05]; H5 -8e-05, 95% interval [-2e-04, +2e-05]; H2m -0.083, 95% interval [-0.094, -0.071]; H3m +0.012, 95% interval [-0.002, +0.026], 90% interval [+0.001, +0.023].
- Division among the operator groups on the further streams (Shapley values, MCC, mean over the streams): addition -1e-04, 95% interval [-3e-04, -5e-05]; withdrawal 0 in every stream; reactivation 0 in every stream; confidence refresh +2e-06, 95% interval [-1e-06, +4e-06].
- The further streams confirm the outcome of H2m, H3m.
- H3, equivalent, was shown on the one stream of SC7. The further streams did not confirm it (-7e-05, 95% interval [-1e-04, -2e-05], 90% interval [-1e-04, -3e-05]). Maintenance showed no measurable gain there, so equivalence would be trivial.
- Not confirmed is not refuted.
- Standard deviation between streams, and between the seeds of one stream: H1 0.000 and 0.000; HR 0.000 and 0.000; H2 0.000 and 0.000; H3 0.000 and 0.000; H5 0.000 and 0.000; H2m 0.007 and 0.028; H3m 0.010 and 0.030. The first is a rough value, from 8 streams.
- Chance of a false claim within one scenario: at most 0.05 in each family and 0.10 over both; counting the labels superior and inferior, 0.06 for detection, 0.075 for explanation and 0.135 over both.
- The tests of a single scenario are not adjusted across scenarios: over six confirmatory scenarios the chance of at least one false claim could reach 0.81.
- Adjusted over all six confirmatory scenarios as well, family by family, these results still hold: H3, H2m, H3m.
- Scope of every headline: labels that arrive late but complete, drift that is not adversarial, binary flow detection, and transparency understood as rule coverage.
- With signal-timed maintenance, rules decided 98.4% of the rows after the change.
- Cost of rule authority after the change, the detector alone minus frozen rules, MCC: +5e-05, 95% interval [+4e-06, +1e-04]. Only the difference between after and before (H1) is the cost of staleness.
- Gain of maintenance over frozen rules, MCC: timed by the signal +3e-05, 95% interval [-2e-05, +7e-05]; on a schedule +6e-05, 95% interval [+1e-05, +1e-04].
- Gain of maintenance over frozen rules, class-balanced correct rule coverage: timed by the signal +0.077, 95% interval [+0.070, +0.083]; on a schedule +0.058, 95% interval [+0.049, +0.067].
- Division of the difference between maintained and frozen rules among the operator groups (Shapley values, MCC): addition +2e-05, 95% interval [-2e-05, +6e-05]; withdrawal 0 in every seed; reactivation 0 in every seed; confidence refresh +7e-06, 95% interval [+2e-07, +1e-05]. Reactivation can act only on rules that another group has withdrawn, and a rule that is learned again counts as an addition: its share is partly a matter of construction, and Shapley credit passes part of its effect to the groups it depends on.
- Withdrawal as the only group minus addition as the only group, MCC: -2e-05, 95% interval [-7e-05, +2e-05].
- Without the rows that equal a training row in every feature except times, 23.8% of the benign rows and 8.0% of the attack rows remain before the change, and 23.6% of the benign rows and 30.3% of the attack rows after it. On these, with each class at the share it has among all rows, because MCC depends on that share: H1 -0.001, 95% interval [-0.002, -4e-04]; HR +1e-04, 95% interval [-4e-05, +3e-04]; H2 -9e-05, 95% interval [-2e-04, +6e-05]; H3 -9e-05, 95% interval [-2e-04, +3e-05]; H5 -4e-05, 95% interval [-1e-04, +7e-05]; H2m -0.255, 95% interval [-0.277, -0.232]; H3m +0.063, 95% interval [+0.034, +0.093]. Estimates only.
- Single rules maintained against the whole layer rebuilt, MCC: +3e-05, 95% interval [-3e-06, +7e-05] (an estimate, not adjusted).
- The detector alone against an adaptive random forest with default settings: no difference was established (-0.001, 95% interval [-0.004, +0.002]; 10 seeds, an estimate without a test).
- The maintained hybrid against an adaptive random forest with default settings: no difference was established (-0.001, 95% interval [-0.004, +0.002]; 10 seeds, an estimate without a test).
- Late labels are a known handicap for a forest with drift detectors.
- With goldeneye as the new attack, 10 seeds: H1 -0.004, 95% interval [-0.006, -0.002] (scenario: -3e-05, 95% interval [-1e-04, +5e-05]); HR +3e-05, 95% interval [-2e-05, +9e-05] (scenario: +8e-05, 95% interval [-5e-05, +2e-04]); H2 -4e-05, 95% interval [-8e-05, +6e-06] (scenario: -6e-05, 95% interval [-2e-04, +5e-05]); H3 +4e-04, 95% interval [-1e-04, +0.001] (scenario: -4e-05, 95% interval [-9e-05, +6e-06]); H5 +0.004, 95% interval [+0.002, +0.005] (scenario: -7e-06, 95% interval [-7e-05, +6e-05]); H2m -0.005, 95% interval [-0.010, +2e-04] (scenario: -0.077, 95% interval [-0.097, -0.056]); H3m +0.043, 95% interval [+0.002, +0.084] (scenario: +0.011, 95% interval [-0.011, +0.032]). The sign differs for H3, H5.
- With slowloris as the new attack, 10 seeds: H1 +0.009, 95% interval [+0.004, +0.015] (scenario: -3e-05, 95% interval [-1e-04, +5e-05]); HR +0.003, 95% interval [+0.002, +0.003] (scenario: +8e-05, 95% interval [-5e-05, +2e-04]); H2 -9e-06, 95% interval [-4e-04, +4e-04] (scenario: -6e-05, 95% interval [-2e-04, +5e-05]); H3 -0.004, 95% interval [-0.008, -4e-04] (scenario: -4e-05, 95% interval [-9e-05, +6e-06]); H5 -0.007, 95% interval [-0.012, -0.002] (scenario: -7e-06, 95% interval [-7e-05, +6e-05]); H2m -0.014, 95% interval [-0.028, +0.001] (scenario: -0.077, 95% interval [-0.097, -0.056]); H3m +0.016, 95% interval [-0.004, +0.036] (scenario: +0.011, 95% interval [-0.011, +0.032]). The sign differs for H1.
- With hoic as the new attack, 10 seeds: H1 +0.018, 95% interval [-0.006, +0.042] (scenario: -3e-05, 95% interval [-1e-04, +5e-05]); HR +0.011, 95% interval [-0.005, +0.028] (scenario: +8e-05, 95% interval [-5e-05, +2e-04]); H2 -4e-04, 95% interval [-0.001, +1e-04] (scenario: -6e-05, 95% interval [-2e-04, +5e-05]); H3 -0.006, 95% interval [-0.012, +0.001] (scenario: -4e-05, 95% interval [-9e-05, +6e-06]); H5 -0.007, 95% interval [-0.016, +0.002] (scenario: -7e-06, 95% interval [-7e-05, +6e-05]); H2m -0.117, 95% interval [-0.191, -0.044] (scenario: -0.077, 95% interval [-0.097, -0.056]); H3m -0.001, 95% interval [-0.016, +0.013] (scenario: +0.011, 95% interval [-0.011, +0.032]). The sign differs for H1, H3m.
- With loic-udp as the new attack, 10 seeds: H1 +0.016, 95% interval [+0.002, +0.030] (scenario: -3e-05, 95% interval [-1e-04, +5e-05]); HR +0.005, 95% interval [-0.006, +0.017] (scenario: +8e-05, 95% interval [-5e-05, +2e-04]); H2 +1e-04, 95% interval [+7e-05, +2e-04] (scenario: -6e-05, 95% interval [-2e-04, +5e-05]); H3 -0.004, 95% interval [-0.007, -0.001] (scenario: -4e-05, 95% interval [-9e-05, +6e-06]); H5 -0.011, 95% interval [-0.017, -0.005] (scenario: -7e-06, 95% interval [-7e-05, +6e-05]); H2m -0.357, 95% interval [-0.394, -0.319] (scenario: -0.077, 95% interval [-0.097, -0.056]); H3m +0.064, 95% interval [+0.011, +0.117] (scenario: +0.011, 95% interval [-0.011, +0.032]). The sign differs for H1, H2.
- With botnet as the new attack, 10 seeds: H1 +0.113, 95% interval [+0.089, +0.137] (scenario: -3e-05, 95% interval [-1e-04, +5e-05]); HR +0.093, 95% interval [+0.068, +0.119] (scenario: +8e-05, 95% interval [-5e-05, +2e-04]); H2 +0.003, 95% interval [-0.001, +0.007] (scenario: -6e-05, 95% interval [-2e-04, +5e-05]); H3 -0.004, 95% interval [-0.009, +0.002] (scenario: -4e-05, 95% interval [-9e-05, +6e-06]); H5 -0.020, 95% interval [-0.027, -0.012] (scenario: -7e-06, 95% interval [-7e-05, +6e-05]); H2m -0.307, 95% interval [-0.349, -0.264] (scenario: -0.077, 95% interval [-0.097, -0.056]); H3m +0.033, 95% interval [-0.017, +0.084] (scenario: +0.011, 95% interval [-0.011, +0.032]). The sign differs for H1, H2.
- With portscan as the new attack, 10 seeds: H1 +0.058, 95% interval [+0.054, +0.061] (scenario: -3e-05, 95% interval [-1e-04, +5e-05]); HR +0.054, 95% interval [+0.049, +0.060] (scenario: +8e-05, 95% interval [-5e-05, +2e-04]); H2 +0.019, 95% interval [+0.006, +0.031] (scenario: -6e-05, 95% interval [-2e-04, +5e-05]); H3 +0.009, 95% interval [+0.001, +0.017] (scenario: -4e-05, 95% interval [-9e-05, +6e-06]); H5 -0.003, 95% interval [-0.008, +0.001] (scenario: -7e-06, 95% interval [-7e-05, +6e-05]); H2m -0.240, 95% interval [-0.325, -0.155] (scenario: -0.077, 95% interval [-0.097, -0.056]); H3m -0.008, 95% interval [-0.091, +0.074] (scenario: +0.011, 95% interval [-0.011, +0.032]). The sign differs for H1, H2, H3, H3m.
- These versions share all other rows with the scenario. They are estimates and enter no synthesis.

## Synthesis

- Core patterns by scenario: SC1 (exploratory) B, SC2 B, SC3 none, SC4 B, SC5 C, SC6 none, SC7 C.
- Heterogeneous or inconclusive: H1 misses its rule (+0.013, 95% interval [-0.013, +0.039]); HR misses its rule (+0.018, 95% interval [-0.025, +0.062]). There is no general headline. The results of each scenario are the result. This is not evidence of no effect.
- In SC3, SC6, in more than half of the seeds, the drift signal led to no maintenance after the change. H5 is in the pooled value, but describes rules there that were mostly not maintained after the boundary.
- Withdrawal against addition, in Shapley credit for MCC, is heterogeneous or inconclusive (+0.002, 95% interval [-0.012, +0.016]). The attribution to operator groups is reported as estimated.
- Division of the difference between maintained and frozen rules among the operator groups (Shapley values, MCC, pooled by the synthesis model): addition +0.008, 95% interval [-0.007, +0.023]; withdrawal +0.013, 95% interval [-0.035, +0.061] (without SC7 with 0 in every seed); reactivation -1e-05, 95% interval [-7e-05, +4e-05] (without SC7 with 0 in every seed); confidence refresh +7e-06, 95% interval [-1e-05, +3e-05]. Reactivation can act only on rules that another group has withdrawn, and a rule that is learned again counts as an addition: its share is partly a matter of construction, and Shapley credit passes part of its effect to the groups it depends on.
- In terms of class-balanced correct rule coverage, withdrawal against addition is heterogeneous or inconclusive (-0.137, 95% interval [-0.396, +0.122]).
- Timing rule maintenance by the supervised drift signal gave no benefit as large as 0.03 MCC over a fixed schedule, in line with much of the model-retraining literature, on average across the pooled streams (CIC-IDS2017: SC2, SC4; APPRAISE: SC5; CSE-CIC-IDS2018: SC7); but in the other measure: whether signal-timed and scheduled maintenance are equivalent within ±0.05 in class-balanced correct rule coverage is heterogeneous or inconclusive (+0.018, 90% interval [-0.018, +0.054]: the 90% interval of the synthesis leaves the margin; the estimate leaves the margin, or its 90% interval twice the margin, in SC4; one of the two was better by its own test in SC4). For H3: In a pooled scenario without an outlying seed, up to 7.2% of all seeds could behave differently without one having been seen. Trivial, because maintenance showed no measurable gain there: SC5.
- H3: SC7 showed it on its own stream, but its further streams did not confirm it. No wider claim rests on it.
- HR: SC3 is left out (the drift signal did not lead to maintenance; its value is -7e-06).
- HR: SC6 is left out (the drift signal did not lead to maintenance; its value is 0).
- H2: SC3 is left out (the drift signal did not lead to maintenance; its value is +7e-06).
- H2: SC6 is left out (the drift signal did not lead to maintenance; its value is 0).
- H2m: SC3 is left out (the drift signal did not lead to maintenance; its value is +1e-04).
- H2m: SC6 is left out (the drift signal did not lead to maintenance; its value is 0).
- H3: SC3 is left out (the drift signal did not lead to maintenance; its value is -4e-04).
- H3: SC6 is left out (the drift signal did not lead to maintenance; its value is +1e-05).
- H3m: SC3 is left out (the drift signal did not lead to maintenance; its value is +0.022).
- H3m: SC6 is left out (the drift signal did not lead to maintenance; its value is -0.004).
- All pooled scenarios: pattern none; H1 misses its rule, +0.013, 95% interval [-0.013, +0.039] [between scenarios: tau 0.024, I2 100%, 95% prediction interval [-0.058, +0.084]]; HR misses its rule, +0.018, 95% interval [-0.025, +0.062] [between scenarios: tau 0.026, I2 100%, 95% prediction interval [-0.110, +0.146]]; H2 misses its rule, +0.002, 95% interval [-0.012, +0.016] [between scenarios: tau 0.009, I2 99%, 95% prediction interval [-0.041, +0.045]]; H5 misses its rule, -0.002, 95% interval [-0.007, +0.003] [between scenarios: tau 0.005, I2 100%, 95% prediction interval [-0.016, +0.013]]; H2m misses its rule, -0.137, 95% interval [-0.396, +0.122] [between scenarios: tau 0.162, I2 100%, 95% prediction interval [-0.919, +0.645]]; H3 meets its rule, -4e-05, 95% interval [-1e-04, +4e-05], 90% interval [-9e-05, +2e-05], which its rule uses [between scenarios: tau 0.000, I2 0%, 95% prediction interval [-1e-04, +7e-05]]; H3m misses its rule, +0.018, 95% interval [-0.031, +0.066], 90% interval [-0.018, +0.054], which its rule uses [between scenarios: tau 0.029, I2 97%, 95% prediction interval [-0.124, +0.160]].
- SC2 to SC5 alone: pattern none; H1 misses its rule, +0.020, 95% interval [-0.027, +0.067] [between scenarios: tau 0.029, I2 100%, 95% prediction interval [-0.118, +0.158]]; HR misses its rule, +0.024, 95% interval [-0.050, +0.099] [between scenarios: tau 0.029, I2 98%]; H2 misses its rule, +0.003, 95% interval [-0.025, +0.030] [between scenarios: tau 0.011, I2 98%]; H5 misses its rule, -0.003, 95% interval [-0.013, +0.007] [between scenarios: tau 0.006, I2 99%, 95% prediction interval [-0.032, +0.027]]; H2m misses its rule, -0.157, 95% interval [-0.637, +0.323] [between scenarios: tau 0.193, I2 100%]; H3 meets its rule, +0.001, 95% interval [-0.002, +0.003], 90% interval [-0.001, +0.002], which its rule uses [between scenarios: tau 0.001, I2 62%]; H3m misses its rule, +0.018, 95% interval [-0.075, +0.112], 90% interval [-0.045, +0.082], which its rule uses [between scenarios: tau 0.037, I2 98%].
- The intervals of the synthesis are not adjusted across estimands. The prediction intervals rest on few scenarios and are wide.
- Scope of every headline: labels that arrive late but complete, drift that is not adversarial, binary flow detection, and transparency understood as rule coverage.
- The synthesis with SC2, SC3, SC4 on the corrected data: pattern none (original: none). It differs: H3m meets its rule, instead of: misses its rule.
- Synthesis with the corrected data, HR: SC3 is left out (the drift signal did not lead to maintenance; its value is -2e-06).
- Synthesis with the corrected data, H2: SC3 is left out (the drift signal did not lead to maintenance; its value is +2e-06).
- Synthesis with the corrected data, H2m: SC3 is left out (the drift signal did not lead to maintenance; its value is +4e-04).
- Synthesis with the corrected data, H3: SC3 is left out (the drift signal did not lead to maintenance; its value is -1e-04).
- Synthesis with the corrected data, H3m: SC3 is left out (the drift signal did not lead to maintenance; its value is +0.014).
- If SC5, SC6, SC7 enter with the mean of their further streams, and with a standard error that covers the draw of the traffic: H1 +0.013, 95% interval [-0.012, +0.039] [between scenarios: tau 0.023, I2 100%, 95% prediction interval [-0.057, +0.083]]; HR +0.018, 95% interval [-0.026, +0.062] [between scenarios: tau 0.027, I2 100%, 95% prediction interval [-0.112, +0.147]]; H2 +0.002, 95% interval [-0.012, +0.017] [between scenarios: tau 0.009, I2 99%, 95% prediction interval [-0.040, +0.044]]; H3 +3e-04, 95% interval [-0.001, +0.002], 90% interval [-0.001, +0.001], which its rule uses [between scenarios: tau 0.001, I2 67%, 95% prediction interval [-0.003, +0.003]]; H5 -0.002, 95% interval [-0.007, +0.002] [between scenarios: tau 0.004, I2 100%, 95% prediction interval [-0.014, +0.009]]; H2m -0.123, 95% interval [-0.399, +0.154] [between scenarios: tau 0.173, I2 100%, 95% prediction interval [-0.957, +0.712]]; H3m +0.017, 95% interval [-0.030, +0.065], 90% interval [-0.018, +0.052], which its rule uses [between scenarios: tau 0.029, I2 97%, 95% prediction interval [-0.122, +0.156]].
- By conditions 1 to 3, or by the pooled interval for equivalence, this gives: H1 no direction; HR no direction; H2 no direction; H5 no direction; H2m no direction; H3 within the margin; H3m not within the margin. It is a sensitivity analysis and sets no headline.
- Left out here as in the primary synthesis, where the reasons stand: HR: SC3, SC6; H2: SC3, SC6; H3: SC3, SC6; H2m: SC3, SC6; H3m: SC3, SC6.
- Rule-by-rule maintenance against rebuilding the whole layer, MCC. The study did not distinguish the two, on average across the pooled streams (CIC-IDS2017: SC2, SC4; APPRAISE: SC5; CSE-CIC-IDS2018: SC7), +0.001, 95% interval [-0.003, +0.006]; SC2 to SC5 alone do not meet the rule (+0.002, 95% interval [-0.007, +0.010]) (an estimate, not adjusted, and outside the stated error rates); difference in class-balanced correct rule coverage: +0.029 [-0.009, +0.067]; difference in coverage: +0.031 [-0.006, +0.068]; difference in churn: -4e-04 [-0.001, +4e-04]; share of post-region rows on which the rebuilt layer was empty: 0.0%. Maintenance rule by rule is not recommended for its detection.
- M-drift against M-reb: SC3 is left out (the drift signal did not lead to maintenance; its value is +2e-06).
- M-drift against M-reb: SC6 is left out (the drift signal did not lead to maintenance; its value is 0).
- Share of rows decided by rules after the change, with signal-timed maintenance: 82.2% to 98.5% by scenario.

## Early check

- The early check gave the verdict: go.
- EC1: extra loss after the change +0.008, 95% interval [+0.005, +0.011], over 40 seeds; before it, the frozen rules decided 96.8% of the rows.
- EC2: extra loss after the change +0.045, 95% interval [+0.028, +0.062], over 40 seeds; before it, the frozen rules decided 98.5% of the rows.

## Record

- This report was written by the program a97cae33.
- The operating system changed in the course of the runs: Windows-11-10.0.26200-SP0; Windows-11-10.0.26300-SP0.
