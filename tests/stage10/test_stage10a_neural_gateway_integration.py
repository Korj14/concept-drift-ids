"""Integration tests for the REAL shared runner's optional label-free path.

Synthetic minimal model parameters only. No original source/checkpoint, no
Stage-10A neural treatment, no outcome metrics, no execution authorization.
"""
from __future__ import annotations

import hashlib

import numpy as np
import pytest

from concept_drift_ids.cd_shared_runner import AnchorRow, ControlPlaneConfig, StreamRow
from concept_drift_ids.stage10a_control_runner import (
    Stage10AControlPlaneRunner, Stage10ALabelGrant, UnlabeledStreamRow,
)
from concept_drift_ids.neural import BinaryMLP
from concept_drift_ids.stage10a_neural_input import SealedStage10AFeatureRows


def _runner(tmp_path):
    model = BinaryMLP(input_features=77, hidden_layers=(2,), dropout=0.0)
    # This synthetic one-anchor budget is for a no-update interface test only.
    config = ControlPlaneConfig(replay_anchor_rows=1, replay_online_rows=0)
    return Stage10AControlPlaneRunner(
        seed=0, initial_model=model, initial_checkpoint_sha256="a" * 64,
        monitor_threshold=0.5, anchor_rows=[
            AnchorRow("historical-anchor", np.zeros(77, dtype=np.float32), 0)
        ], checkpoint_dir=tmp_path / "test-only-checkpoints",
        run_id="gate-interface-test-only", git_commit="b" * 40,
        config=config,
    )


class _GrantStub:
    def __init__(self, *, premature=False, omit=False):
        self.calls = []
        self.premature = premature
        self.omit = omit

    def commit_prediction(self, **kwargs):
        assert "true_label" not in kwargs
        assert "boundary_index" not in kwargs
        self.calls.append(kwargs)
        index = kwargs["origin_index"]
        if self.premature:
            return Stage10ALabelGrant(index, 1)
        if index < 5000 or self.omit:
            return None
        return Stage10ALabelGrant(index - 5000, 1)


def _rows(n):
    x = np.zeros(77, dtype=np.float32)
    return [UnlabeledStreamRow(f"r{i}", x) for i in range(n)]


def test_label_free_real_runner_path_releases_only_after_commit(tmp_path, monkeypatch):
    runner = _runner(tmp_path)
    monkeypatch.setattr(runner, "_predict_one", lambda model, features: 0.25)
    gate = _GrantStub()
    result = runner.run(_rows(5001), label_gateway=gate)
    assert len(gate.calls) == 5001
    assert gate.calls[0]["origin_index"] == 0
    assert gate.calls[5000]["maturity_index"] == 10000
    assert result.pending_labels == 5000
    assert len(result.predictions) == 5001
    assert len(result.detector_observations) == 1
    releases = [x for x in result.events if x["event_type"] == "label_release"]
    assert len(releases) == 1
    assert releases[0]["origin_index"] == 0


def test_gateway_refuses_labeled_input_before_model_call(tmp_path, monkeypatch):
    runner = _runner(tmp_path)
    monkeypatch.setattr(runner, "_predict_one", lambda *a: pytest.fail("model called"))
    with pytest.raises(ValueError, match="label-free"):
        runner.run([StreamRow("r0", np.zeros(77), 1)], label_gateway=_GrantStub())


def test_gateway_refuses_premature_label_and_no_label_after_maturity(tmp_path, monkeypatch):
    runner = _runner(tmp_path)
    monkeypatch.setattr(runner, "_predict_one", lambda *a: 0.25)
    with pytest.raises(ValueError, match="before maturity"):
        runner.run(_rows(1), label_gateway=_GrantStub(premature=True))
    with pytest.raises(ValueError, match="missing, early or forged"):
        runner.run(_rows(5001), label_gateway=_GrantStub(omit=True))


def test_feature_reader_rejects_non_frozen_tensor(tmp_path):
    f = tmp_path / "test-features.npy"
    np.save(f, np.zeros((2, 77), dtype=np.float32), allow_pickle=False)
    sha = hashlib.sha256(f.read_bytes()).hexdigest()
    with pytest.raises(ValueError, match="Unexpected frozen"):
        SealedStage10AFeatureRows(f, expected_sha256=sha)
    with pytest.raises(ValueError, match="byte hash"):
        SealedStage10AFeatureRows(f, expected_sha256="0" * 64)
    link = tmp_path / "bad-symlink.npy"
    link.symlink_to(f)
    with pytest.raises(ValueError, match="Symlink"):
        SealedStage10AFeatureRows(link, expected_sha256=sha)


