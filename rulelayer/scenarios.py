"""Builds the scenario streams from the raw files (protocol 10.1, 11.1, 11.2, 11.5 to 11.8).

Reading, cleaning, counting, building and hashing only: nothing here trains, scores or makes a rule.

    python -m rulelayer.scenarios <source> [--check]

<source> is cicids2017 (SC1-SC4, EC1, EC2), cicids2017-corrected (SC1-SC4 again), csecicids2018
(SC6, SC7) or appraise (SC5). Further streams of SC5, SC6 and SC7 (SC6-wed14, ...) and the versions
of SC4 and SC7 with another new attack (SC7-new-botnet, ...) are built with them. The streams go to
data/streams/, which Git ignores. Their hashes and
counts go to manifest.json beside this file. With --check nothing is written; the streams are built
again and compared with the manifest.
"""
import argparse
import hashlib
import heapq
import io
import json
import os
import sys
import tempfile
import zipfile
from array import array
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from datetime import datetime, timezone
from functools import partial
from pathlib import Path

import numpy as np

from .seeds import generator, order_seed
from .settings import DAYS, NEW_ATTACKS, SAMPLES
from .store import hash_arrays, sha256_file

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "data" / "raw"
OUT = ROOT / "data" / "streams"
MANIFEST = Path(__file__).with_name("manifest.json")

BLOCK = 2_000
TRAIN_BLOCKS, DEV_BLOCKS, PRE_BLOCKS, POST_BLOCKS = 30, 10, 20, 40
BOUNDARY = PRE_BLOCKS * BLOCK
FULL_PAGE = 11_632  # bytes returned by a fully answered GoldenEye request (11.2)
MORNING_ENDS = "16:00"  # UTC, corrected 2017 files (decision log, 23 December 2026)

# ------------------------------------------------------------------ sources
_2017 = [
    "Monday-WorkingHours",
    "Tuesday-WorkingHours",
    "Wednesday-workingHours",
    "Thursday-WorkingHours-Morning-WebAttacks",
    "Thursday-WorkingHours-Afternoon-Infilteration",
    "Friday-WorkingHours-Morning",
    "Friday-WorkingHours-Afternoon-PortScan",
    "Friday-WorkingHours-Afternoon-DDos",
]
_2018 = [
    "Wednesday-14-02-2018",
    "Thursday-15-02-2018",
    "Friday-16-02-2018",
    "Tuesday-20-02-2018",
    "Wednesday-21-02-2018",
    "Thursday-22-02-2018",
    "Friday-23-02-2018",
    "Wednesday-28-02-2018",
    "Thursday-01-03-2018",
    "Friday-02-03-2018",
]
ZIP_2018 = RAW / "csecicids2018_improved" / "CSECICIDS2018_improved.zip"
ZIP_APPRAISE = RAW / "appraise" / "a.zip"

# order of the pools within a block (11.1, 11.6)
POOLS_2017 = (
    "benign-nohttps-monday",
    "benign-nohttps-tuesday",
    "benign-https-monday",
    "benign-https-tuesday",
    "benign-all-wednesday",
    "benign-all-thursday-friday-mornings",
    "dos-hulk",
    "ddos",
    "goldeneye-answered",
    "goldeneye-unanswered",
    "ftp-patator",
)
POOLS_2018 = (
    "benign-nohttps-thu22",
    "benign-https-thu22",
    "benign-all-fri23",
    "hulk-2018",
    "loic-http-2018",
    "ssh-2018",
)
ATTACK_POOLS_2017 = {"DoS Hulk": "dos-hulk", "DDoS": "ddos", "FTP-Patator": "ftp-patator"}
ATTACK_POOLS_2018 = {"DoS Hulk": "hulk-2018", "DDoS-LOIC-HTTP": "loic-http-2018", "SSH-BruteForce": "ssh-2018"}
# Added in version 1.4, after the pools above, whose order and rows stay as they are. In the days that
# SC6 and SC7 do not use, a benign row goes to the streams like SC6 if its hash is even, else to those
# like SC7.
NEW_POOLS_2017 = {"SSH-Patator": "ssh-patator", "DoS slowloris": "slowloris", "DoS Slowhttptest": "slowhttptest"}
NEW_POOLS_2018 = {
    "DoS GoldenEye": "goldeneye-2018", "DoS Slowloris": "slowloris-2018", "DDoS-HOIC": "hoic-2018", "DDoS-LOIC-UDP": "loic-udp-2018",
    "Botnet Ares": "botnet-2018", "Infiltration - NMAP Portscan": "portscan-2018",
}  # fmt: skip
DAY_POOLS = tuple(f"benign-{kind}-{day}" for day in DAYS for kind in ("nohttps", "https", "all"))
DAY_OF = {file: day for day, file in DAYS.items()}
DAY_KEEP = 200_000  # of these large pools, the rows with the smallest hashes are enough

