"""Orakel: Kette, Aufzählung und Simulation gegen unabhängige Rechenwege.

1. Handinstanzen (conftest) gegen Kette, Aufzählung und das Orakel unten.
2. `slow_bayes`: ein Bayes-Gleichgewicht in Brüchen über ALLE Pfade (Signale und Münzwürfe), ohne Differenz-Abkürzung, mit beliebiger Beobachtungsstruktur und Konformitätsprämie. Es ist das einzige Orakel,
   das auch die Münze trägt. Es wird an den Handinstanzen geprüft, bevor es etwas anderes prüft.
3. Kette gegen Aufzählung in einem Raster (Güte × Gleichstandsregel × Kosten × Vorwissen), geschlossene Formeln (Formel, Spielerruin), Simulation in Bändern, Mehrheit gegen Aufzählung aller 2^n Folgen und scipy."""

import itertools
import math
from fractions import Fraction as F

import numpy as np
import pytest

import ikd_chain as CH
import ikd_enum as EN
import ikd_formulas as FO
import ikd_model as M
import ikd_network as NW
import ikd_sim as SIM

HALF = F(1, 2)


def slow_bayes(n, q, pH, c, tie, obs=None, kappa=F(0)):
    """Richtigkeit je Betrieb (gemittelt über beide Zustände) und je Zustand, Gleichgewicht in Brüchen über alle Pfade.

    Ein Pfad ist (Signale, Handlungen, Gewicht in H, Gewicht in L). Betrieb i sieht die Handlungen obs[i]; sein Posterior ist das Gewicht aller Pfade mit derselben Beobachtung und demselben eigenen Signal.
    Seine Handlungswahrscheinlichkeit folgt aus Posterior, Schwelle und Gleichstandsregel (bei der Münze verzweigt der Pfad)."""
    if obs is None:
        obs = [list(range(i)) for i in range(n)]
    paths = [((), (), F(1), F(1))]
    for i in range(n):
        extended = []
        for sig, act, wh, wl in paths:
            for s in (0, 1):
                extended.append((sig + (s,), act, wh * (q if s else 1 - q), wl * ((1 - q) if s else q)))
        table = {}
        for sig, act, wh, wl in extended:
            key = (tuple(act[j] for j in obs[i]), sig[i])
            a, b = table.get(key, (F(0), F(0)))
            table[key] = (a + wh, b + wl)
        prob_adopt = {}
        for key, (a, b) in table.items():
            post = pH * a / (pH * a + (1 - pH) * b)
            seen = key[0]
            bonus = kappa * (2 * F(sum(seen), len(seen)) - 1) if seen and kappa != 0 else F(0)
            util = post - c + bonus
            if util > 0:
                prob_adopt[key] = F(1)
            elif util < 0:
                prob_adopt[key] = F(0)
            else:
                prob_adopt[key] = {M.TIE_OWN: F(key[1]), M.TIE_COIN: HALF, M.TIE_REJECT: F(0), M.TIE_ADOPT: F(1)}[tie]
        paths = []
        for sig, act, wh, wl in extended:
            p = prob_adopt[(tuple(act[j] for j in obs[i]), sig[i])]
            for a, pa in ((1, p), (0, 1 - p)):
                if pa:
                    paths.append((sig, act + (a,), wh * pa, wl * pa))
    acc_h = [sum(wh for _, act, wh, _ in paths if act[i] == 1) for i in range(n)]
    acc_l = [sum(wl for _, act, _, wl in paths if act[i] == 0) for i in range(n)]
    return [pH * a + (1 - pH) * b for a, b in zip(acc_h, acc_l)], acc_h, acc_l


# --- 1. Handinstanzen -------------------------------------------------------------------------------------------------------------------------
def test_slow_oracle_reproduces_the_hand_instance(hand_three):
    acc, _, _ = slow_bayes(3, hand_three["q"], HALF, HALF, M.TIE_OWN)
    assert tuple(acc) == hand_three["acc"]


def test_chain_reproduces_the_hand_instance(hand_three):
    s = CH.summary(3, hand_three["q"], HALF, HALF)
    assert s.acc_exact == hand_three["acc"]
    dist, _ = CH.run_chain(2, hand_three["q"], "H", HALF, HALF)
    up, down = CH.cascade_mass(dist, hand_three["q"], HALF, M.TIE_OWN)
    assert (up, down) == (hand_three["up"], hand_three["down"])
    assert 1 - up - down == hand_three["open"]


def test_enumeration_reproduces_the_hand_instance(hand_three):
    assert EN.accuracy(EN.solve(3, 2 / 3))[2] == pytest.approx(20 / 27, abs=1e-12)


