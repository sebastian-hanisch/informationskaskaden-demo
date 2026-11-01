"""Die vorgerechneten Messreihen (data/measurements.json) gehören zum aktuellen Rechencode und werden von der Rechnung reproduziert.

Eigene Datei, weil jede Änderung an ikd_model, ikd_chain, ikd_enum, ikd_sim, ikd_network, ikd_formulas, ikd_rng oder ikd_experiments den Erzeuger-Hash ändert: so bleibt die Meldung „Messdatei neu erzeugen“ von den
Tests der Rechnung getrennt. Reproduziert wird plattformsicher mit Toleranz; nichts an einzelnen Läufen."""

import json
import math
from fractions import Fraction as F

import pytest

import ikd_chain as CH
import ikd_experiments as XP
import ikd_model as M


@pytest.fixture(scope="module")
def stored():
    return json.loads(XP.MEAS_FILE.read_text(encoding="utf-8"))


def test_file_matches_the_generator_hash(stored):
    assert stored["generator_hash"] == XP.generator_hash(), "ikd_model/chain/enum/sim/network/formulas/rng/experiments wurde geändert: python tools/make_measurements.py ausführen"
    assert XP.load_measurements() is not None


def test_load_returns_none_for_a_stale_hash_and_for_a_missing_file(monkeypatch, tmp_path):
    monkeypatch.setattr(XP, "generator_hash", lambda: "0000000000000000")
    assert XP.load_measurements() is None
    monkeypatch.undo()
    monkeypatch.setattr(XP, "MEAS_FILE", tmp_path / "fehlt.json")
    assert XP.load_measurements() is None


def test_cells_match_the_code(stored):
    assert [c["spec"] for c in stored["cells"]] == json.loads(json.dumps(XP.cell_specs()))
    assert stored["blocks"] == XP.BLOCKS and stored["sim_runs"] == XP.SIM_RUNS and stored["net_n"] == XP.NET_N
    for c in stored["cells"]:
        assert c["result"]["blocks"] == XP.blocks_of(c["spec"])


def test_jobs_are_unique_and_every_cell_has_its_own_seed():
    keys = [j[0] for j in XP.jobs()]
    assert len(set(keys)) == len(keys) == 315
    assert len({XP.seed_of(k) for k in keys}) == len(keys)


def test_seed_of_is_stable_and_not_python_hash():
    assert XP.seed_of("a") == XP.seed_of("a") and XP.seed_of("a") != XP.seed_of("b")
    assert XP.seed_of("a") == 0xAF63DC4C8601EC8C & ((1 << 63) - 1)          # FNV-1a (64 Bit) von „a“: bekannter Testwert, auf 63 Bit gekürzt


def walk(obj):
    if isinstance(obj, dict):
        if set(obj) == {"mean", "se"}:
            yield obj
        else:
            for v in obj.values():
                yield from walk(v)
    elif isinstance(obj, list):
        for v in obj:
            yield from walk(v)


def test_every_stored_statistic_is_finite_and_has_a_nonnegative_error(stored):
    count = 0
    for st in walk(stored["cells"]):
        count += 1
        assert math.isfinite(st["mean"]) and math.isfinite(st["se"]) and st["se"] >= 0.0, st
    assert count > 500


def test_the_columns_are_no_dead_branches(stored):
    """Nullspalten-Regel: keine Kennzahl, die in allen Zellen einer Familie gleich ist (die Variante liefe nie)."""
    for fam in ("sim", "net", "scale", "types"):
        cells = [c for c in stored["cells"] if c["spec"]["family"] == fam]
        for key in cells[0]["result"]:
            if key == "blocks":
                continue
            assert len({round(c["result"][key]["mean"], 9) for c in cells}) > 1, (fam, key)


def test_simulation_cells_agree_with_the_chain(stored):
    """Alle 40 Zellen: falsche Kaskade bei gutem Format aus 4 Blöcken zu 20 000 Läufen gegen die exakte Kette (n = 40), Abstand in binomialen Standardfehlern."""
    sims = [c for c in stored["cells"] if c["spec"]["family"] == "sim"]
    assert len(sims) == 40
    worst, within = 0.0, 0
    for c in sims:
        sp = c["spec"]
        exact = CH.summary(stored["sim_n"], M.dec(sp["q"]), F(1, 2), M.dec(sp["c"]), sp["tie"]).false_H
        se = math.sqrt(exact * (1 - exact) / (stored["blocks"] * stored["sim_runs"] / 2))
        d = abs(c["result"]["false_H"]["mean"] - exact) / se if se > 0 else float(c["result"]["false_H"]["mean"] != exact) * 99.0      # exakt 0 oder 1: die Simulation muss es genau treffen
        worst = max(worst, d)
        within += d <= 4
    assert within == 40 and worst < 4
    assert sum(1 for c in sims if 0 < CH.summary(stored["sim_n"], M.dec(c["spec"]["q"]), F(1, 2), M.dec(c["spec"]["c"]), c["spec"]["tie"]).false_H < 1) >= 30      # die meisten Zellen prüfen wirklich eine Wahrscheinlichkeit


def test_recomputed_cells_equal_the_stored_ones(stored):
    for fam, picks in (("sim", {"q": 0.7, "tie": M.TIE_COIN, "c": 0.5}), ("net", {"q": 0.7, "kind": "Ring"}), ("types", {"ql": 0.6, "qh": 0.9, "share": 0.1}), ("scale", {"n": 8, "kind": "Ring"})):
        cell = XP.find_cell(stored["cells"], family=fam, **picks)
        blocks = [XP.run_job((f"{XP.spec_label(cell['spec'])}|block={b}", cell["spec"], b))[1] for b in range(XP.blocks_of(cell["spec"]))]
        again = XP.stats(blocks)
        for key, st in cell["result"].items():
            if key != "blocks":
                assert again[key]["mean"] == pytest.approx(st["mean"], abs=1e-9) and again[key]["se"] == pytest.approx(st["se"], abs=1e-9)
