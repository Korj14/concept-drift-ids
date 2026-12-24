import hashlib
import json

import numpy as np
import pytest

from rulelayer import scenarios, seeds
from rulelayer.settings import SCENARIOS, design_for
from rulelayer.streams import Labels, NotReleased, Rows


def test_seed_recipe():
    digest = hashlib.sha256(b"v2:SC1:1000:update@45991").hexdigest()
    assert seeds.derive("SC1", 1000, "update", 45991) == int(digest[:16], 16)
    assert seeds.order_seed("SC3") == int(hashlib.sha256(b"v2:SC3:order").hexdigest()[:16], 16)
    assert seeds.seed32(0xFFFFFFFF00000000) == 0xFFFFFFFF


def test_only_listed_streams_exist():
    with pytest.raises(KeyError):
        seeds.derive("SC1", 1000, "something")
    with pytest.raises(ValueError):
        seeds.derive("SC1", 1000, "update")
    with pytest.raises(ValueError):
        seeds.derive("SC1", 1000, "init", 5)


def test_seed_blocks_do_not_overlap():
    used = [s for sc in SCENARIOS.values() for s in range(sc.first_seed, sc.first_seed + sc.seeds)]
    assert len(set(used)) == len(used) == 7 * 120 + 2 * 40


def test_labels_are_released_on_time():
    labels = Labels(np.arange(20), latency=5)
    assert [labels.matured(t) for t in (0, 4, 5, 10, 100)] == [0, 0, 1, 6, 20]
    assert labels.get(0, 6, 10).tolist() == [0, 1, 2, 3, 4, 5]
    with pytest.raises(NotReleased):
        labels.get(0, 7, 10)
    assert Labels(np.arange(20), latency=0).matured(3) == 4  # row 3 itself is known after its prediction


def test_rows_are_not_read_before_they_arrive():
    rows = Rows(np.arange(20))
    assert len(rows.get(0, 4, 3)) == 4
    with pytest.raises(NotReleased):
        rows.get(0, 5, 3)


@pytest.mark.parametrize("name", ["SC1", "SC2", "SC3", "SC4", "SC6", "SC7", "EC1", "EC2"])
def test_composition_of_the_constructed_scenarios(name):
    blocks = scenarios.composition(name)
    assert len(blocks) == 100 and all(sum(b.values()) == 2000 for b in blocks)
    assert all(sum(n for p, n in b.items() if not p.startswith("benign")) == 200 for b in blocks)
    before, after = blocks[:60], blocks[60:]
    assert all(b == before[0] for b in before)
    new = set(after[-1]) - set(before[0])
    assert len(new) == 1  # exactly one kind of traffic is new
    share = [b[next(iter(new))] for b in after]
    if name in ("SC3", "SC6"):
        assert share == [15 * (2 * k - 1) if k <= 15 else 450 for k in range(1, 41)]
        assert sum(share[:15]) == 15 * 15**2
    else:
        assert set(share) == {450 if name in ("SC1", "EC1") else 50}


def test_manifest_holds_the_counts_of_the_protocol():
    m = json.loads(scenarios.MANIFEST.read_text("utf-8"))
    s = m["cicids2017"]["supply_after_cleaning"]
    assert (s["benign-nohttps-monday"], s["benign-nohttps-tuesday"]) == (326_609, 287_981)
    assert (s["benign-https-monday"], s["benign-https-tuesday"]) == (131_514, 91_389)
    assert (s["benign-all-wednesday"], s["benign-all-thursday-friday-mornings"]) == (379_437, 298_243)
    assert (s["dos-hulk"], s["ddos"], s["ftp-patator"]) == (164_845, 128_011, 5_915)
    assert (s["goldeneye-answered"], s["goldeneye-unanswered"]) == (5_129, 2_585)
    left = s["left over"]
    assert (left["benign-nohttps-monday"], left["benign-https-monday"]) == (164_609, 113_514)
    assert (left["benign-all-wednesday"], left["ftp-patator"]) == (199_437, 3_915)
    for source in ("cicids2017", "cicids2017-corrected", "csecicids2018"):
        for name, sc in m[source]["scenarios"].items():
            assert sc["rows"] == {"training": 60_000, "development": 20_000, "pre": 40_000, "post": 80_000}, name
            assert sc["attacks"] == {"training": 6_000, "development": 2_000, "pre": 4_000, "post": 8_000}, name
            assert sc["features"] == 68 and sc["boundary"] == 40_000
    sc5 = m["appraise"]["scenarios"]["SC5"]
    assert sc5["rows"] == {"training": 75_500, "development": 56_500, "pre": 90_000, "post": 353_500}
    assert sc5["attacks"] == {"training": 4_239, "development": 5_137, "pre": 8_251, "post": 38_282}
    assert sc5["features"] == 16 and sc5["boundary"] == 90_000


def test_built_streams_have_the_recorded_hashes():
    """Only where the datasets are present; a clean checkout has none."""
    import json

    if not (scenarios.OUT / "SC1.npz").exists():
        pytest.skip("the scenario streams are not on this computer")
    m = json.loads(scenarios.MANIFEST.read_text("utf-8"))
    for source, names in (("cicids2017", ("SC1", "EC2")), ("appraise", ("SC5",))):
        for name in names:
            s, t = scenarios.load(name), scenarios.load_truth(name)
            total = {"attacks": sum(m[source]["scenarios"][name]["attacks"].values())}
            assert int(s.train_y.sum()) + int(s.dev_y.sum()) + int(s.y.sum()) == total["attacks"]
            assert (s.y == t.y).all() and not hasattr(s, "boundary")
            assert m[source]["scenarios"][name]["boundary"] == t.boundary


def test_sc5_has_its_own_cap():
    assert design_for("SC5").cap == 12 and design_for("SC4").cap == 4


def test_made_up_counterparts_have_the_shape_of_the_real_streams():
    """Rows of every part, features and boundary: the rehearsal must meet what the study will meet."""
    from rulelayer.synthetic import FULL, SHAPES, counterpart

    recorded = {n: s for source, m in json.loads(scenarios.MANIFEST.read_text("utf-8")).items() if "corrected" not in source for n, s in m["scenarios"].items()}
    assert set(recorded) == set(SCENARIOS)
    for name, s in recorded.items():
        shape = {"rows": FULL, "n_features": 68} | SHAPES.get(name, {})
        assert [shape["rows"][k] for k in ("train", "dev", "pre", "post")] == [s["rows"][k] for k in ("training", "development", "pre", "post")]
        assert shape["n_features"] == s["features"] and s["boundary"] == s["rows"]["pre"]
    stream, truth = counterpart("SC5", 10)
    assert stream.x.shape == (44_350, 16) and truth.boundary == 9_000 and np.array_equal(stream.x, np.round(stream.x))
