"""Simulation: Strom des Zufalls, Unabhängigkeit von der Blockgröße, gleicher Seed gleiche Ergebnisse, einzelne Welt gegen die Regeln des Modells."""

from fractions import Fraction as F

import numpy as np

import ikd_chain as CH
import ikd_model as M
import ikd_sim as SIM
from ikd_rng import SplitMix64


def test_offset_stream_equals_the_scalar_stream():
    rng = SplitMix64(77)
    full = [rng.uniform() for _ in range(50)]
    assert np.array_equal(SIM.stream(77, 20, 30), np.array(full[20:50]))


def test_result_does_not_depend_on_the_block_size(monkeypatch):
    a = SIM.simulate(12, 0.7, 700, 5, 0.5, 0.5, M.TIE_COIN, False, (4, 0.8))
    monkeypatch.setattr(SIM, "CHUNK", 130)
    b = SIM.simulate(12, 0.7, 700, 5, 0.5, 0.5, M.TIE_COIN, False, (4, 0.8))
    assert np.array_equal(a.acc, b.acc) and a.false_H == b.false_H and a.n_informative == b.n_informative


def test_same_seed_same_result_and_other_seed_other_result():
    a, b, c = (SIM.simulate(20, 0.7, 3000, s) for s in (1, 1, 2))
    assert np.array_equal(a.acc, b.acc) and not np.array_equal(a.acc, c.acc)


def test_first_cascade_counts_add_up_and_agent_one_is_never_in_a_cascade_at_default():
    r = SIM.simulate(30, 0.7, 5000, 3)
    assert r.first_cascade.sum() == 5000 and r.first_cascade[0] == 0 and r.first_cascade[1] == 0     # bei c = ½ und Vorwissen ½ nutzen die ersten beiden Betriebe ihr Signal


def test_one_world_follows_the_rules():
    """Jede Welt: Betriebe mit Signalnutzung folgen ihrem Signal; ab Kaskadenbeginn handeln alle gleich; die öffentliche Chance steht ab da still."""
    q, pH, c = F(7, 10), F(1, 2), F(1, 2)
    for seed in range(40):
        w = SIM.one_world(30, q, pH, c, M.TIE_OWN, False, None, seed)
        assert len(w.signals) == len(w.actions) == len(w.chance_before) == 30
        for s, a, inf in zip(w.signals, w.actions, w.informative):
            if inf:
                assert s == a
        if w.cascade_start is not None:
            tail = w.actions[w.cascade_start - 1:]
            assert len(set(tail)) == 1 and not any(w.informative[w.cascade_start - 1:])
            assert len(set(w.chance_before[w.cascade_start - 1:])) == 1


def test_one_world_hint_moves_the_chance():
    q, pH, c = F(7, 10), F(1, 2), F(1, 2)
    w = SIM.one_world(20, q, pH, c, M.TIE_OWN, False, (6, F(99, 100)), 8)
    assert w.hint is not None and w.hint[0] == 6
    # ein Hinweis der Güte 0,99 hat die Chance 99, mehr als jede Chance, die fünf Handlungen aufbauen können (2,33^5 = 68): die Richtung des Hinweises entscheidet, auf welcher Seite von ½ die Chance steht
    assert (w.chance_before[5] > 0.5) == (w.hint[1] == 1)


def test_worlds_are_distributed_like_the_chain():
    q, pH, c = F(7, 10), F(1, 2), F(1, 2)
    wrong = total_h = 0
    for seed in range(1, 1500):
        w = SIM.one_world(25, q, pH, c, M.TIE_OWN, False, None, seed * 7919)
        if w.theta == "H":
            total_h += 1
            wrong += w.cascade_start is not None and w.actions[-1] == 0
    p = CH.summary(25, q, pH, c).false_H
    se = (p * (1 - p) / total_h) ** 0.5
    assert abs(wrong / total_h - p) < 4 * se