def test_journal_and_event_join_against_existing_runner(tmp_path, monkeypatch):
    """The same gateway interface test now checks the controller-side join."""
    from io import BytesIO
    from concept_drift_ids import stage10a_privileged_escrow as escrow
    from tools.stage10 import stage10a_phase_a_join as join
    runner = _runner(tmp_path)
    monkeypatch.setattr(runner, "_predict_one", lambda *a: 0.25)
    monkeypatch.setattr(join, "ROWS", 5001)
    gate = _GrantStub()
    rows = [UnlabeledStreamRow(f"stage10a-logical-{i:06d}", row.features)
            for i, row in enumerate(_rows(5001))]
    result = runner.run(rows, label_gateway=gate)
    join._events(result, runner.run_id, runner.git_commit)
    binding = dict(attempt="join-test", seed=0, private_labels_sha256="e"*64)
    prev = escrow._hash(escrow._canonical(dict(
        attempt_id=binding["attempt"], seed=0, labels_sha256="e"*64, schema=escrow.SCHEMA)))
    # Serialize the existing test's actual calls with the escrow writer.
    path = tmp_path / "journal"
    with path.open("xb", buffering=0) as file:
        for call in gate.calls:
            prev = escrow._record_write(file.fileno(), dict(
                **call, schema=escrow.SCHEMA, attempt_id="join-test", event="prediction"), prev)
        prev = escrow._record_write(file.fileno(), dict(
            event="label_grant", logical_clock=5000, origin_index=0, private_labels_sha256="e"*64), prev)
        end = escrow._record_write(file.fileno(), dict(
            event="complete", rows=5001, matured=1, right_censored=5000), prev)
    raw = path.read_bytes()
    def verify(data):
        return join._journal(BytesIO(data), result.predictions, binding, runner.run_id)
    assert verify(raw) == end
    for changed in (raw[:-1], raw+b"x", raw.replace(b'"logical_clock":5000', b'"logical_clock":4999')):
        with pytest.raises(ValueError, match="Escrow|Trailing"):
            verify(changed)
    result.predictions[0]["neural_probability"] = .5
    with pytest.raises(ValueError, match="Escrow"):
        verify(raw)
    with pytest.raises(ValueError, match="prediction"):
        join._events(result, runner.run_id, runner.git_commit)


def test_phase_b_projection_excludes_censored_targets_and_binds_features(tmp_path, monkeypatch):
    from concept_drift_ids import stage10a_phase_b_inputs as inputs, stage10a_neural_input as vault
    from concept_drift_ids.cd_control_plane import canonical_sha256
    from concept_drift_ids.cd_evidence import records_sha256
    monkeypatch.setattr(inputs, "FROZEN_ROWS", 5002)
    monkeypatch.setattr(vault, "FROZEN_ROWS", 5002)
    f = tmp_path / "features.npy"
    np.save(f, np.zeros((5002, 77), dtype=np.float32), allow_pickle=False)
    predictions = [dict(origin_index=i, maturity_index=i+5000, row_id=f"stage10a-logical-{i:06d}",
                        neural_probability=.3, checkpoint_sha256="a"*64) for i in range(5002)]
    streams = dict(predictions=predictions, events=[], replay_transactions=[], checkpoint_chain=[])
    snapshot = dict(seed=0, streams={k: records_sha256(v) for k, v in streams.items()})
    snapshot["snapshot_sha256"] = canonical_sha256(snapshot)
    prefix = bytes([1, 0])
    projection = dict(seed=0, snapshot_sha256=snapshot["snapshot_sha256"],
                      targets_sha256=hashlib.sha256(prefix).hexdigest(),
                      features_sha256=hashlib.sha256(f.read_bytes()).hexdigest())
    kwargs = dict(snapshot=snapshot, projection=projection, projection_sha256=canonical_sha256(projection),
                  feature_path=f, **streams)
    view = inputs.phase_b_inputs(prefix=prefix, **kwargs)
    assert len(view["rows"]) == len(view["shared_predictions"]) == 2
    assert [x.true_label for x in view["rows"]] == [1, 0]
    assert not view["rows"][0].features.flags.writeable
    for malformed in (prefix+b"\x01", prefix[::-1], bytes([1, 2])):
        with pytest.raises(ValueError, match="prefix"):
            inputs.phase_b_inputs(prefix=malformed, **kwargs)
    predictions[-1]["neural_probability"] = .8
    with pytest.raises(ValueError, match="substitution"):
        inputs.phase_b_inputs(prefix=prefix, **kwargs)


