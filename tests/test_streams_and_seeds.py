import hashlib
import json

import numpy as np
import pytest

from rulelayer import scenarios, seeds
from rulelayer.settings import DAYS, FURTHER, NEW_ATTACKS, SCENARIOS, design_for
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
    assert len(set(used)) == len(used) == 7 * 120 + 2 * 40 + 24 * 5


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


@pytest.mark.parametrize("name", ["SC1", "SC2", "SC3", "SC4", "SC6", "SC7", "EC1", "EC2", "SC6-wed14", "SC7-fri02", "SC4-new-slowloris", "SC7-new-botnet"])
def test_composition_of_the_constructed_scenarios(name):
    blocks = scenarios.composition(name)
    assert len(blocks) == 100 and all(sum(b.values()) == 2000 for b in blocks)
    assert all(sum(n for p, n in b.items() if not p.startswith("benign")) == 200 for b in blocks)
    before, after = blocks[:60], blocks[60:]
    assert all(b == before[0] for b in before)
    new = set(after[-1]) - set(before[0])
    assert len(new) == 1  # exactly one kind of traffic is new
    share = [b[next(iter(new))] for b in after]
    if name in ("SC3", "SC6", "SC6-wed14"):
        assert share == [15 * (2 * k - 1) if k <= 15 else 450 for k in range(1, 41)]
        assert sum(share[:15]) == 15 * 15**2
    else:
        assert set(share) == {450 if name in ("SC1", "EC1") else 50}


def test_a_version_keeps_every_row_but_those_of_the_new_attack():
    """The recipe itself, on made-up row numbers: same rows in the same places, 50 others per block after the change."""
    pools = scenarios.SOURCES["csecicids2018"]["pools"]
    offer = {p: np.arange(200_000) + i * 1_000_000 for i, p in enumerate(pools)}
    given = scenarios._deal("csecicids2018", offer)
    (rows, origin), _, _ = scenarios._fill("SC7", given["SC7"], pools)
    (other, kinds), _, _ = scenarios._fill("SC7-new-botnet", given["SC7"], pools)
    changed = rows != other
    assert changed.sum() == 2_000 and not changed[:120_000].any() and all(changed[120_000 + 2_000 * k :][:2_000].sum() == 50 for k in range(40))
    assert {pools[k] for k in origin[changed]} == {"ssh-2018"} and {pools[k] for k in kinds[changed]} == {"botnet-2018"}


def test_no_row_stands_in_two_streams_of_the_second_dataset():
    pools = scenarios.SOURCES["csecicids2018"]["pools"]
    offer = {p: np.arange(300_000) + i * 1_000_000 for i, p in enumerate(pools)}
    every = [scenarios._fill(name, o, pools)[0][0] for name, o in scenarios._deal("csecicids2018", offer).items()]
    assert len(every) == 18 and len(np.unique(np.concatenate(every))) == 18 * 200_000
    assert [scenarios.parts(x) for x in ("SC6", "SC6-wed14", "SC7-new-botnet")] == [("SC6", None, None), ("SC6", "wed14", None), ("SC7", None, "botnet")]
    assert not {d for d in DAYS.values()} & {"Thursday-22-02-2018", "Friday-23-02-2018"}  # the days of SC6 and SC7


def test_attack_rows_of_the_further_streams_are_the_next_rows():
    """Stream k takes the rows k n to (k + 1) n - 1 of the scenario's own share, day by day (11.7)."""
    pools = scenarios.SOURCES["csecicids2018"]["pools"]
    offer = {p: np.arange(300_000) + i * 1_000_000 for i, p in enumerate(pools)}
    given = scenarios._deal("csecicids2018", offer)
    # the two flooding attacks are shared: SC6 has the rows 0, 2, 4, ..., SC7 the rows 1, 3, 5, ... (11.6)
    share = {("SC6", "hulk-2018"): (0, 2, 10_000), ("SC6", "loic-http-2018"): (0, 2, 10_000), ("SC7", "hulk-2018"): (1, 2, 9_000),
             ("SC7", "loic-http-2018"): (1, 2, 9_000), ("SC7", "ssh-2018"): (0, 1, 2_000)}  # fmt: skip
    for name in ("SC6", "SC7"):
        for k, stream in enumerate((name, *FURTHER[name])):
            (rows, origin), _, _ = scenarios._fill(stream, given[stream], pools)
            attacks = {p for p in (pools[i] for i in np.unique(origin)) if not p.startswith("benign")}
            assert attacks == {p for s, p in share if s == name}
            for pool in attacks:
                first, step, n = share[name, pool]
                x = np.sort(rows[origin == pools.index(pool)] - pools.index(pool) * 1_000_000)
                assert np.array_equal(x, first + step * np.arange(k * n, (k + 1) * n)), (stream, pool)


