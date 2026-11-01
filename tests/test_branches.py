"""Zweig-Tests (Nullspalten-Regel, DEMO-PLAYBOOK §0): jede Variante ändert auf mindestens einer Instanz das Ergebnis gegenüber ihrer Nachbarvariante.
Eine Sweep-Spalte mit lauter exakten Nullen hieße, dass die Variante nie ausgeführt wird; erwartete Nullen stehen mit Begründung im selben Test neben einer Zelle, die nicht null ist."""

from fractions import Fraction as F

import pytest

import ikd_chain as CH
import ikd_enum as EN
import ikd_model as M
import ikd_network as NW
import ikd_sim as SIM

HALF = F(1, 2)
Q = F(7, 10)


def test_each_tie_rule_changes_the_false_cascade():
    values = {tie: CH.summary(40, Q, HALF, HALF, tie).false_H for tie in M.TIES}
    assert len({round(v, 6) for v in values.values()}) == 4, values


def test_tie_rules_ordering_at_the_default():
    v = {tie: CH.summary(40, Q, HALF, HALF, tie).false_H for tie in M.TIES}
    assert v[M.TIE_OWN] < v[M.TIE_COIN] < v[M.TIE_REJECT] and v[M.TIE_ADOPT] < v[M.TIE_OWN]


def test_cost_moves_the_kind_of_error():
    cheap, dear = CH.summary(40, Q, HALF, F(3, 10)), CH.summary(40, Q, HALF, F(7, 10))
    assert cheap.false_H < dear.false_H and cheap.false_L > dear.false_L
    assert cheap.false_H == dear.false_L and cheap.false_L == dear.false_H          # Spiegelbild: c ↔ 1 − c vertauscht die Zustände (Vorwissen ½)


def test_prior_moves_the_kind_of_error():
    a, b = CH.summary(40, F(3, 5), F(3, 10), HALF), CH.summary(40, F(3, 5), F(7, 10), HALF)
    assert a.false_H > b.false_H


def test_hint_above_the_window_changes_accuracy_below_it_does_not():
    """Erwartete Null: unter der Grenze (qp < q) ändert der Hinweis nach einer falschen Kaskade nichts; unbedingt ist dieselbe Zelle trotzdem nicht gleich ohne Hinweis (der Hinweis liegt auch falsch)."""
    without = CH.summary(40, Q, HALF, HALF)
    below = CH.summary(40, Q, HALF, HALF, M.TIE_OWN, False, (11, F(3, 5)))
    above = CH.summary(40, Q, HALF, HALF, M.TIE_OWN, False, (11, F(9, 10)))
    assert below.acc[-1] != without.acc[-1]           # unbedingt nicht dieselbe Zelle: kein toter Zweig
    assert abs(below.acc[-1] - without.acc[-1]) < 1e-3 and above.acc[-1] - without.acc[-1] > 0.04
    dist, _ = CH.run_chain(10, Q, "H", HALF, HALF)
    wrong = {o: m for o, m in dist.items() if M.cascade_direction(*M.policy(o, Q, F(1), M.TIE_OWN)) == "down"}
    start = {o: m / sum(wrong.values()) for o, m in wrong.items()}
    for qp, informative in ((F(3, 5), False), (F(4, 5), True)):
        after = CH.apply_hint(start, "H", qp)
        assert (1 - sum(CH.cascade_mass(after, Q, HALF, M.TIE_OWN)) > 0) == informative


def test_price_rule_changes_the_observer_but_not_the_action():
    fixed = CH.observer_accuracy(20, Q, HALF, HALF, M.TIE_OWN, False)
    follows = CH.observer_accuracy(20, Q, HALF, HALF, M.TIE_OWN, True)
    assert follows > fixed
    a, b = CH.summary(20, Q, HALF, HALF), CH.summary(20, Q, HALF, HALF, M.TIE_OWN, True)
    assert b.acc_exact[-1] == Q and a.acc[-1] > b.acc[-1]


def test_window_two_ring_and_random_differ_from_all_window_three_equals_all():
    n = 10
    all_acc = EN.accuracy(EN.solve(n, 0.7))
    win = {k: EN.accuracy(EN.solve(n, 0.7, obs=NW.window_obs(n, k))) for k in (1, 2, 3, 4)}
    assert abs(win[2][-1] - all_acc[-1]) > 1e-3 and abs(win[1][-1] - all_acc[-1]) > 0.1
    assert max(abs(win[3] - all_acc)) == 0.0 and max(abs(win[4] - all_acc)) == 0.0
    ring = EN.accuracy(EN.solve(n, 0.7, obs=NW.build(NW.OBS_RING, n, 0, 1)))
    assert abs(ring[-1] - all_acc[-1]) > 1e-3


def test_conformity_changes_the_outcome_and_negative_conformity_too():
    base = EN.accuracy(EN.solve(10, 0.7))[-1]
    plus = EN.accuracy(EN.solve(10, 0.7, kappa=0.1))[-1]
    minus = EN.accuracy(EN.solve(10, 0.7, kappa=-0.2))[-1]
    assert plus < base < minus
    assert EN.accuracy(EN.solve(10, 0.7, kappa=0.0))[-1] == base


def test_good_agents_change_the_outcome():
    plain = EN.accuracy(EN.solve(8, 0.6))[-1]
    mixed = EN.accuracy(EN.solve(8, 0.6, q_good=0.9, share_good=0.2))[-1]
    assert mixed > plain + 0.05


def test_single_agent_is_alone_in_every_variant():
    """Kontrolle n = 1: kein Vorgänger, der Betrieb folgt seinem Signal (Richtigkeit q), egal welche Regel oder Beobachtung."""
    for tie in (M.TIE_OWN, M.TIE_COIN, M.TIE_REJECT, M.TIE_ADOPT):
        assert CH.summary(1, Q, HALF, HALF, tie).acc_exact == (Q,)
    assert CH.summary(1, Q, HALF, F(3, 5)).acc_exact == (Q,)
    assert EN.accuracy(EN.solve(1, 0.7))[0] == pytest.approx(0.7, abs=1e-15)
    assert EN.accuracy(EN.solve(1, 0.6, q_good=0.9, share_good=0.3))[0] == pytest.approx(0.7 * 0.6 + 0.3 * 0.9, abs=1e-12)     # gemischte Güte: 0,42 + 0,27 = 0,69


def test_simulation_hint_position_makes_a_difference():
    a = SIM.simulate(30, 0.7, 6000, 4, 0.5, 0.5, M.TIE_OWN, False, (6, 0.9))
    b = SIM.simulate(30, 0.7, 6000, 4, 0.5, 0.5, M.TIE_OWN, False, None)
    assert a.false_H != b.false_H