SOURCES = {
    "cicids2017": dict(
        files=[(d, str(RAW / "cicids2017" / f"{d}.pcap_ISCX.csv")) for d in _2017],
        hashed=[RAW / "cicids2017" / f"{d}.pcap_ISCX.csv" for d in _2017],
        pools=POOLS_2017 + tuple(NEW_POOLS_2017.values()),
    ),
    "cicids2017-corrected": dict(
        files=[
            (d, str(RAW / "cicids2017_improved" / "csv" / f"{d}.csv"))
            for d in ("monday", "tuesday", "wednesday", "thursday", "friday")
        ],
        hashed=[RAW / "cicids2017_improved" / "CICIDS2017_improved.zip"],
        pools=POOLS_2017,
    ),
    "csecicids2018": dict(
        files=[(d, f"{ZIP_2018}!{d}.csv") for d in _2018],
        hashed=[ZIP_2018],
        pools=POOLS_2018 + tuple(NEW_POOLS_2018.values()) + DAY_POOLS,
    ),
}

# columns that are not feature values (11.1: the port; 11.6 and 11.5: what the original files lack)
NOT_VALUES = {
    "id", "Flow ID", "Src IP", "Src Port", "Dst IP", "Dst Port", "Destination Port", "Protocol", "Timestamp",
    "Label", "Attempted Category", "ICMP Code", "ICMP Type", "Total TCP Flow Time", "Fwd RST Flags", "Bwd RST Flags",
}  # fmt: skip
# columns that are compared but not used by the detector (5.1)
NOT_FEATURES = {
    "Bwd PSH Flags", "Bwd URG Flags",
    "Fwd Avg Bytes/Bulk", "Fwd Avg Packets/Bulk", "Fwd Avg Bulk Rate",
    "Bwd Avg Bytes/Bulk", "Bwd Avg Packets/Bulk", "Bwd Avg Bulk Rate",
    "Fwd Bytes/Bulk Avg", "Fwd Packet/Bulk Avg", "Fwd Bulk Rate Avg",
    "Bwd Bytes/Bulk Avg", "Bwd Packet/Bulk Avg", "Bwd Bulk Rate Avg",
}  # fmt: skip


def _open(path: str):
    if "!" in path:
        archive, member = path.split("!")
        raw = zipfile.ZipFile(archive).open(member)
        return io.TextIOWrapper(io.BufferedReader(raw, 1 << 20), encoding="latin1", newline="")
    return open(path, encoding="latin1", newline="", buffering=1 << 20)


class _Columns:
    """Where the values, features and helper columns of one file are."""

    def __init__(self, header: str):
        names = [n.strip() for n in header.rstrip("\r\n").split(",")]
        self.names = names
        self.values = [i for i, n in enumerate(names) if n not in NOT_VALUES]
        seen, self.features = set(), []
        for i in self.values:  # a second copy of a name is dropped (Fwd Header Length)
            if names[i] not in NOT_FEATURES and names[i] not in seen:
                self.features.append(i)
            seen.add(names[i])
        # runs of neighbouring value columns, so that a row can be cut by slices
        self.runs, start = [], self.values[0]
        for a, b in zip(self.values, self.values[1:] + [None]):
            if b != a + 1:
                self.runs.append(slice(start, a + 1))
                start = b
        find = lambda *options: next(names.index(o) for o in options if o in names)
        self.port = find("Destination Port", "Dst Port")
        self.label = find("Label")
        self.duration = find("Flow Duration")
        self.sent = find("Total Length of Fwd Packets", "Total Length of Fwd Packet")
        self.returned = find("Total Length of Bwd Packets", "Total Length of Bwd Packet")
        self.time = names.index("Timestamp") if "Timestamp" in names else None

    def text(self, row) -> str:
        if len(self.runs) == 1:
            return ",".join(row[self.runs[0]])
        return ",".join([v for run in self.runs for v in row[run]])