def test_samples_of_sc5_and_days_of_2018_from_made_up_files(tmp_path, monkeypatch):
    """The builder on small made-up files, against the recipe of 11.5, 11.6 and 11.7 written a second time."""
    from collections import defaultdict
    import zipfile

    r = np.random.default_rng(0)
    # SC5: 5 flows per hour instead of 500
    monkeypatch.setattr(scenarios, "PER_HOUR", 5)
    monkeypatch.setattr(scenarios, "ZIP_APPRAISE", tmp_path / "made_up.zip")
    head = ("FLOW_ID,IPV4_SRC_ADDR,IPV4_DST_ADDR,IN_PKTS,IN_BYTES,OUT_PKTS,OUT_BYTES,FIRST_SWITCHED,LAST_SWITCHED,L4_SRC_PORT,L4_DST_PORT,"
            "TCP_FLAGS,PROTOCOL,PROTOCOL_MAP,TOTAL_FLOWS_EXP,L7_PROTO,L7_PROTO_NAME,ANOMALY_CATEGORY,ANOMALY")  # fmt: skip
    hours = [scenarios._hour(2, 4) + i for i in range(6)] + [scenarios._hour(2, 17) + i for i in range(6)] + [scenarios._hour(2, 22) + i for i in range(12)]
    rows = []
    for i, h in enumerate(hours):
        for _ in range(60 if i % 7 else 33):
            end, attack = h * 3600 + int(r.integers(3600)), r.random() < 0.25
            kind = ("recon" if i < 17 or r.random() < 0.5 else "ddos") if attack else "None"
            row = [f"a{r.integers(99)}", "b", *map(str, r.integers(1, 50, 4)), str(end - 5), str(end), str(r.integers(9999)), "80", str(r.integers(32)), str(r.choice([1, 6, 17, 50])), "X", "7", "1", "web", kind, str(int(attack))]
            rows += [row] + ([row[:13] + ["9"] + row[14:]] if r.random() < 0.3 else [])  # a repeat that differs in the counter only
    rows = [[str(i), *rows[j]] for i, j in enumerate(r.permutation(len(rows)))]
    with zipfile.ZipFile(scenarios.ZIP_APPRAISE, "w") as z:
        z.writestr("APPRAISE_NETFLOW.csv", head + "\n" + "\n".join(",".join(x) for x in rows) + "\n")
    built, places = scenarios.build_appraise()["streams"], defaultdict(dict)
    for line, x in enumerate(rows, 1):
        key = int.from_bytes(hashlib.blake2b(",".join(x[1:14] + x[15:17]).encode(), digest_size=8).digest(), "big")
        places[int(x[8]) // 3600].setdefault(key, (int(x[8]), line, x))
    seen, second = set(), scenarios._hour(2, 22)
    for s, name in enumerate(("SC5", *FURTHER["SC5"])):
        want = sorted((by[k] for by in places.values() for k in sorted(by)[5 * s : 5 * s + 5]), key=lambda v: v[:2])
        got = built[name]()
        assert [w[1] for w in want] == got["line"].tolist() and [int(w[2][18]) for w in want] == got["y"].tolist(), name
        assert not seen & {w[1] for w in want}
        seen |= {w[1] for w in want}
        if s == 0:
            known = {w[2][17] for w in want if w[2][18] == "1" and w[0] // 3600 < second}
            change = next(w[0] // 3600 for w in want if w[0] // 3600 >= second and w[2][18] == "1" and w[2][17] not in known)
        assert got["boundary"] == sum(second <= w[0] // 3600 < change for w in want)  # the hour of SC5's boundary, for every sample

    # 2018: even hashes to SC6, odd ones to SC7, for a day without a scenario
    monkeypatch.setattr(scenarios, "DAY_KEEP", 40)
    columns = "id,Dst Port,Protocol,Flow Duration,Total Length of Fwd Packet,Total Length of Bwd Packet,A,B,Label"
    days = ["Wednesday-14-02-2018", "Thursday-15-02-2018", "Thursday-22-02-2018", "Friday-23-02-2018"]
    labels = ["BENIGN"] * 8 + ["DoS Hulk", "DDoS-HOIC", "SSH-BruteForce", "DoS Hulk - Attempted", "Infiltration - NMAP Portscan", "Web Attack"]
    pools, everything = scenarios.SOURCES["csecicids2018"]["pools"], []
    for f, day in enumerate(days):
        flows = [[str(i), str(r.choice([443, 80, 22])), "6", str(r.integers(-1, 12)), str(r.integers(0, 4)), str(r.integers(0, 3)), str(r.integers(0, 6)),
                  str(r.choice(["1", "2", "3", "NaN"], p=[0.4, 0.3, 0.29, 0.01])), str(r.choice(labels))] for i in range(900)]  # fmt: skip
        (tmp_path / f"{day}.csv").write_text("\n".join([columns, *(",".join(x) for x in flows)]) + "\n")
        everything += [(f, line, x, ",".join(x[3:8])) for line, x in enumerate(flows, 1) if "Attempted" not in x[8] and x[7] != "NaN" and int(x[3]) >= 0]
        scenarios._scan(("csecicids2018", f, day, str(tmp_path / f"{day}.csv"), pools, str(tmp_path)))
    found = [scenarios._clean((i, 4, pools, str(tmp_path))) for i in range(4)]
    classes, ports, first = defaultdict(set), defaultdict(set), {}
    for x in everything:
        classes[x[3]].add(x[2][8] != "BENIGN"), first.setdefault(x[3], x)
        if x[2][8] == "BENIGN":
            ports[x[3]].add(x[2][1] == "443")
    want, short = defaultdict(list), {v: k for k, v in scenarios.DAYS.items()}
    attack = {"DoS Hulk": "hulk-2018", "DDoS-HOIC": "hoic-2018", "SSH-BruteForce": "ssh-2018", "Infiltration - NMAP Portscan": "portscan-2018"}
    for text, (f, line, x, _) in first.items():
        web, even = "https" if x[1] == "443" else "nohttps", int(hashlib.blake2b(text.encode(), digest_size=8).hexdigest(), 16) % 2 == 0
        if x[8] != "BENIGN":
            pool = attack.get(x[8]) if float(x[4]) else None
        else:
            pool = {2: f"benign-{web}-thu22", 3: "benign-all-fri23"}.get(f) or (f"benign-{web}-{short[days[f]]}" if even else f"benign-all-{short[days[f]]}")
        if pool and len(classes[text]) == 1 and not ("https" in pool and len(ports[text]) > 1):
            want[pool].append((hashlib.sha256(f"{pool}|{text}".encode()).hexdigest(), f, line))
    have, supply = defaultdict(list), defaultdict(int)
    for f, codes, ranks, lines, counts in found:
        for c, rank, line in zip(codes, ranks, lines):
            have[pools[c - 1]].append((int(rank), f, int(line)))
        for k, v in counts.items():
            supply[k] += v
    assert {"benign-https-wed14", "benign-all-thu15", "portscan-2018"} <= set(want)
    for pool, x in want.items():
        kept = sorted(x)[:40] if pool in scenarios.DAY_POOLS else sorted(x)
        assert [k[1:] for k in kept] == [k[1:] for k in sorted(have[pool])] and supply[pool] == len(x), pool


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
    for name in FURTHER["SC5"]:  # a few of the 1,151 hours hold too few flows for eight more samples
        more = m["appraise"]["scenarios"][name]
        assert more["features"] == 16 and all(0 <= sc5["rows"][p] - more["rows"][p] <= 1_500 for p in sc5["rows"])
        assert more["boundary"] == more["rows"]["pre"]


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
    assert set(recorded) == set(SCENARIOS) | {f"{s}-new-{a}" for s, attacks in NEW_ATTACKS.items() for a in attacks}
    assert len({s["stream_sha256"] for s in recorded.values()}) == len(recorded) == 9 + 24 + 9
    for name, s in recorded.items():
        shape = {"rows": FULL, "n_features": 68} | SHAPES.get(name[:3], {})
        few = 1_500 if name in FURTHER["SC5"] else 0  # see above
        assert all(0 <= shape["rows"][a] - s["rows"][b] <= few for a, b in (("train", "training"), ("dev", "development"), ("pre", "pre"), ("post", "post")))
        assert shape["n_features"] == s["features"] and s["boundary"] == s["rows"]["pre"]
    stream, truth = counterpart("SC5", 10)
    assert stream.x.shape == (44_350, 16) and truth.boundary == 9_000 and np.array_equal(stream.x, np.round(stream.x))