def test_tie_rules_reproduce_the_hand_instance(hand_tie_rules):
    q = hand_tie_rules["q"]
    s = CH.summary(2, q, HALF, HALF, M.TIE_ADOPT)
    assert s.acc_H[1] == float(hand_tie_rules["adopt_H"]) and F(s.acc_L[1]).limit_denominator(100) == hand_tie_rules["adopt_correct_L"]
    acc, acc_h, acc_l = slow_bayes(2, q, HALF, HALF, M.TIE_ADOPT)
    assert acc_h[1] == hand_tie_rules["adopt_H"] and acc_l[1] == hand_tie_rules["adopt_correct_L"]
    coin = CH.summary(2, q, HALF, HALF, M.TIE_COIN)
    assert coin.acc_H[1] == pytest.approx(float(hand_tie_rules["coin_H"]), abs=1e-15)
    assert slow_bayes(2, q, HALF, HALF, M.TIE_COIN)[1][1] == hand_tie_rules["coin_H"]
    eq = EN.solve(2, 2 / 3, 0.5, 0.5, M.TIE_ADOPT)
    assert EN.accuracy_in_state(eq, "H")[1] == pytest.approx(8 / 9, abs=1e-12)


def test_ruin_hand_instance(hand_ruin):
    assert FO.ruin_bounds(hand_ruin["q"], HALF, hand_ruin["c"]) == hand_ruin["bounds"]
    assert FO.ruin_false_cascade(hand_ruin["q"], HALF, hand_ruin["c"]) == hand_ruin["false"]
    s = CH.summary(60, hand_ruin["q"], HALF, hand_ruin["c"])
    assert float(s.false_H) == pytest.approx(8 / 65, abs=1e-9)


def test_price_follows_hand_instance(hand_price):
    q = hand_price["q"]
    assert CH.observer_accuracy(3, q, HALF, HALF, M.TIE_OWN, True) == hand_price["observer3"]
    s = CH.summary(10, q, HALF, HALF, M.TIE_OWN, True)
    assert all(a == q for a in s.acc_exact)


def test_window_one_hand_instance(hand_window_one):
    q = hand_window_one["q"]
    obs = NW.window_obs(8, 1)
    acc, _, _ = slow_bayes(8, q, HALF, HALF, M.TIE_OWN, obs)
    assert all(a == q for a in acc)
    eq = EN.solve(10, 0.7, obs=NW.window_obs(10, 1))
    assert np.allclose(EN.accuracy(eq), 0.7, atol=1e-12)


def test_majority_hand_instance(hand_majority):
    assert FO.majority(3, F(7, 10)) == hand_majority["three"] and FO.majority(2, F(7, 10)) == hand_majority["two"]


# --- 2. Kette gegen Aufzählung (Raster) --------------------------------------------------------------------------------------------------------
GRID = [(q, tie, c, pH) for q in (F(11, 20), F(3, 5), F(7, 10), F(4, 5), F(9, 10)) for tie in (M.TIE_OWN, M.TIE_REJECT, M.TIE_ADOPT)
        for c in (F(3, 10), F(2, 5), F(1, 2), F(3, 5)) for pH in (F(1, 2), F(2, 5))]


def test_chain_equals_enumeration_on_the_whole_grid():
    worst = 0.0
    for q, tie, c, pH in GRID:
        s = CH.summary(9, q, pH, c, tie)
        eq = EN.solve(9, float(q), float(pH), float(c), tie)
        acc, acc_h = EN.accuracy(eq), EN.accuracy_in_state(eq, "H")
        worst = max(worst, max(abs(s.acc[i] - acc[i]) for i in range(9)), max(abs(s.acc_H[i] - acc_h[i]) for i in range(9)))
    assert len(GRID) == 120 and worst < 1e-12


def test_enumeration_equals_slow_oracle_for_random_structures():
    rng = np.random.default_rng(7)
    for _ in range(36):
        n = 6
        obs = [sorted(rng.choice(i, size=int(rng.integers(0, i + 1)), replace=False).tolist()) if i else [] for i in range(n)]
        q = [F(3, 5), F(7, 10), F(4, 5)][int(rng.integers(3))]
        c = [F(1, 2), F(2, 5)][int(rng.integers(2))]
        tie = [M.TIE_OWN, M.TIE_REJECT, M.TIE_ADOPT][int(rng.integers(3))]
        slow = slow_bayes(n, q, HALF, c, tie, obs)[0]
        fast = EN.accuracy(EN.solve(n, float(q), 0.5, float(c), tie, 0.0, obs))
        assert max(abs(float(slow[i]) - fast[i]) for i in range(n)) < 1e-12


