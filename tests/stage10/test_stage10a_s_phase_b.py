"""Read-only S-confirm Phase-B integration contract; NO real treatment."""
import numpy as np
import pytest
from concept_drift_ids.cd_symbolic_lifecycle import migrate_r0_v2_rules
from concept_drift_ids.cd_symbolic_runner import SharedSymbolicRow
from concept_drift_ids.stage10a_s_phase_b import run_s_confirmation_arm
from concept_drift_ids.symbolic import Condition, Rule


def _test_arm():
    r=Rule(
        rule_id="r0",lineage_id="r0",rule_base_version="R0.v2",seed=0,
        conditions=(Condition("f0","<=",0.5),),consequent=0,
        confidence=1,support=.5,covered_count=50,class_precision=1,
        neural_fidelity=1,stability=1,complexity=1,lifecycle_state="active",
        source_candidate_id="historical",validation_evidence_id="historical",
    )
    state=migrate_r0_v2_rules(
        seed=0,rules=[r],neural_checkpoint_sha256="a"*64
    )
    rows=[
        SharedSymbolicRow(
            row_id=f"stage10a-logical-{i:06d}",origin_index=i,
            maturity_index=i+5000,features=np.zeros(1,dtype=np.float32),
            true_label=i%2,neural_probability=0.1,
            neural_checkpoint_sha256="a"*64,
        ) for i in range(2)
    ]
    predictions=[dict(
        row_id=x.row_id,origin_index=x.origin_index,
        maturity_index=x.maturity_index,
        checkpoint_sha256=x.neural_checkpoint_sha256,
        neural_probability=x.neural_probability,
    ) for x in rows]
    return dict(
        seed=0,source_arm="d_drift",initial_state=state,
        shared_identity_sha256="sealed-shared-test",
        shared_predictions=predictions,shared_events=[],
        replay_transactions=[],checkpoint_chain=[
            dict(checkpoint_file_sha256="a"*64,publication_effective_index=0)
        ],rows=rows,feature_names=["f0"],
        model_resolver=lambda _: pytest.fail("A model was loaded"),
    )


def test_no_drift_means_no_spurious_s_rule_and_no_checkpoint_load():
    kw=_test_arm()
    r=run_s_confirmation_arm(**kw)
    assert r.publications==() and r.opportunities==()
    assert r.final_state.canonical_sha256==kw["initial_state"].canonical_sha256
    assert r.prospective_s_method_frozen is False
    assert r.stage10a_release_authorized is False


def test_unsealed_prediction_identity_rejected():
    kw=_test_arm()
    kw["shared_predictions"][0]["neural_probability"]=0.7
    with pytest.raises(ValueError,match="neural score"):
        run_s_confirmation_arm(**kw)


def test_no_neural_replay_for_drift_cannot_publish():
    kw=_test_arm()
    kw["shared_events"]=[{
        "event_type":"drift_event","status":"confirmed","event_id":"e1",
        "logical_clock":1,"neural_checkpoint_sha256":"a"*64
    }]
    r=run_s_confirmation_arm(**kw)
    assert len(r.opportunities)==1
    assert r.opportunities[0].status=="blocked_no_neural_child"
    assert r.publications==()


def test_wrong_arm_fails_before_loading_checkpoint():
    kw=_test_arm()
    kw["source_arm"]="s_confirm_fake"
    with pytest.raises(ValueError,match="seed/arm"):
        run_s_confirmation_arm(**kw)


def test_h5_periodic_uses_5000_mature_rows_and_a_disjoint_validation():
    from dataclasses import replace
    from concept_drift_ids.stage10a_s_phase_b import run_s_h5_arm
    kw = _test_arm()
    # Single class generation avoids loading any model. Validation is binary.
    rows = [replace(kw["rows"][0], row_id=f"stage10a-logical-{i:06d}",
                    origin_index=i, maturity_index=i+5000,
                    true_label=int(27706 < i < 27807)) for i in range(32707)]
    kw.update(source_arm="d_periodic", rows=rows, model_resolver=lambda _: None,
              shared_predictions=[dict(
                  row_id=x.row_id, origin_index=x.origin_index, maturity_index=x.maturity_index,
                  checkpoint_sha256=x.neural_checkpoint_sha256, neural_probability=x.neural_probability
              ) for x in rows])
    result = run_s_h5_arm(**kw)
    assert result.variant == "S-H5"
    assert len(result.opportunities) == 4
    assert result.opportunities[0].validation_row_ids == tuple(r.row_id for r in rows[27707:])
    assert result.publications[0][0] == 37707
    assert result.opportunities[1].status.startswith("right_censored_validation")
    assert result.stage10a_release_authorized is False


