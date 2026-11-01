"""Vorgerechnete Messreihen (data/measurements.json): Simulationsvergleich, Netzstrukturen, Skala der Gruppengröße und Betriebe verschiedener Güte.

Aufträge (Jobs) sind kleine, unabhängige Rechnungen mit eigenem Zufalls-Seed aus ihrer Bezeichnung (FNV-1a, nicht Pythons `hash`): die Reihen sind bei gleichem Code Zahl für Zahl dieselben, auch bei
anderer Zahl von Prozessen. Ändert sich eine der gehashten Dateien, stimmt der Erzeuger-Hash der Datei nicht mehr (tests/test_measurements.py schlägt an, die App zeigt die Reihen dann nicht):
`python tools/make_measurements.py` ausführen."""

from __future__ import annotations

import hashlib
import json
from fractions import Fraction
from pathlib import Path

import numpy as np

import ikd_chain as CH
import ikd_enum as EN
import ikd_model as M
import ikd_network as NW
import ikd_sim as SIM

ROOT = Path(__file__).resolve().parent
MEAS_FILE = ROOT / "data" / "measurements.json"
HASHED_FILES = ("ikd_model.py", "ikd_chain.py", "ikd_enum.py", "ikd_sim.py", "ikd_network.py", "ikd_formulas.py", "ikd_rng.py", "ikd_experiments.py")

BLOCKS = 4                                       # unabhängige Blöcke (Zufallsströme) je Zelle
SEED_MASK = (1 << 63) - 1
Q_GRID = (0.55, 0.60, 0.70, 0.80, 0.90)
# Simulationsvergleich
SIM_N, SIM_RUNS = 40, 20_000
SIM_COSTS = (0.5, 0.6)
# Netzstrukturen
NET_QS = (0.6, 0.7, 0.8)
NET_N = 16
NET_STRUCTS = 8                                  # Zufallsstrukturen je Block
NET_FIXED = ((NW.OBS_NONE, 0), (NW.OBS_WINDOW, 1), (NW.OBS_WINDOW, 2), (NW.OBS_WINDOW, 3), (NW.OBS_WINDOW, 4), (NW.OBS_WINDOW, 5), (NW.OBS_ALL, 0))
NET_RANDOM = ((NW.OBS_RANDOM, 1), (NW.OBS_RANDOM, 2), (NW.OBS_RANDOM, 3), (NW.OBS_RING, 0), (NW.OBS_GRID, 0), (NW.OBS_STAR, 0), (NW.OBS_GNP, 0), (NW.OBS_BA, 0))
SCALE_NS = (8, 12, 16, 20)
SCALE_KINDS = ((NW.OBS_RING, 0), (NW.OBS_ALL, 0))
SCALE_Q = 0.7
# Betriebe verschiedener Güte
TYPES_N = 10
TYPES_COMBOS = ((0.6, 0.9), (0.6, 0.8), (0.7, 0.95))
TYPES_SHARES = (0.0, 0.1, 0.2, 0.3, 0.5, 1.0)
TYPES_LAST = 4


# --------------------------------------------------------------------------------- Hilfen
def seed_of(label: str) -> int:
    """Zufalls-Seed aus einer Bezeichnung (FNV-1a über die UTF-8-Bytes; Python-`hash` ist je Prozess gesalzen und taugt nicht)."""
    h = 0xCBF29CE484222325
    for byte in label.encode("utf-8"):
        h = ((h ^ byte) * 0x100000001B3) & 0xFFFFFFFFFFFFFFFF
    return h & SEED_MASK


def stats(blocks: list[dict]) -> dict:
    """Mittel und Standardfehler (Standardabweichung der Blockwerte mit n − 1 durch √Blöcke) je Kennzahl."""
    out: dict = {"blocks": len(blocks)}
    for key in blocks[0]:
        vals = np.array([b[key] for b in blocks], dtype=float)
        se = float(vals.std(ddof=1) / np.sqrt(len(vals))) if len(vals) > 1 else 0.0
        out[key] = {"mean": float(vals.mean()), "se": se}
    return out


def generator_hash() -> str:
    """Hash der Dateien, aus deren Code die Messreihen stammen (Zeilenenden normalisiert, damit CRLF/LF denselben Hash geben)."""
    h = hashlib.sha256()
    for name in HASHED_FILES:
        text = (ROOT / name).read_bytes().replace(b"\r\n", b"\n")
        h.update(name.encode("utf-8") + b"\0" + text + b"\0")
    return h.hexdigest()[:16]


def to_jsonable(obj):
    if isinstance(obj, dict):
        return {str(k): to_jsonable(v) for k, v in obj.items()}
    if isinstance(obj, (list, tuple)):
        return [to_jsonable(v) for v in obj]
    if isinstance(obj, (np.floating, np.integer)):
        return obj.item()
    return obj


def load_measurements() -> dict | None:
    """Die vorgerechneten Reihen, oder None, wenn die Datei fehlt oder zu einem anderen Rechencode gehört (dann zeigt die App sie nicht)."""
    if not MEAS_FILE.exists():
        return None
    data = json.loads(MEAS_FILE.read_text(encoding="utf-8"))
    return data if data.get("generator_hash") == generator_hash() else None