def test_chain_equals_slow_oracle_including_the_coin():
    for q in (F(3, 5), F(7, 10)):
        for tie in M.TIES:
            for c in (F(1, 2), F(2, 5)):
                s = CH.summary(5, q, HALF, c, tie)
                assert tuple(slow_bayes(5, q, HALF, c, tie)[0]) == s.acc_exact, (q, tie, c)


def test_conformity_bonus_equals_slow_oracle():
    for kappa in (F(1, 10), F(-1, 5), F(1, 20)):
        for c in (F(1, 2), F(11, 20)):
            slow = slow_bayes(6, F(7, 10), HALF, c, M.TIE_OWN, None, kappa)[0]
            fast = EN.accuracy(EN.solve(6, 0.7, 0.5, float(c), M.TIE_OWN, float(kappa)))
            assert max(abs(float(slow[i]) - fast[i]) for i in range(6)) < 1e-12


def test_kappa_zero_and_share_zero_reduce_to_the_chain():
    s = CH.summary(10, F(7, 10), HALF, HALF)
    assert max(abs(s.acc[i] - EN.accuracy(EN.solve(10, 0.7, kappa=0.0))[i]) for i in range(10)) < 1e-12
    types = EN.solve(8, 0.7, q_good=0.9, share_good=1e-300)             # fast keine guten Betriebe
    assert np.allclose(EN.accuracy(types), s.acc[:8], atol=1e-12)


def test_types_all_good_equals_chain_with_the_good_quality():
    s = CH.summary(8, F(9, 10), HALF, HALF)
    eq = EN.solve(8, 0.6, q_good=0.9, share_good=1.0)
    assert np.allclose(EN.accuracy(eq), s.acc, atol=1e-12)


def test_types_equal_a_slow_oracle_over_type_and_signal():
    """Zwei Betriebe, verschiedene Güten (0,6 / 0,9), Anteil gut 0,3: Betrieb 2 sieht Handlung 1. Bayes über alle (Güte, Signal)-Folgen von Hand in Brüchen."""
    ql, qh, pi = F(3, 5), F(9, 10), F(3, 10)
    paths = []
    for t1, s1, t2, s2 in itertools.product((0, 1), repeat=4):
        pt = (pi if t1 else 1 - pi) * (pi if t2 else 1 - pi)
        q1, q2 = (qh if t1 else ql), (qh if t2 else ql)
        wh = pt * (q1 if s1 else 1 - q1) * (q2 if s2 else 1 - q2)
        wl = pt * ((1 - q1) if s1 else q1) * ((1 - q2) if s2 else q2)
        paths.append((t1, s1, t2, s2, wh, wl))
    # Betrieb 1 folgt seinem Signal (Chance r gegen Schwelle 1, Gleichstand tritt nicht auf); Handlung = Signal
    table = {}
    for t1, s1, t2, s2, wh, wl in paths:
        a, b = table.get((s1, t2, s2), (F(0), F(0)))
        table[(s1, t2, s2)] = (a + wh, b + wl)
    adopt2 = {}
    for key, (a, b) in table.items():
        post = HALF * a / (HALF * a + HALF * b)
        adopt2[key] = 1 if post > HALF else (0 if post < HALF else key[2])
    correct_h = sum(wh for t1, s1, t2, s2, wh, wl in paths if adopt2[(s1, t2, s2)] == 1)
    correct_l = sum(wl for t1, s1, t2, s2, wh, wl in paths if adopt2[(s1, t2, s2)] == 0)
    expected = (correct_h + correct_l) / 2
    eq = EN.solve(2, 0.6, q_good=0.9, share_good=0.3)
    assert EN.accuracy(eq)[1] == pytest.approx(float(expected), abs=1e-12)


# --- 3. Formeln --------------------------------------------------------------------------------------------------------------------------------
def test_closed_formula_equals_the_chain_for_many_agents(hand_formula):
    assert FO.false_cascade_limit(hand_formula["q"]) == hand_formula["false_limit"]
    assert FO.cascade_cap(hand_formula["q"]) == hand_formula["cap"]
    for q in (F(11, 20), F(3, 5), F(7, 10), F(4, 5), F(9, 10)):
        s = CH.summary(300, q, HALF, HALF)
        assert abs(s.false_H - float(FO.false_cascade_limit(q))) < 1e-12
        assert s.informative_agents == pytest.approx(float(sum(s.informative_exact)), rel=1e-12)


def test_ruin_formula_equals_the_chain_on_a_grid():
    worst = 0.0
    for q in (F(3, 5), F(7, 10), F(4, 5)):
        for c in (F(3, 10), F(2, 5), F(1, 2), F(3, 5), F(7, 10)):
            for pH in (F(2, 5), F(1, 2), F(3, 5)):
                s = CH.summary(120, q, pH, c)
                worst = max(worst, abs(s.false_H - float(FO.ruin_false_cascade(q, pH, c))))
    assert worst < 1e-9