def test_replay_join_checks_exact_sample_and_child_parent():
    from types import SimpleNamespace
    from dataclasses import asdict
    from concept_drift_ids.cd_control_plane import ADAPTATION_SHUFFLE_SEED_BASE, NeuralUpdateConfig
    from concept_drift_ids.cd_control_plane import canonical_sha256, row_ids_sha256, select_replay_ids
    from tools.stage10.stage10a_phase_a_join import _transactions
    current = [f"row{i}" for i in range(10000)]
    anchors = [f"anchor{i}" for i in range(10000)]
    replay = list(select_replay_ids(anchor_ids=anchors, online_items=[], current_row_ids=current, event_id=1))
    tx = dict(action_clock=14999, event_id=1, parent_checkpoint_sha256="a"*64,
              current_row_ids=current, current_row_ids_sha256=row_ids_sha256(current),
              replay_row_ids=replay, replay_row_ids_sha256=row_ids_sha256(replay),
              reservoir_identity_sha256="f"*64)
    digest = canonical_sha256(tx)
    tx.update(evidence_sha256=digest, child_checkpoint_sha256="b"*64,
              child_state_sha256="c"*64, publication_effective_index=15000, epoch_losses=[.5]*5,
              neural_update=asdict(NeuralUpdateConfig()), shuffle_seed=ADAPTATION_SHUFFLE_SEED_BASE+1)
    chain = [dict(checkpoint_file_sha256="a"*64),
             dict(evidence_sha256=digest, checkpoint_file_sha256="b"*64, child_state_sha256="c"*64,
                  event_id="drift-1", publication_effective_index=15000)]
    t = SimpleNamespace(seed=0, checkpoint_chain=chain, replay_transactions=[tx],
                        predictions=[dict(row_id=x, checkpoint_sha256="a"*64) for x in current])
    _transactions(t, anchors)
    with pytest.raises(ValueError, match="sample"):
        _transactions(t, anchors[::-1])
    chain[0]["checkpoint_file_sha256"] = "b"*64
    with pytest.raises(ValueError, match="ancestry"):
        _transactions(t, anchors)


def test_full_budget_update_replays_after_rng_perturbation():
    from dataclasses import asdict
    import torch
    from concept_drift_ids.cd_control_plane import (
        adapt_neural_checkpoint, NeuralUpdateConfig, row_ids_sha256, state_dict_sha256,
    )
    from tools.stage10.stage10a_update_replay import verify_update

    torch.manual_seed(7)
    parent = BinaryMLP(input_features=77, hidden_layers=(4, 2), dropout=.1)
    before = state_dict_sha256(parent)
    rng = np.random.default_rng(7)
    x = rng.standard_normal((20000, 77), dtype=np.float32)
    y = (x[:, 0] > 0).astype(np.int8)
    ids = [f"fixture-{i}" for i in range(len(y))]
    result = adapt_neural_checkpoint(
        parent, X_current=x[:10000], y_current=y[:10000], X_replay=x[10000:],
        y_replay=y[10000:], seed=2, event_id=1)
    tx = dict(event_id=1, neural_update=asdict(NeuralUpdateConfig()),
              shuffle_seed=result.shuffle_seed, epoch_losses=list(result.epoch_losses),
              parent_checkpoint_sha256="a"*64, child_checkpoint_sha256="b"*64,
              child_state_sha256=result.state_sha256, current_row_ids=ids[:10000],
              current_row_ids_sha256=row_ids_sha256(ids[:10000]), replay_row_ids=ids[10000:],
              replay_row_ids_sha256=row_ids_sha256(ids[10000:]))
    args = dict(seed=2, parent=parent, lookup=dict(zip(ids, zip(x, y))),
                parent_record=dict(child_state_sha256=before, checkpoint_file_sha256="a"*64),
                child_record=dict(event_id="drift-1", parent_state_sha256=before,
                                  child_state_sha256=result.state_sha256, checkpoint_file_sha256="b"*64))
    torch.manual_seed(91)
    np.random.seed(91)
    assert verify_update(tx=tx, **args) == result.state_sha256
    assert state_dict_sha256(parent) == before
    for change in (dict(shuffle_seed=result.shuffle_seed+1),
                   dict(neural_update=dict(tx["neural_update"], learning_rate=.01)),
                   dict(epoch_losses=tx["epoch_losses"][:-1])):
        with pytest.raises(ValueError, match="settings"):
            verify_update(tx=dict(tx, **change), **args)
    with pytest.raises(ValueError, match="diverged"):
        verify_update(tx=dict(tx, epoch_losses=[0.0]*5), **args)