def _pool_of(source: str, day: str, label: str, https: bool, row, col, even: bool = False) -> str | None:
    """The pool a clean row belongs to, or None. The checks across files come later."""
    if label == "BENIGN":
        if source == "csecicids2018":
            if day.startswith("Thursday-22"):
                return "benign-https-thu22" if https else "benign-nohttps-thu22"
            if day.startswith("Friday-23"):
                return "benign-all-fri23"
            return f"benign-{('https' if https else 'nohttps') if even else 'all'}-{DAY_OF[day]}"
        name = day.lower()
        for d in ("monday", "tuesday"):
            if name.startswith(d):
                return f"benign-https-{d}" if https else f"benign-nohttps-{d}"
        if name.startswith("wednesday"):
            return "benign-all-wednesday"
        if source == "cicids2017":
            morning = "morning" in name
        else:
            morning = row[col.time][11:16] < MORNING_ENDS
        return "benign-all-thursday-friday-mornings" if morning else None
    if float(row[col.sent]) == 0:  # no attacker payload (11.1, step 3)
        return None
    if source == "csecicids2018":
        return ATTACK_POOLS_2018.get(label) or NEW_POOLS_2018.get(label)
    if label == "DoS GoldenEye":
        return "goldeneye-answered" if float(row[col.returned]) >= FULL_PAGE else "goldeneye-unanswered"
    return ATTACK_POOLS_2017.get(label) or (NEW_POOLS_2017.get(label) if source == "cicids2017" else None)


# ------------------------------------------------------------------ first pass: keys and ranks of every row
def _scan(job):
    """Per file: unique rows with what is known about them, saved sorted by key."""
    source, index, day, path, pools, folder = job
    pool_code = {p: i + 1 for i, p in enumerate(pools)}
    keys, flags, codes, ranks, lines = array("Q"), array("B"), array("B"), array("Q"), array("L")
    counts = Counter()
    with _open(path) as f:
        col = _Columns(f.readline())
        for line, raw in enumerate(f, 1):
            row = raw.rstrip("\r\n").split(",")
            counts["rows"] += 1
            label = row[col.label]
            if "ttempted" in label:
                counts["attempted"] += 1
                continue
            text = col.text(row)
            if "n" in text or "N" in text or row[col.duration].startswith("-"):
                counts["invalid"] += 1
                continue
            https = row[col.port] == "443"
            key = int.from_bytes(hashlib.blake2b(text.encode(), digest_size=8).digest(), "big")
            pool = _pool_of(source, day, label, https, row, col, key % 2 == 0)
            keys.append(key)
            # bit 1 benign, bit 2 attack, bit 4 benign on port 443, bit 8 benign on another port
            flags.append((1 | (4 if https else 8)) if label == "BENIGN" else 2)
            codes.append(pool_code.get(pool, 0))
            ranks.append(
                int.from_bytes(hashlib.sha256(f"{pool}|{text}".encode()).digest()[:8], "big") if pool else 0
            )
            lines.append(line)
    keys = np.frombuffer(keys, np.uint64)
    order = np.argsort(keys, kind="stable")
    keys = keys[order]
    start = np.flatnonzero(np.r_[True, keys[1:] != keys[:-1]])
    first = order[start]  # the first of identical rows
    base = os.path.join(folder, str(index))
    np.save(base + "-key.npy", keys[start])
    np.save(base + "-flag.npy", np.bitwise_or.reduceat(np.frombuffer(flags, np.uint8)[order], start))
    np.save(base + "-code.npy", np.frombuffer(codes, np.uint8)[first])
    np.save(base + "-rank.npy", np.frombuffer(ranks, np.uint64)[first])
    np.save(base + "-line.npy", np.frombuffer(lines, np.dtype("L"))[first].astype(np.uint32))
    return index, dict(counts), [col.names[i] for i in col.features], len(col.values)


def _load(folder, index, what):
    return np.load(os.path.join(folder, f"{index}-{what}.npy"), mmap_mode="r")


def _lookup(sorted_keys, keys):
    """Positions of `keys` in `sorted_keys`, and whether each is there."""
    at = np.searchsorted(sorted_keys, keys)
    at[at == len(sorted_keys)] = 0
    return at, sorted_keys[at] == keys


