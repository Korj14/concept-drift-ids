"""Live inherited symbolic selection bound to future-only S confirmation.

Small fixed evidence is a function test, not an experimental prediction/arm.
"""
from __future__ import annotations

from dataclasses import replace
import numpy as np
import pytest
from concept_drift_ids.cd_symbolic_arms import (
    SymbolicOpportunity, SymbolicOperatorConfig, SymbolicValidationRecord,
    ValidationBlockResult, open_symbolic_transaction,
)
from concept_drift_ids.cd_symbolic_lifecycle import (
    CandidateRule, OnlineRuleGate, migrate_r0_v2_rules,
)
from concept_drift_ids.stage10a_s_selection import validate_and_confirm_s_selection
from concept_drift_ids.symbolic import Condition, Rule


def _test_inputs():
    baseline_rule=Rule(
        rule_id="historical",lineage_id="historical",rule_base_version="R0.v2",
        seed=0,conditions=(Condition("x",">",0.5),),consequent=1,
        confidence=1,support=0.5,covered_count=50,class_precision=1,
        neural_fidelity=1,stability=1,complexity=1,lifecycle_state="active",
        source_candidate_id="historical",validation_evidence_id="old",
    )
    state=migrate_r0_v2_rules(
        seed=0,rules=[baseline_rule],neural_checkpoint_sha256="a"*64
    )
    gate=OnlineRuleGate(
        min_support=0,min_covered=1,min_class_precision=0,
        min_precision_lcb=0,min_neural_fidelity=0,min_fidelity_lcb=0,
        min_stability=0,bootstrap_replicates=1,
    )
    config=SymbolicOperatorConfig(gate=gate,validation_rows=8)
    candidate=CandidateRule(
        candidate_id="new-candidate",seed=0,
        conditions=(Condition("x","<=",0.5),),consequent=0,
        generation_evidence_id="generated",
    )
    opportunity=SymbolicOpportunity(
        arm="d_drift",opportunity_id=1,source="drift",
        logical_clock=99,shared_neural_checkpoint_sha256="a"*64,
    )
    transaction=open_symbolic_transaction(
        opportunity,neural_checkpoint_sha256="a"*64,
        checkpoint_publication_effective_index=100,
        generation_row_ids=[f"g{i}" for i in range(10000)],
        generation_evidence_id="generated",candidates=[candidate],
        operator_config=config,
    )
    def r(prefix,i,origin):
        return SymbolicValidationRecord(
            row_id=f"{prefix}{i}",origin_index=origin,
            maturity_index=origin+5000,
            neural_checkpoint_sha256="a"*64,
            features=np.array([float(i%2)],dtype=np.float32),
            true_label=i%2,neural_decision=i%2
        )
    validation=ValidationBlockResult(
        "complete",tuple(r("v",i,100+i) for i in range(8))
    )
    future=tuple(r("c",i,5200+i) for i in range(8))
    return dict(
        initial_s_state=state,transaction=transaction,validation=validation,
        confirmation_records=future,feature_names=["x"],
        operator_config=config,next_checkpoint_effective_index=None,
        required_confirmation_rows=8,
    )


def test_s_selection_is_rederived_before_independent_confirmation():
    r=validate_and_confirm_s_selection(**_test_inputs())
    assert r.selection_status=="selected_then_confirmation_evaluated"
    assert r.selected_candidate_ids==("new-candidate",)
    assert r.confirmation.status=="independently_confirmed_subset"
    assert r.confirmation.publication_effective_index==10208
    assert r.s_phase_b_rule_publication_authorized is False


def test_s_confirmation_rejects_substituted_generation_origin():
    kw=_test_inputs()
    c=kw["transaction"].candidates[0]
    kw["transaction"]=replace(kw["transaction"],candidates=(replace(
        c,generation_evidence_id="fake-generation"
    ),))
    with pytest.raises(ValueError,match="identity/operator"):
        validate_and_confirm_s_selection(**kw)


def test_s_confirmation_never_reuses_selection_rows():
    kw=_test_inputs()
    kw["confirmation_records"]=(kw["validation"].records[0],*kw["confirmation_records"])
    with pytest.raises(ValueError,match="duplicates/leaks"):
        validate_and_confirm_s_selection(**kw)


def test_s_confirmation_does_not_publish_on_supersession():
    kw=_test_inputs()
    kw["next_checkpoint_effective_index"]=5300
    r=validate_and_confirm_s_selection(**kw)
    assert r.confirmation.status=="superseded_before_confirmation"
    assert r.confirmation.publication_effective_index is None
    assert r.s_phase_b_rule_publication_authorized is False


