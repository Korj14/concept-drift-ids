"""Offline check in a separate verifier process. No file or model loading."""
import numpy as np

from concept_drift_ids.cd_control_plane import (
    PRIMARY_CURRENT_WINDOW, PRIMARY_REPLAY_ROWS, adapt_neural_checkpoint,
    row_ids_sha256, state_dict_sha256,
)
from tools.stage10.stage10a_phase_a_join import verify_update_policy


def verify_update(*, seed, parent, parent_record, child_record, tx, lookup):
    """Use the joined chain and a controller-owned mapping of released rows.

    Each update starts fresh Adam. The frozen function resets RNGs and thread
    count, so this verifier must run outside the experiment writer.
    """
    verify_update_policy(seed, tx)
    before = state_dict_sha256(parent)
    if (before != parent_record["child_state_sha256"]
            or before != child_record["parent_state_sha256"]
            or parent_record["checkpoint_file_sha256"] != tx["parent_checkpoint_sha256"]
            or child_record["event_id"] != f"drift-{tx['event_id']}"
            or child_record["child_state_sha256"] != tx["child_state_sha256"]
            or child_record["checkpoint_file_sha256"] != tx["child_checkpoint_sha256"]):
        raise ValueError("Update checkpoint mismatch")

    current, replay = tx["current_row_ids"], tx["replay_row_ids"]
    if (len(current) != PRIMARY_CURRENT_WINDOW or len(replay) != PRIMARY_REPLAY_ROWS
            or len(set(current).union(replay)) != len(current) + len(replay)
            or row_ids_sha256(current) != tx["current_row_ids_sha256"]
            or row_ids_sha256(replay) != tx["replay_row_ids_sha256"]):
        raise ValueError("Update row mismatch")

    def arrays(ids):
        data = [lookup[key] for key in ids]
        return np.stack([x for x, _ in data]), np.asarray([y for _, y in data])

    x, y = arrays(current)
    xr, yr = arrays(replay)
    result = adapt_neural_checkpoint(parent, X_current=x, y_current=y, X_replay=xr,
                                     y_replay=yr, seed=seed, event_id=tx["event_id"])
    if (state_dict_sha256(parent) != before or result.shuffle_seed != tx["shuffle_seed"]
            or result.state_sha256 != tx["child_state_sha256"]
            or result.epoch_losses != tuple(tx["epoch_losses"])):
        raise ValueError("Neural update replay diverged")
    return result.state_sha256