def test_s_evaluator_preserves_unavailable_classes_and_checks_alignment(monkeypatch):
    from dataclasses import replace
    from concept_drift_ids import stage10a_s_reporting as reports
    from concept_drift_ids.cd_symbolic_evaluation import evaluate_dynamic_symbolic_trajectory
    kw = _test_arm()
    kw["shared_identity_sha256"] = "a"*64
    arm = run_s_confirmation_arm(**kw)
    monkeypatch.setattr(reports, "ROWS", 6)
    monkeypatch.setattr(reports, "BOUNDARY", 2)
    y = np.array([0, 0, 0, 1, 1, 0])
    probabilities = np.array([.1, .2, .1, .9, .7, .3])
    evaluation = evaluate_dynamic_symbolic_trajectory(
        seed=0, X=np.array([[0.], [0.], [1.], [1.], [0.], [0.]]), y_true=y,
        neural_probability=probabilities, feature_names=["f0"], trajectory=arm)
    inputs = dict(sealed_arm_sha256=reports.arm_digest(arm), snapshot_sha256="a"*64,
                  shared_probabilities=probabilities)
    result = reports.supplementary_report(arm, evaluation, y, **inputs)
    assert result["windows"]["pre"]["mcsc"] is None
    assert result["windows"]["full"]["mcsc"] == evaluation.explanation["mcsc"]
    assert result["windows"]["post"]["explanation"]["n"] == 4
    assert result["opportunities"]["counts"]["scheduled"] == 0
    with pytest.raises(ValueError, match="Fusion"):
        reports.supplementary_report(arm, replace(evaluation, thresholded_decision=1-evaluation.thresholded_decision),
                                     y, **inputs)
    with pytest.raises(ValueError, match="identity"):
        reports.supplementary_report(replace(arm, seed=1), evaluation, y, **inputs)


def test_paired_summaries_keep_failures_and_reject_unmatched_inputs():
    from concept_drift_ids.stage10a_s_reporting import paired_summary
    left = [dict(seed=i, arm="d_drift", variant="S-CF-D", status="valid",
                 snapshot_sha256=str(i)*64, windows={"post": {"mcc": i/8, "mcsc": .25}})
            for i in range(5)]
    right = [dict(r, variant="R", windows={"post": {"mcc": 0., "mcsc": .5}})
             for r in reversed(left)]
    result = paired_summary(left, right)
    assert result["descriptive"]["mcc"]["mean"] == .25
    assert result["descriptive"]["mcsc"]["median"] == -.25
    with pytest.raises(ValueError, match="Unmatched"):
        paired_summary(left, [dict(right[0], snapshot_sha256="a"*64), *right[1:]])
    with pytest.raises(ValueError, match="Invalid seed"):
        paired_summary(left, right + right[:1])
    right[0] = dict(seed=4, status="blocked", reason="missing seal")
    partial = paired_summary(left, right)
    assert partial["descriptive"] is None
    assert partial["paired_seeds"][4]["right_reason"] == "missing seal"
    assert partial["paired_seeds"][4]["difference"] is None


def test_sealed_report_matches_primary_comparator_and_rejects_wrong_order(monkeypatch):
    from hashlib import sha256
    from io import BytesIO
    from concept_drift_ids import stage10a_s_reporting as reports
    from concept_drift_ids.cd_symbolic_runner import run_drift_symbolic_arm
    from concept_drift_ids.frozen_preprocessing import load_frozen_preprocessing

    monkeypatch.setattr(reports, "ROWS", 6)
    monkeypatch.setattr(reports, "BOUNDARY", 2)
    def serialize(x):
        buf = BytesIO()
        np.save(buf, x, allow_pickle=False)
        return buf.getvalue()

    features = serialize(np.zeros((6, 77), dtype=np.float32))
    targets = serialize(np.array([0, 0, 0, 1, 1, 0], dtype=np.uint8))
    binding = dict(seed=0, observations_sha256=sha256(features).hexdigest(),
                   private_labels_sha256=sha256(targets).hexdigest())
    pred = [dict(neural_probability=.1) for _ in range(6)]
    snapshot = dict(seed=0, binding_sha256=reports.canonical_sha256(binding),
                    streams=dict(predictions=reports.records_sha256(pred)))
    pin = reports.canonical_sha256(snapshot)
    snapshot["snapshot_sha256"] = pin
    names = tuple(load_frozen_preprocessing().feature_columns)
    kw = _test_arm()
    kw["shared_identity_sha256"] = pin
    rule = kw["initial_state"].active_revisions()[0].to_rule()
    from dataclasses import replace
    rule = replace(rule, conditions=(Condition(names[0], "<=", .5),))
    kw["initial_state"] = migrate_r0_v2_rules(seed=0, rules=[rule], neural_checkpoint_sha256="a"*64)
    inputs = dict(snapshot=snapshot, snapshot_sha256=pin, binding=binding, predictions=pred,
                  feature_bytes=features, target_bytes=targets, feature_names=names)
    for arm in (run_s_confirmation_arm(**kw), run_drift_symbolic_arm(**{k: v for k, v in kw.items() if k != "source_arm"})):
        inputs["arm_sha256"] = reports.arm_digest(arm)
        row = reports.evaluate_sealed_arm(arm, **inputs)
        assert row["windows"]["post"]["mcsc"] == .5
        assert reports.canonical_sha256(row)
        with pytest.raises(ValueError, match="material"):
            reports.evaluate_sealed_arm(arm, **dict(inputs, feature_names=names[::-1]))
        with pytest.raises(ValueError, match="substitution"):
            reports.evaluate_sealed_arm(arm, **dict(inputs, target_bytes=targets+b"x"))