def test_s_selection_does_not_mutate_primary_baseline():
    kw=_test_inputs()
    before=kw["initial_s_state"].canonical_sha256
    _=validate_and_confirm_s_selection(**kw)
    assert kw["initial_s_state"].canonical_sha256==before
    assert kw["initial_s_state"].version_number==0


def test_confirmed_candidate_is_delayed_into_s_rule_base():
    from concept_drift_ids.stage10a_s_selection import derive_s_delayed_rule_base
    kw=_test_inputs()
    before=kw["initial_s_state"].canonical_sha256
    result=derive_s_delayed_rule_base(**kw)
    assert result.selection.confirmation.status=="independently_confirmed_subset"
    assert result.state is not None
    assert result.valid_from==10208
    assert result.s_variant_frozen is False
    assert any(
        r.source_candidate_id=="new-candidate" and r.valid_from==10208
        for r in result.state.active_revisions()
    )
    assert kw["initial_s_state"].canonical_sha256==before


def test_unconfirmed_or_superseded_candidate_cannot_publish_s_state():
    from concept_drift_ids.stage10a_s_selection import derive_s_delayed_rule_base
    kw=_test_inputs()
    kw["next_checkpoint_effective_index"]=5300
    result=derive_s_delayed_rule_base(**kw)
    assert result.state is None and result.valid_from is None
    kw=_test_inputs()
    from dataclasses import replace
    kw["confirmation_records"]=tuple(
        replace(r,true_label=0) for r in kw["confirmation_records"]
    )
    result=derive_s_delayed_rule_base(**kw)
    assert result.state is None and result.valid_from is None


def test_historical_candidate_id_collision_is_not_reinterpreted_as_new():
    kw=_test_inputs()
    from dataclasses import replace
    candidate=kw["transaction"].candidates[0]
    kw["transaction"]=replace(
        kw["transaction"],candidates=(replace(candidate,candidate_id="historical"),)
    )
    with pytest.raises(ValueError,match="collides with historical"):
        validate_and_confirm_s_selection(**kw)


@pytest.mark.parametrize("case", ["empty", "failed", "superseded", "censored", "confirmed"])
def test_maintenance_independent_of_later_candidate_outcome(case):
    from concept_drift_ids.stage10a_s_selection import derive_s_delayed_rule_base
    from concept_drift_ids.cd_symbolic_lifecycle import verify_lifecycle_state
    kw = _test_inputs()
    # Historical rule covers nothing. New candidate covers every row.
    kw["validation"] = replace(kw["validation"], records=tuple(
        replace(r, features=np.array([0.0])) for r in kw["validation"].records))
    if case == "empty":
        kw["transaction"] = replace(kw["transaction"], candidates=())
    elif case == "failed":
        kw["confirmation_records"] = tuple(replace(r, true_label=0)
                                            for r in kw["confirmation_records"])
    elif case == "superseded":
        kw["next_checkpoint_effective_index"] = 5300
    elif case == "censored":
        kw["confirmation_records"] = ()
    result = derive_s_delayed_rule_base(**kw)
    maintained = result.maintenance
    verify_lifecycle_state(maintained)
    assert result.maintenance_clock == 5108
    assert not maintained.active_revisions()
    assert maintained.revisions[-1].failure_streak == 1
    assert maintained.revisions[-1].lifecycle_state == "demoted"
    assert maintained.revisions[-1].valid_from == 5108
    if case == "confirmed":
        after = result.state
        verify_lifecycle_state(after)
        assert after.parent_version_sha256 == maintained.canonical_sha256
        assert after.revisions[:len(maintained.revisions)] == maintained.revisions
        assert after.active_revisions()[0].valid_from == 10208
        assert after.version_number == maintained.version_number + 1
    else:
        assert result.state is None


