"""Read-only Phase-B inputs. No private vault, original CSV or evaluator data."""
from dataclasses import asdict
from hashlib import sha256

from .cd_control_plane import canonical_sha256
from .cd_evidence import records_sha256
from .frozen_preprocessing import load_frozen_preprocessing
from .cd_symbolic_lifecycle import verify_lifecycle_state
from .cd_symbolic_runner import SharedSymbolicRow, SymbolicArmTrajectory
from .stage10a_neural_input import SealedStage10AFeatureRows, FROZEN_ROWS
from .stage10a_privileged_escrow import LATENCY


def phase_b_inputs(*, snapshot, projection, projection_sha256, feature_path, prefix,
                   predictions, events, replay_transactions, checkpoint_chain):
    """The trusted controller must provide the projection pin separately.

    Only the prefix with released labels enters symbolic generation. The full
    neural vector remains in the sealed evidence for subsequent evaluation.
    """
    seal = snapshot["snapshot_sha256"]
    if (canonical_sha256(projection) != projection_sha256
            or projection["snapshot_sha256"] != seal or projection["seed"] != snapshot["seed"]
            or canonical_sha256({k: v for k, v in snapshot.items() if k != "snapshot_sha256"}) != seal):
        raise ValueError("Mismatched Phase-B projection")
    count = FROZEN_ROWS - LATENCY
    if (type(prefix) is not bytes or len(prefix) != count or any(value > 1 for value in prefix)
            or sha256(prefix).hexdigest() != projection["targets_sha256"]):
        raise ValueError("Invalid released label prefix")
    streams = dict(predictions=predictions, events=events, replay_transactions=replay_transactions,
                   checkpoint_chain=checkpoint_chain)
    if len(predictions) != FROZEN_ROWS or any(
            records_sha256(rows) != snapshot["streams"][name] for name, rows in streams.items()):
        raise ValueError("Shared trajectory substitution")
    features = SealedStage10AFeatureRows(feature_path, expected_sha256=projection["features_sha256"])
    rows = []
    for i in range(count):
        pred = predictions[i]
        x = features[i]
        if pred["origin_index"] != i or pred["maturity_index"] != i+LATENCY or pred["row_id"] != x.row_id:
            raise ValueError("Feature and prediction order mismatch")
        rows.append(SharedSymbolicRow(
            row_id=x.row_id, origin_index=i, maturity_index=i+LATENCY,
            features=x.features, true_label=prefix[i],
            neural_probability=pred["neural_probability"],
            neural_checkpoint_sha256=pred["checkpoint_sha256"]))
    return dict(seed=snapshot["seed"], shared_identity_sha256=seal, rows=tuple(rows),
                feature_names=tuple(load_frozen_preprocessing().feature_columns),
                shared_predictions=tuple(predictions[:count]), shared_events=tuple(events),
                replay_transactions=tuple(replay_transactions), checkpoint_chain=tuple(checkpoint_chain))


def arm_digest(arm):
    """Pin all Phase-B revisions, publication clocks and opportunity records."""
    for state in (arm.initial_state, *(s for _, s in arm.publications), arm.final_state):
        verify_lifecycle_state(state)
    last = arm.publications[-1][1] if arm.publications else arm.initial_state
    # R can advance inactive maintenance history without changing the
    # inference version. Its compact publication list omits those entries.
    if (last.canonical_sha256 != arm.final_state.canonical_sha256
            or not isinstance(arm, SymbolicArmTrajectory) and last != arm.final_state):
        raise ValueError("Unpublished terminal S state")
    return canonical_sha256(asdict(arm))

def consume_arm(*, source_arm, variant, initial_state, initial_sha256,
                snapshot_sha256, model_resolver, raw_affine=None, **packet):
    """Run one read-only comparison and return its trajectory and content digest.

    Caller owns the independent pins and persists each result before starting
    another arm. Diagnostics based on existing histories need no new trajectory.
    """
    from .cd_symbolic_runner import frozen_c_arm, run_drift_symbolic_arm, run_periodic_symbolic_arm

    if packet["snapshot"]["snapshot_sha256"] != snapshot_sha256:
        raise ValueError("Wrong shared snapshot")
    verify_lifecycle_state(initial_state)
    if (initial_state.version_number != 0 or initial_state.seed != packet["snapshot"]["seed"]
            or canonical_sha256(asdict(initial_state)) != initial_sha256):
        raise ValueError("Wrong initial rule base")
    view = phase_b_inputs(**packet)
    chain = view["checkpoint_chain"]
    if not chain or any(r.neural_checkpoint_sha256 != chain[0]["checkpoint_file_sha256"]
                        for r in initial_state.revisions):
        raise ValueError("Initial rule checkpoint mismatch")
    shared = dict(seed=view["seed"], initial_state=initial_state,
                  shared_identity_sha256=snapshot_sha256)
    if (variant, source_arm) == ("R", "c_frozen_symbolic"):
        arm = frozen_c_arm(**shared)
    else:
        if source_arm not in ("d_drift", "d_periodic"):
            raise ValueError("Unknown maintenance arm")
        args = dict(view, initial_state=initial_state, model_resolver=model_resolver,
                    raw_affine=raw_affine)
        if variant == "R":
            if source_arm == "d_drift":
                arm = run_drift_symbolic_arm(**args)
            else:
                del args["shared_events"], args["replay_transactions"]
                arm = run_periodic_symbolic_arm(**args)
        else:
            from .stage10a_s_phase_b import run_s_confirmation_arm, run_s_h5_arm
            if variant == "S-H5":
                arm = run_s_h5_arm(source_arm=source_arm, **args)
            elif variant == ("S-CF-D" if source_arm == "d_drift" else "S-CF-P"):
                arm = run_s_confirmation_arm(source_arm=source_arm, **args)
            else:
                raise ValueError("Unmatched diagnostic and source arm")
    return arm, arm_digest(arm)