def _clean(job):
    """Rows of one file that survive the checks across all files: pool code, rank and line, and how
    many there are of each pool."""
    index, n_files, pools, folder = job
    code = np.array(_load(folder, index, "code"))
    mine = np.flatnonzero(code)
    code = code[mine]
    keys = np.array(_load(folder, index, "key"))[mine]
    flag = np.array(_load(folder, index, "flag"))[mine]
    keep = np.ones(len(keys), bool)
    for other in range(n_files):
        if other == index or not len(keys):
            continue
        at, there = _lookup(np.array(_load(folder, other, "key")), keys)
        flag = flag | np.where(there, np.array(_load(folder, other, "flag"))[at], 0).astype(np.uint8)
        if other < index:  # an earlier file holds the first copy
            keep &= ~there
    keep &= (flag & 3) != 3  # under both labels
    split = np.array([False] + ["https" in p for p in pools])[code]
    keep &= ~(split & ((flag & 12) == 12))  # with and without port 443
    rank = np.array(_load(folder, index, "rank"))[mine][keep]
    line = np.array(_load(folder, index, "line"))[mine][keep]
    code = code[keep]
    supply = {p: int(n) for p, n in zip(("",) + tuple(pools), np.bincount(code, minlength=len(pools) + 1)) if n}
    few = np.ones(len(code), bool)
    for i, p in enumerate(pools, 1):  # each of these pools lies in one file
        if p in DAY_POOLS and supply.get(p, 0) > DAY_KEEP:
            here = np.flatnonzero(code == i)
            few[here[np.argpartition(rank[here], DAY_KEEP)[DAY_KEEP:]]] = False
    return index, code[few], rank[few], line[few], supply


# ------------------------------------------------------------------ what each block holds
def parts(name: str) -> tuple:
    """SC6-wed14: ("SC6", "wed14", None). SC7-new-botnet: ("SC7", None, "botnet"). SC6: ("SC6", None, None)."""
    design, _, rest = name.partition("-")
    return (design, None, rest[4:]) if rest.startswith("new-") else (design, rest or None, None)


def composition(name: str) -> list:
    """Per block of 2,000 rows, in the order training, development, stream: {pool: rows}."""
    name, day, other = parts(name)
    before, after, ramp = {
        "SC1": (dict(b="benign-nohttps-monday"), "https-now", "benign-https-monday"),
        "SC2": (dict(b="benign-all-wednesday"), "goldeneye", None),
        "SC3": (dict(b="benign-nohttps-tuesday"), "https-ramp", "benign-https-tuesday"),
        "SC4": (dict(b="benign-all-thursday-friday-mornings"), "new-family", "ftp-patator"),
        "EC1": (dict(b="benign-nohttps-monday"), "https-now", "benign-https-monday"),
        "EC2": (dict(b="benign-all-wednesday"), "new-family", "ftp-patator"),
        "SC6": (dict(b="benign-nohttps-thu22"), "https-ramp", "benign-https-thu22"),
        "SC7": (dict(b="benign-all-fri23"), "new-family", "ssh-2018"),
    }[name]
    benign, new = before["b"], ramp
    if day:  # the same design with the benign traffic of another day (11.7)
        benign, new = benign.replace("thu22", day).replace("fri23", day), new.replace("thu22", day)
    if other:  # another attack in the place of the new one (11.8)
        new = other + ("-2018" if name == "SC7" else "")
    flood = ("hulk-2018", "loic-http-2018") if name in ("SC6", "SC7") else ("dos-hulk", "ddos")
    old = {benign: 1_800, flood[0]: 100, flood[1]: 100}
    if after == "goldeneye":
        old = {benign: 1_800, flood[0]: 75, flood[1]: 75, "goldeneye-answered": 50}
    blocks = [dict(old) for _ in range(TRAIN_BLOCKS + DEV_BLOCKS + PRE_BLOCKS)]
    for k in range(1, POST_BLOCKS + 1):
        if after == "goldeneye":
            block = {benign: 1_800, flood[0]: 75, flood[1]: 75, "goldeneye-unanswered": 50}
        elif after == "new-family":
            block = {benign: 1_800, flood[0]: 75, flood[1]: 75, new: 50}
        else:
            https = 450 if after == "https-now" or k > 15 else 15 * (2 * k - 1)
            block = {benign: 1_800 - https, new: https, flood[0]: 100, flood[1]: 100}
        blocks.append(block)
    assert all(sum(b.values()) == BLOCK for b in blocks)
    return blocks