def test_phase_b_uses_future_slice_and_preserves_both_clocks(monkeypatch):
    from concept_drift_ids import stage10a_s_phase_b as arm
    from concept_drift_ids.cd_symbolic_runner import SharedSymbolicRow
    kw = _test_inputs()
    txn = kw["transaction"]
    monkeypatch.setattr(arm, "_generation_result", lambda **_: (
        txn.candidates, txn.generation_evidence_id, "ok", {}, {}))
    monkeypatch.setattr(arm, "_periodic_generation_ids", lambda *a, **k: txn.generation_row_ids)
    monkeypatch.setattr(arm, "frozen_periodic_opportunities", lambda: [
        SymbolicOpportunity("d_periodic", 1, "periodic", 99, None),
        SymbolicOpportunity("d_periodic", 2, "periodic", 6000, None)])
    rows = [SharedSymbolicRow(
        row_id=f"stage10a-logical-{i:06d}", origin_index=i, maturity_index=i+5000,
        features=np.array([float(i%2)]), true_label=i%2,
        neural_probability=float(i%2), neural_checkpoint_sha256="a"*64,
    ) for i in range(5208)]
    predictions = [dict(row_id=x.row_id, origin_index=x.origin_index,
                        maturity_index=x.maturity_index, checkpoint_sha256="a"*64,
                        neural_probability=x.neural_probability) for x in rows]
    result = arm.run_s_confirmation_arm(
        seed=0, source_arm="d_periodic", initial_state=kw["initial_s_state"],
        shared_identity_sha256="test", shared_predictions=predictions, shared_events=[],
        replay_transactions=[], checkpoint_chain=[
            dict(checkpoint_file_sha256="a"*64, publication_effective_index=0)],
        rows=rows, feature_names=["x"], model_resolver=lambda _: None,
        operator_config=kw["operator_config"], required_confirmation_rows=8)
    assert [clock for clock, _ in result.publications] == [5108, 10117]
    assert result.state_for_prediction_index(5107) == kw["initial_s_state"]
    assert result.state_for_prediction_index(10116) == result.publications[0][1]
    assert result.state_for_prediction_index(10117) == result.final_state
    assert result.opportunities[1].status == "pending_confirmation_skip"


def test_b1000_replays_actual_gate_and_rejects_swapped_evidence():
    from types import SimpleNamespace
    from concept_drift_ids.cd_symbolic_arms import complete_symbolic_transaction
    from concept_drift_ids.stage10a_s_diagnostics import bootstrap_diagnostic
    kw = _test_inputs()
    gate = replace(kw["operator_config"].gate, bootstrap_replicates=100)
    config = replace(kw["operator_config"], gate=gate)
    txn = replace(kw["transaction"], operator_config_sha256=config.sha256())
    validation = kw["validation"]
    result = complete_symbolic_transaction(
        kw["initial_s_state"], txn, validation, feature_names=["x"],
        validation_evidence_id="test", publication_effective_index=5108,
        operator_config=config)
    c = txn.candidates[0]
    item = SimpleNamespace(
        arm=txn.arm, opportunity_id=1, validation_row_ids=validation.row_ids,
        neural_checkpoint_sha256=txn.neural_checkpoint_sha256,
        generation_evidence_id=txn.generation_evidence_id, lifecycle=result,
        generation_payload={"candidates": [dict(
            seed=0, candidate_id=c.candidate_id, antecedent=[x.to_dict() for x in c.conditions],
            consequent=c.consequent, generation_evidence_id=c.generation_evidence_id)]})
    a = bootstrap_diagnostic(item, validation.records, ["x"], 0, gate)
    assert a == bootstrap_diagnostic(item, validation.records, ["x"], 0, gate)
    assert a[0]["stability_1000"] == 1 and not a[0]["flag"]
    with pytest.raises(ValueError, match="identity"):
        bootstrap_diagnostic(item, validation.records[::-1], ["x"], 0, gate)


def test_withdrawal_and_evaluator_denominators():
    from concept_drift_ids.stage10a_s_diagnostics import withdrawal_step, explanation_metrics
    streak = 0
    states = []
    for status in ["quality_failed", "evidence_insufficient", "quality_failed",
                   "quality_failed", "valid"]:
        kind, streak = withdrawal_step(streak, status)
        states.append(kind)
    assert states == ["pending", "abstaining", "demoted", "retired", "active"]
    assert streak == 0
    summary = explanation_metrics([0, 0, 1], [0, -1, -1], [0, 1, 0], [0, 1, 0], [0, 1, 0])
    assert summary[0]["correct_coverage"] == .5
    assert summary[1]["correct_on_covered"] is None
    assert summary["uncovered_rate"] == summary["conflict_rate"] == 1/3
    assert summary["fnr"] == 1 and summary["fpr"] == .5
    assert explanation_metrics([1], [1], [1], [1], [0])["fpr"] is None


