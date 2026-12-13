"""Read-only Phase-B inputs. No private vault, original CSV or evaluator data."""
from hashlib import sha256

from .cd_control_plane import canonical_sha256
from .cd_evidence import records_sha256
from .frozen_preprocessing import load_frozen_preprocessing
from .cd_symbolic_runner import SharedSymbolicRow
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