def _deal(source: str, pools: dict) -> dict:
    """Which sorted rows of each pool every scenario may take, in order (11.1, 11.6, 11.7, 10.1)."""
    if source == "csecicids2018":
        shared = {p: {"SC6": pools[p][0::2], "SC7": pools[p][1::2]} for p in ("hulk-2018", "loic-http-2018")}
        out = {s: {p: shared[p][s] if p in shared else r for p, r in pools.items()} for s in ("SC6", "SC7")}
        for s in ("SC6", "SC7"):  # a further stream takes the attack rows that come next in the scenario's own share
            need = Counter()
            for b in composition(s):
                need.update({p: n for p, n in b.items() if not p.startswith("benign")})
            for k, day in enumerate(DAYS, 1):
                out[f"{s}-{day}"] = out[s] | {p: out[s][p][k * n :] for p, n in need.items()}
        return out
    shared = {p: {f"SC{1 + k}": pools[p][k::4] for k in range(4)} for p in ("dos-hulk", "ddos")}
    return {
        s: {p: shared[p][s] if p in shared else r for p, r in pools.items()} for s in ("SC1", "SC2", "SC3", "SC4")
    }


def _fill(name: str, offer: dict, order_of_pools) -> tuple:
    """Rows of one scenario in their final order, and how many rows it took from each pool."""
    blocks, taken = composition(name), Counter()
    design, _, other = parts(name)  # with another new attack, every other row keeps its place
    rng = generator(order_seed(design if other else name))
    rows, origin = [], []
    need = Counter()
    for b in blocks:
        need.update(b)
    short = {p: (len(offer[p]), n) for p, n in need.items() if len(offer[p]) < n}
    if short:
        return None, need, short
    for block in blocks:
        listed, kinds = [], []
        for p in sorted(block, key=lambda p: (p.startswith("benign"), order_of_pools.index(p))):
            n = block[p]  # attack rows first, then benign rows, each by pool in the given order
            listed.append(offer[p][taken[p] : taken[p] + n])
            kinds += [order_of_pools.index(p)] * n
            taken[p] += n
        perm = rng.permutation(BLOCK)
        rows.append(np.concatenate(listed)[perm])
        origin.append(np.array(kinds, np.uint8)[perm])
    return (np.concatenate(rows), np.concatenate(origin)), taken, {}


# ------------------------------------------------------------------ second pass: the values of chosen rows
def _fetch(job):
    index, path, wanted = job  # wanted: sorted line numbers
    out = np.empty((len(wanted), 0))
    with _open(path) as f:
        col = _Columns(f.readline())
        out = np.empty((len(wanted), len(col.features)))
        labels, k = [], 0
        for line, raw in enumerate(f, 1):
            if line == wanted[k]:
                row = raw.rstrip("\r\n").split(",")
                out[k] = [float(row[i]) for i in col.features]
                labels.append(row[col.label] != "BENIGN")
                k += 1
                if k == len(wanted):
                    break
    assert k == len(wanted)
    return index, out, np.array(labels, np.uint8)


def _workers(jobs):
    return min(len(jobs), 4)  # memory: a 2018 file has up to 7.4 million rows