def test_authority_windows_and_withdrawal_use_real_revision_history():
    from types import SimpleNamespace
    from concept_drift_ids.stage10a_s_selection import derive_s_delayed_rule_base
    from concept_drift_ids.stage10a_s_diagnostics import authority_metrics, withdrawal_history
    kw = _test_inputs()
    result = derive_s_delayed_rule_base(**kw)
    arm = SimpleNamespace(initial_state=kw["initial_s_state"], final_state=result.state,
                          publications=((5108, result.maintenance), (10208, result.state)))
    report = authority_metrics(arm, 10207, 10209, [(10208, "quality_failed")])
    assert report["continuity"] == 0 and report["churn"] == 1
    assert report["staleness"] == 1
    assert sum(v[0] for v in report["persistence"].values()) == 2
    assert authority_metrics(arm, 0, 1, [])["continuity"] is None
    assert withdrawal_history(arm)[-1]["wd2"] == "active"


def test_controller_rejects_invalid_seed_before_any_host_io():
    from tools.stage10.stage10a_host_inputs import provision_inputs, check_child_bytes
    with pytest.raises(ValueError, match="identity"):
        provision_inputs(source_root=None, checkpoint_root=None, output_parent=None,
                         attempt_id="test", seed=True, writer_uid=1010, writer_gid=1010,
                         escrow_uid=1011, escrow_gid=1011)
    with pytest.raises(ValueError, match="original"):
        check_child_bytes(0, [{"checkpoint_file_sha256": "0"*64}], None)


def test_periodic_confirmation_first_vote_with_full_windows():
    """Run the actual selector, gates and inference on a separable synthetic stream."""
    import torch
    from concept_drift_ids.cd_symbolic_runner import SharedSymbolicRow
    from concept_drift_ids.cd_symbolic_lifecycle import active_rules_for_inference
    from concept_drift_ids.stage10a_s_phase_b import run_s_confirmation_arm
    from concept_drift_ids.symbolic import infer_symbolic

    from concept_drift_ids.neural import BinaryMLP

    # A fixed synthetic logit makes both classes unambiguous at the frozen threshold.
    names = tuple(f"x{i}" for i in range(77))
    with torch.random.fork_rng(devices=[]):
        model = BinaryMLP(input_features=77, hidden_layers=(), dropout=0.0).eval()
        layer = model.network[0]
    with torch.no_grad():
        layer.weight.zero_()
        layer.weight[0, 0] = 8
    x = np.zeros((2, 77), dtype=np.float32)
    x[:, 0] = [-1, 1]
    with torch.no_grad():
        scores = torch.sigmoid(model(torch.from_numpy(x))).tolist()
    checkpoint = "a" * 64
    rows = [SharedSymbolicRow(f"stage10a-logical-{i:06d}", i, i+5000, x[i%2], i%2,
                              scores[i%2], checkpoint) for i in range(138530-5000)]
    predictions = [dict(row_id=r.row_id, origin_index=r.origin_index, maturity_index=r.maturity_index,
                        checkpoint_sha256=checkpoint, neural_probability=r.neural_probability)
                   for r in rows]
    # The initial rule never fires. Only confirmed candidates can supply votes.
    rule = Rule("old", "old", "R0.v2", 0, (Condition("x1", ">", .5),), 1,
                1, .5, 50, 1, 1, 1, 1, "active", "historical", "old")
    state = migrate_r0_v2_rules(seed=0, rules=[rule], neural_checkpoint_sha256=checkpoint)
    arm = run_s_confirmation_arm(
        seed=0, source_arm="d_periodic", initial_state=state,
        shared_identity_sha256="synthetic", shared_predictions=predictions,
        shared_events=[], replay_transactions=[], rows=rows, feature_names=names,
        checkpoint_chain=[dict(checkpoint_file_sha256=checkpoint, publication_effective_index=0)],
        model_resolver=lambda _: model)
    first, second, *_ = arm.opportunities
    assert first.maintenance_effective_index == 42707
    assert first.confirmation_row_ids == tuple(r.row_id for r in rows[42708:52708])
    assert first.publication_effective_index == 57708
    assert first.independently_confirmed_candidate_ids
    assert second.status == "pending_confirmation_skip"

    def votes(clock):
        rules = active_rules_for_inference(arm.state_for_prediction_index(clock))
        return infer_symbolic(x, feature_names=names, rules=rules)["symbolic_class"].tolist()

    assert votes(57707) == [-1, -1]
    assert votes(57708) == [0, 1]