def write_measurements(payload: dict) -> None:
    out = {"generator_hash": generator_hash(), **to_jsonable(payload)}
    MEAS_FILE.parent.mkdir(exist_ok=True)
    MEAS_FILE.write_text(json.dumps(out, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8", newline="\n")


def find_cell(cells: list[dict], **fields) -> dict:
    """Die Zelle, deren Spezifikation die gegebenen Felder hat (genau eine); sonst KeyError."""
    hits = [c for c in cells if all(c["spec"].get(k) == v for k, v in fields.items())]
    if len(hits) != 1:
        raise KeyError(f"{len(hits)} Zellen für {fields}")
    return hits[0]


# --------------------------------------------------------------------------------- Zellen und Aufträge
def spec_label(spec: dict) -> str:
    return "|".join(f"{k}={spec[k]}" for k in sorted(spec))


def sim_specs() -> list[dict]:
    return [{"family": "sim", "q": q, "tie": tie, "c": c} for q in Q_GRID for tie in M.TIES for c in SIM_COSTS]


def net_specs() -> list[dict]:
    specs = [{"family": "net", "q": q, "kind": kind, "k": k} for q in NET_QS for kind, k in NET_FIXED + NET_RANDOM]
    return specs


def scale_specs() -> list[dict]:
    return [{"family": "scale", "n": n, "kind": kind, "k": k} for n in SCALE_NS for kind, k in SCALE_KINDS]


def types_specs() -> list[dict]:
    return [{"family": "types", "ql": ql, "qh": qh, "share": s} for ql, qh in TYPES_COMBOS for s in TYPES_SHARES]


def cell_specs() -> list[dict]:
    return sim_specs() + net_specs() + scale_specs() + types_specs()


def blocks_of(spec: dict) -> int:
    """Zufällige Zellen haben BLOCKS Blöcke, deterministische einen."""
    fam = spec["family"]
    if fam == "sim":
        return BLOCKS
    if fam in ("net", "scale"):
        return BLOCKS if (spec["kind"], spec["k"]) in NET_RANDOM + SCALE_KINDS[:1] else 1
    return 1


def jobs() -> list[tuple[str, dict, int]]:
    """(Schlüssel, Spezifikation, Block) für jeden Auftrag."""
    out = []
    for spec in cell_specs():
        for b in range(blocks_of(spec)):
            out.append((f"{spec_label(spec)}|block={b}", spec, b))
    return out


def run_sim(spec: dict, block: int) -> dict:
    seed = seed_of(f"{spec_label(spec)}|block={block}")
    r = SIM.simulate(SIM_N, spec["q"], SIM_RUNS, seed, 0.5, spec["c"], spec["tie"])
    return {"false_H": r.false_H, "false_L": r.false_L, "mean_acc": float(r.acc.mean()), "n_informative": r.n_informative}


def structure(spec: dict, n: int, block: int, i: int) -> list[list[int]]:
    """Die i-te Zufallsstruktur eines Blocks (Seed aus Zelle, Block und Nummer)."""
    seed = seed_of(f"{spec_label(spec)}|block={block}|struct={i}")
    return NW.build(spec["kind"], n, spec["k"], seed)


def run_net(spec: dict, block: int, n: int = NET_N, structs: int = NET_STRUCTS) -> dict:
    """Mittel der Kennzahlen über die Strukturen des Blocks (deterministische Strukturen: eine)."""
    random_kind = (spec["kind"], spec["k"]) in NET_RANDOM + SCALE_KINDS[:1]
    rows = []
    for i in range(structs if random_kind else 1):
        obs = structure(spec, n, block, i)
        eq = EN.solve(n, spec["q"], 0.5, 0.5, M.TIE_OWN, 0.0, obs)
        rows.append(EN.measures(eq, 5))
    return {k: float(np.mean([r[k] for r in rows])) for k in rows[0]}


def run_scale(spec: dict, block: int) -> dict:
    s = {"family": "scale", "q": SCALE_Q, "kind": spec["kind"], "k": spec["k"], "n": spec["n"]}
    return run_net(s, block, n=spec["n"])


def run_types(spec: dict) -> dict:
    eq = EN.solve(TYPES_N, spec["ql"], 0.5, 0.5, M.TIE_OWN, 0.0, None, spec["qh"], spec["share"])
    acc = EN.accuracy(eq)
    right, wrong = EN.herd_shares(eq, TYPES_LAST)
    q_mean = (1 - Fraction(str(spec["share"]))) * Fraction(str(spec["ql"])) + Fraction(str(spec["share"])) * Fraction(str(spec["qh"]))
    same = CH.summary(TYPES_N, q_mean, Fraction(1, 2), Fraction(1, 2))
    return {"last": float(acc[-1]), "late": float(acc[TYPES_N // 2:].mean()), "herd_right": right, "herd_wrong": wrong, "same_last": float(same.acc[-1]), "q_mean": float(q_mean)}


def run_job(job: tuple[str, dict, int]) -> tuple[str, dict]:
    key, spec, block = job
    fam = spec["family"]
    if fam == "sim":
        return key, run_sim(spec, block)
    if fam == "net":
        return key, run_net(spec, block)
    if fam == "scale":
        return key, run_scale(spec, block)
    return key, run_types(spec)


def assemble(results: dict[str, dict]) -> dict:
    """Aufträge zu Zellen zusammenfassen (Mittel und Standardfehler über die Blöcke)."""
    cells = []
    for spec in cell_specs():
        blocks = [results[f"{spec_label(spec)}|block={b}"] for b in range(blocks_of(spec))]
        cells.append({"spec": spec, "result": stats(blocks)})
    return {"blocks": BLOCKS, "sim_runs": SIM_RUNS, "sim_n": SIM_N, "net_n": NET_N, "net_structs": NET_STRUCTS, "types_n": TYPES_N, "cells": cells}