def build_cic(source: str) -> dict:
    """All streams of one CIC source, supply counts and file facts. Every stream is a function that puts
    it together, because all of them at once would need several gigabytes."""
    spec = SOURCES[source]
    files, pools = spec["files"], spec["pools"]
    with tempfile.TemporaryDirectory(dir=ROOT / "data") as folder, ProcessPoolExecutor(_workers(files)) as ex:
        scan = sorted(ex.map(_scan, [(source, i, d, p, pools, folder) for i, (d, p) in enumerate(files)]))
        features = scan[0][2]
        assert all(s[2] == features for s in scan), "files differ in their columns"
        clean = sorted(ex.map(_clean, [(i, len(files), pools, folder) for i in range(len(files))]), key=lambda c: c[0])
        supply = Counter()
        for c in clean:
            supply.update(c[4])
        supply = {p: supply[p] for p in pools}
        where = np.concatenate([np.full(len(c[1]), c[0], np.int64) for c in clean])
        code = np.concatenate([c[1] for c in clean])
        rank = np.concatenate([c[2] for c in clean])
        line = np.concatenate([c[3] for c in clean]).astype(np.int64)
        row_id = where << 32 | line
        sorted_pools = {}
        for i, p in enumerate(pools, 1):
            m = np.flatnonzero(code == i)
            o = np.argsort(rank[m], kind="stable")
            assert (np.diff(np.sort(rank[m])) != 0).all(), "two rows of a pool share 64 bits of their hash"
            sorted_pools[p] = row_id[m][o]

        built, short, used = {}, {}, {p: [] for p in pools}
        for name, offer in _deal(source, sorted_pools).items():
            result, taken, missing = _fill(name, offer, pools)
            if missing:
                short[name] = missing
                continue
            built[name] = result
            for p, n in taken.items():
                used[p].append(offer[p][:n])
        if source == "cicids2017":  # the early check takes from what SC1-SC4 leave (10.1)
            left = {p: r[~np.isin(r, np.concatenate(used[p] or [r[:0]]))] for p, r in sorted_pools.items()}
            supply["left over"] = {p: int(len(r)) for p, r in left.items()}
            for k, name in enumerate(("EC1", "EC2")):
                offer = {p: r[k::2] if p in ("dos-hulk", "ddos") else r for p, r in left.items()}
                built[name], _, missing = _fill(name, offer, pools)
                assert not missing, missing

        everything = np.concatenate([r for r, _ in built.values()])
        assert len(np.unique(everything)) == len(everything), "a row is used twice"
        for s, others in NEW_ATTACKS.items():  # the same stream with other rows in the places of the new attack
            for other in others if s in built and source != "cicids2017-corrected" else ():
                name = f"{s}-new-{other}"
                result, _, missing = _fill(name, _deal(source, sorted_pools)[s], pools)
                if missing:
                    short[name] = missing
                    continue
                built[name], at = result, result[0] != built[s][0]
                assert at.sum() == 50 * POST_BLOCKS and len(np.unique(result[1][at])) == 1 and not np.isin(result[0][at], everything).any()
        everything = np.unique(np.concatenate([r for r, _ in built.values()]))
        ids = everything  # sorted by file, then by line
        values, labels = np.empty((len(ids), len(features))), np.empty(len(ids), np.uint8)
        jobs = [(i, path, ids[ids >> 32 == i] & 0xFFFFFFFF) for i, (_, path) in enumerate(files)]
        for i, x, y in ex.map(_fetch, [j for j in jobs if len(j[2])]):
            start = np.searchsorted(ids, i << 32)
            values[start : start + len(x)], labels[start : start + len(x)] = x, y

    def stream(name):
        rows, origin = built[name]
        at = np.searchsorted(ids, rows)
        assert (ids[at] == rows).all()
        attack = np.array([not p.startswith("benign") for p in pools])[origin]
        assert (attack == labels[at]).all(), "label and pool disagree"
        return dict(
            x=values[at], y=labels[at], origin=origin, file=(rows >> 32).astype(np.uint8), line=(rows & 0xFFFFFFFF),
            cuts=(TRAIN_BLOCKS * BLOCK, (TRAIN_BLOCKS + DEV_BLOCKS) * BLOCK), boundary=BOUNDARY,
            features=features, kinds=list(pools), files=[d for d, _ in files],
        )  # fmt: skip

    streams = {name: partial(stream, name) for name in built}
    facts = {files[s[0]][0]: s[1] for s in scan}
    return dict(streams=streams, supply=supply, short=short, files=facts, value_columns=scan[0][3])


# ------------------------------------------------------------------ SC5 (11.5)
APPRAISE_FEATURES = (
    "Packets in", "Packets out", "Bytes in", "Bytes out", "Duration", "Mean bytes per packet in",
    "Mean bytes per packet out", "FIN", "SYN", "RST", "PSH", "ACK", "TCP", "UDP", "ICMP", "Other protocol",
)  # fmt: skip
PER_HOUR = 500


def _hour(*date) -> int:
    return int(datetime(2023, *date, tzinfo=timezone.utc).timestamp()) // 3600


def _appraise_values(r) -> list:
    pi, bi, po, bo, start, end, flags, proto = (int(r[i]) for i in (3, 4, 5, 6, 7, 8, 11, 12))
    return [
        pi, po, bi, bo, end - start, bi / pi if pi else 0.0, bo / po if po else 0.0,
        *(float(bool(flags & b)) for b in (1, 2, 4, 8, 16)),
        float(proto == 6), float(proto == 17), float(proto == 1), float(proto not in (1, 6, 17)),
    ]  # fmt: skip