def test_hint_window_boundaries_by_exact_chain():
    """Hinweis nach falscher Kaskade (q = 7/10): qp = q beendet sie (informativ), knapp darunter nicht; qp = q³/(q³ + (1 − q)³) ist die obere Grenze."""
    q = F(7, 10)
    lo, hi = FO.hint_window(q)

    def after(qp):
        dist, _ = CH.run_chain(10, q, "H", HALF, HALF)
        wrong = {o: m for o, m in dist.items() if M.cascade_direction(*M.policy(o, q, F(1), M.TIE_OWN)) == "down"}
        mass = sum(wrong.values())
        start = CH.apply_hint({o: m / mass for o, m in wrong.items()}, "H", qp)
        inf_after = 1 - sum(CH.cascade_mass(start, q, HALF, M.TIE_OWN))
        return inf_after

    assert after(lo - F(1, 100)) < after(lo) and after(lo) > 0
    assert after(hi) > 0 and after(hi + F(1, 100)) < after(hi)
    assert after(F(11, 20)) == after(F(3, 5))      # darunter ändert der Hinweis die Bedeutung nicht: dieselbe Masse bleibt in der Kaskade


# --- 4. Simulation in Bändern ------------------------------------------------------------------------------------------------------------------
@pytest.mark.parametrize("tie", list(M.TIES))
def test_simulation_equals_chain_within_four_standard_errors(tie):
    q = F(7, 10)
    s = CH.summary(40, q, HALF, HALF, tie)
    runs = 20_000
    r = SIM.simulate(40, 0.7, runs, 11, 0.5, 0.5, tie)
    p = s.false_H
    se = math.sqrt(p * (1 - p) / (runs / 2))
    assert abs(r.false_H - p) < 4 * se
    assert abs(r.acc[-1] - s.acc[-1]) < 4 * math.sqrt(s.acc[-1] * (1 - s.acc[-1]) / runs)
    assert abs(r.n_informative - s.informative_agents) < 0.1


def test_simulation_with_hint_and_with_price_follows_equals_chain():
    q = F(7, 10)
    s = CH.summary(40, q, HALF, HALF, M.TIE_OWN, False, (11, F(9, 10)))
    r = SIM.simulate(40, 0.7, 40_000, 5, 0.5, 0.5, M.TIE_OWN, False, (11, 0.9))
    assert abs(r.acc[-1] - s.acc[-1]) < 4 * math.sqrt(0.25 / 40_000)
    s2 = CH.summary(40, q, HALF, HALF, M.TIE_OWN, True)
    r2 = SIM.simulate(40, 0.7, 40_000, 6, 0.5, 0.5, M.TIE_OWN, True)
    assert abs(r2.acc[20] - s2.acc[20]) < 4 * math.sqrt(0.25 / 40_000)
    assert r2.n_informative == 40


# --- 5. Mehrheit -------------------------------------------------------------------------------------------------------------------------------
def test_majority_equals_enumeration_of_all_signal_patterns():
    for n in (1, 3, 5, 7, 9):
        for q in (F(11, 20), F(7, 10)):
            total = F(0)
            for pattern in itertools.product((0, 1), repeat=n):
                if sum(pattern) > n / 2:
                    total += q ** sum(pattern) * (1 - q) ** (n - sum(pattern))
            assert FO.majority(n, q) == total


def test_majority_equals_scipy_and_the_sister_demo_values():
    stats = pytest.importorskip("scipy.stats")
    for n in (11, 101, 1001):
        for q in (0.55, 0.6, 0.7):
            assert float(FO.majority(n, F(str(q)))) == pytest.approx(stats.binom.sf(n // 2, n, q), abs=1e-12)
    # README von mehrheitsurteil-demo (gelesen am 2026-11-01, n unabhängige Gutachter): 55 %: 63,3 / 84,4 / 99,9; 60 %: 75,3 / 97,9; 70 %: 92,2
    for (n, q), expected in {(11, F(11, 20)): 0.633, (101, F(11, 20)): 0.844, (1001, F(11, 20)): 0.999, (11, F(3, 5)): 0.753, (101, F(3, 5)): 0.979, (11, F(7, 10)): 0.922}.items():
        assert round(float(FO.majority(n, q)), 3) == expected


def test_majority_bracket_is_consistent():
    q = F(7, 10)
    a, b = FO.majority_bracket(CH.summary(101, q, HALF, HALF).acc_exact[-1], q)
    assert (a, b) == (5, 7) and FO.majority(5, q) <= CH.summary(101, q, HALF, HALF).acc_exact[-1] < FO.majority(7, q)
    assert FO.majority_bracket(F(1, 2), q)[0] == 0