def build_appraise() -> dict:
    """SC5 and its further streams. SC5 holds the 500 records of every hour with the smallest hashes,
    SC5-s1 those that come next, and so on. The boundary of all of them is the hour of SC5's."""
    each = PER_HOUR * (1 + len(SAMPLES))
    header = (
        "FLOW_ID,IPV4_SRC_ADDR,IPV4_DST_ADDR,IN_PKTS,IN_BYTES,OUT_PKTS,OUT_BYTES,FIRST_SWITCHED,LAST_SWITCHED,"
        "L4_SRC_PORT,L4_DST_PORT,TCP_FLAGS,PROTOCOL,PROTOCOL_MAP,TOTAL_FLOWS_EXP,L7_PROTO,L7_PROTO_NAME,"
        "ANOMALY_CATEGORY,ANOMALY"
    )
    spans = [_hour(2, 4), _hour(2, 11), _hour(2, 17), _hour(2, 22), _hour(4, 4)]
    in_use = lambda h: spans[0] <= h < spans[1] or spans[2] <= h < spans[4]
    hours, n = {}, 0  # {hour: ({hash: (end, line, label, attack, values)}, heap of the hashes kept)}
    with zipfile.ZipFile(ZIP_APPRAISE).open("APPRAISE_NETFLOW.csv") as raw:
        f = io.TextIOWrapper(io.BufferedReader(raw, 1 << 20), encoding="utf-8", newline="")
        assert f.readline().rstrip("\r\n") == header
        for n, text in enumerate(f, 1):
            r = text.rstrip("\r\n").split(",")
            hour = int(r[8]) // 3600
            if not in_use(hour):
                continue
            digest = hashlib.blake2b(",".join(r[1:14] + r[15:17]).encode(), digest_size=8).digest()
            key = int.from_bytes(digest, "big")
            if hour not in hours:
                hours[hour] = ({}, [])
            kept, heap = hours[hour]  # the records with the smallest hashes, each content once
            if key in kept:
                continue
            if len(heap) < each:
                heapq.heappush(heap, -key)
            elif key < -heap[0]:
                del kept[-heapq.heapreplace(heap, -key)]
            else:
                continue
            kept[key] = (int(r[8]), n, sys.intern(r[17]) if r[18] == "1" else "", array("d", _appraise_values(r)))
    drawn = {}  # rows of every sample, by the place of their hash within the hour
    for kept, _ in hours.values():
        for place, key in enumerate(sorted(kept)):
            drawn.setdefault(place // PER_HOUR, []).append(kept[key])
    hours.clear()
    streams, change = {}, None
    ready = lambda s: lambda: s
    for k in range(1 + len(SAMPLES)):
        rows = sorted(drawn.pop(k), key=lambda v: v[:2])
        ends = np.array([v[0] // 3600 for v in rows])
        names = sorted({v[2] for v in rows if v[2]})
        origin = np.array([1 + names.index(v[2]) if v[2] else 0 for v in rows], np.uint8)
        cuts = (int((ends < spans[1]).sum()), int((ends < spans[3]).sum()))
        stream_hours, seen = ends[cuts[1] :], origin[cuts[1] :]
        if change is None:  # SC5 itself: the first hour with an attack type that was not seen before
            known = {t for t in origin[: cuts[1]] if t}
            change = stream_hours[next(i for i, t in enumerate(seen) if t and t not in known)]
        streams[f"SC5-{SAMPLES[k - 1]}" if k else "SC5"] = ready(dict(
            x=np.array([v[3] for v in rows], np.float64), y=(origin > 0).astype(np.uint8), origin=origin,
            file=np.zeros(len(rows), np.uint8), line=np.array([v[1] for v in rows], np.int64),
            cuts=cuts, boundary=int(np.searchsorted(stream_hours, change)), features=list(APPRAISE_FEATURES),
            kinds=["benign"] + names, files=["APPRAISE_NETFLOW"],
        ))  # fmt: skip
    return dict(streams=streams, supply={}, short={}, files={"APPRAISE_NETFLOW": {"rows": n}}, value_columns=15)


# ------------------------------------------------------------------ results
def describe(name: str, s: dict) -> dict:
    """What the manifest records about one stream."""
    a, b = s["cuts"]
    n, edge = len(s["y"]), b + s["boundary"]
    parts = {"training": (0, a), "development": (a, b), "pre": (b, edge), "post": (edge, n)}
    listing = hashlib.sha256()
    for part, (lo, hi) in {"training": (0, a), "development": (a, b), "stream": (b, n)}.items():
        for f, line in zip(s["file"][lo:hi], s["line"][lo:hi]):
            listing.update(f"{part},{s['files'][f]},{line}\n".encode())
    kinds = np.array(s["kinds"])
    return {
        "rows": {p: hi - lo for p, (lo, hi) in parts.items()},
        "attacks": {p: int(s["y"][lo:hi].sum()) for p, (lo, hi) in parts.items()},
        "kinds": {
            p: {str(kinds[k]): int(c) for k, c in sorted(Counter(s["origin"][lo:hi].tolist()).items())}
            for p, (lo, hi) in parts.items()
        },
        "features": len(s["features"]),
        "boundary": s["boundary"],
        "source_rows_sha256": listing.hexdigest(),
        "content_sha256": hash_arrays(np.array(s["features"]), s["x"], s["y"], np.array(s["cuts"]), s["origin"]),
        "stream_sha256": hash_arrays(  # the same as Stream.fingerprint: what a run reads
            np.array(s["features"]), s["x"][:a], s["y"][:a], s["x"][a:b], s["y"][a:b], s["x"][b:], s["y"][b:]
        ),
    }


def path_of(name: str, version: str = "") -> Path:
    """`version` is "corrected", "new-<attack>" or nothing."""
    return OUT / (f"{name}-{version}" if version else name)


def save(name: str, s: dict, version: str = ""):
    """The stream without its boundary, and beside it a file for the evaluator only."""
    OUT.mkdir(parents=True, exist_ok=True)
    a, b = s["cuts"]
    base = path_of(name, version)
    np.savez_compressed(
        f"{base}.npz", features=np.array(s["features"]),
        train_x=s["x"][:a], train_y=s["y"][:a], dev_x=s["x"][a:b], dev_y=s["y"][a:b], x=s["x"][b:], y=s["y"][b:],
    )  # fmt: skip
    np.savez_compressed(
        f"{base}.truth.npz", boundary=s["boundary"], y=s["y"][b:], pool=s["origin"][b:], kinds=np.array(s["kinds"]),
        source_file=s["file"], source_line=s["line"], files=np.array(s["files"]),
    )  # fmt: skip


def load(name: str, version: str = ""):
    from .streams import Stream

    with np.load(f"{path_of(name, version)}.npz") as z:
        return Stream(
            scenario=name, features=tuple(str(f) for f in z["features"]),
            train_x=z["train_x"], train_y=z["train_y"], dev_x=z["dev_x"], dev_y=z["dev_y"], x=z["x"], y=z["y"],
        )  # fmt: skip


def recorded(name: str, version: str = "") -> dict:
    """What the manifest says of a stream; `stream_sha256` is what `Stream.fingerprint` must give."""
    corrected = version == "corrected"
    name = name if corrected else path_of(name, version).name
    for source, entry in json.loads(MANIFEST.read_text("utf-8")).items():
        if (source == "cicids2017-corrected") == corrected and name in entry["scenarios"]:
            return entry["scenarios"][name]
    raise KeyError(name)


def load_truth(name: str, version: str = ""):
    from .streams import Truth

    with np.load(f"{path_of(name, version)}.truth.npz") as z:
        return Truth(boundary=int(z["boundary"]), y=z["y"], pool=z["kinds"][z["pool"]])


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("source", choices=[*SOURCES, "appraise"])
    ap.add_argument("--check", action="store_true", help="build again and compare with the manifest")
    a = ap.parse_args(argv)
    version = "corrected" if a.source == "cicids2017-corrected" else ""
    hashed = [ZIP_APPRAISE] if a.source == "appraise" else SOURCES[a.source]["hashed"]
    built = build_appraise() if a.source == "appraise" else build_cic(a.source)
    described = {}
    for n, make in built["streams"].items():
        s = make()
        described[n] = describe(n, s)
        if not a.check:
            save(n, s, version)
    entry = {
        "raw_files_sha256": {p.name: sha256_file(p) for p in hashed},
        "files": built["files"],
        "value_columns": built["value_columns"],
        "supply_after_cleaning": built["supply"],
        "too_small": built["short"],
        "scenarios": described,
    }
    entry = json.loads(json.dumps(entry))
    manifest = json.loads(MANIFEST.read_text("utf-8")) if MANIFEST.exists() else {}
    if a.check:
        same = manifest.get(a.source) == entry
        print(a.source, "built again:", "identical to the manifest" if same else "DIFFERENT FROM THE MANIFEST")
        return 0 if same else 1
    manifest = json.loads(MANIFEST.read_text("utf-8")) if MANIFEST.exists() else {}  # another source may have ended
    manifest[a.source] = entry
    MANIFEST.write_text(json.dumps(dict(sorted(manifest.items())), indent=1) + "\n", "utf-8", newline="\n")
    print(a.source, "written:", ", ".join(built["streams"]), "| too small:", built["short"] or "none")
    print(json.dumps(built["supply"]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
