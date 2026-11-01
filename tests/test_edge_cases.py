"""Randfälle, an denen Kernroutinen erfahrungsgemäß brechen (DEMO-PLAYBOOK §12): n = 1, n = 2, Gleichstand auf der Schwelle, inklusive Grenzen, Extremwerte der Regler."""

from fractions import Fraction as F

import pytest

import ikd_chain as CH
import ikd_enum as EN
import ikd_formulas as FO
import ikd_model as M
import ikd_network as NW
import ikd_sim as SIM

HALF = F(1, 2)


def test_exactly_two_agents_both_follow_their_signal():
    """n = 2, Standard: der zweite Betrieb steht nach einer Handlung auf der Schwelle (Gleichstand) und folgt seinem Signal: beide richtig mit q."""
    s = CH.summary(2, F(7, 10), HALF, HALF)
    assert s.acc_exact == (F(7, 10), F(7, 10))
    assert s.informative_exact == (1, 1)


def test_zero_agents_and_one_agent():
    s = CH.summary(1, F(7, 10), HALF, HALF)
    assert s.acc_exact == (F(7, 10),) and s.false_H == 0.0 and s.informative_agents == 1.0
    r = SIM.simulate(1, 0.7, 2000, 3)
    assert r.acc.shape == (1,) and abs(r.acc[0] - 0.7) < 0.04
    assert len(EN.solve(1, 0.7).actions) == 2


def test_prior_alone_decides_when_it_is_strong_enough():
    """Vorwissen 0,9 bei Kosten ½, q = 0,6: schon mit Signal l ist die Chance 9 · 2/3 = 6 > 1: jeder übernimmt von Anfang an (Kaskade nach oben, keine Information)."""
    s = CH.summary(5, F(3, 5), F(9, 10), HALF)
    assert s.informative_agents == 0 and s.acc_H == (1.0,) * 5 and s.acc_L == (0.0,) * 5
    assert FO.ruin_false_cascade(F(3, 5), F(9, 10), HALF) == 0


def test_signal_too_weak_for_the_cost_means_cascade_from_agent_one():
    """q = 0,6 (r = 1,5), Kosten 0,7 (Schwelle 7/3): auch mit Signal h ist die Chance 1,5 < 7/3: jeder lehnt ab; Richtigkeit ½ (Vorwissen ½: nur in L richtig)."""
    s = CH.summary(6, F(3, 5), HALF, F(7, 10))
    assert s.informative_agents == 0 and all(a == F(1, 2) for a in s.acc_exact)


def test_exact_tie_goes_by_the_rule():
    """Gleichstand beim ersten Betrieb: Vorwissen ½, Kosten ½, aber Signal der Güte q = ½ + ε hat Chance r > 1, kein Gleichstand. Gleichstand entsteht erst bei der zweiten Handlung; die Regel „ablehnen“ macht ihn zum Ablehnen."""
    q = F(2, 3)
    p_h, p_l = M.policy(F(2), q, F(1), M.TIE_REJECT)       # Chance 2 nach Übernehmen: Signal l → Chance 1 = Schwelle
    assert (p_h, p_l) == (1, 0)
    assert M.policy(F(2), q, F(1), M.TIE_ADOPT) == (1, 1) and M.policy(F(2), q, F(1), M.TIE_COIN) == (1, HALF) and M.policy(F(2), q, F(1), M.TIE_OWN) == (1, 0)


def test_unknown_tie_rule_is_an_error():
    with pytest.raises(ValueError):
        M.adopt_probability(F(1), F(1), 1, "würfeln")
    with pytest.raises(ValueError):
        EN.solve(3, 0.7, tie=M.TIE_COIN)


def test_hint_position_bounds_are_inclusive():
    """Der Hinweis vor Betrieb n (letzter) wirkt noch, vor Betrieb n + 1 nicht mehr; vor Betrieb 1 verschiebt er das Vorwissen."""
    q = F(7, 10)
    base = CH.summary(10, q, HALF, HALF)
    assert CH.summary(10, q, HALF, HALF, M.TIE_OWN, False, (10, F(9, 10))).acc != base.acc
    assert CH.summary(10, q, HALF, HALF, M.TIE_OWN, False, (11, F(9, 10))).acc == base.acc
    first = CH.summary(10, q, HALF, HALF, M.TIE_OWN, False, (1, F(9, 10)))
    # Hinweis + (Wahrscheinlichkeit 0,9 in H): Chance 9, auch mit Signal l noch 9 / (7/3) > 1: Betrieb 1 übernimmt immer; Hinweis −: Chance 1/9, auch mit Signal h kleiner als 1: er lehnt immer ab.
    # Er folgt also dem Hinweis: in H richtig mit 0,9, in L (Hinweis − mit 0,9) richtig mit 0,9.
    assert first.acc_exact[0] == F(9, 10)


def test_hint_with_quality_one_half_changes_nothing():
    q = F(7, 10)
    assert CH.summary(20, q, HALF, HALF, M.TIE_OWN, False, (5, HALF)).acc_exact == CH.summary(20, q, HALF, HALF).acc_exact


def test_largest_chain_with_price_rule_runs():
    s = CH.summary(100, F(95, 100), HALF, HALF, M.TIE_OWN, True)
    assert s.acc[-1] == pytest.approx(0.95, abs=1e-12) and s.n == 100


def test_extreme_qualities_in_the_simulation_stay_finite():
    for q in (0.55, 0.95):
        r = SIM.simulate(100, q, 1000, 9, 0.9, 0.1, M.TIE_COIN, False, (50, 0.99))
        assert 0.0 <= r.acc.min() and r.acc.max() <= 1.0


def test_structures_for_one_and_two_agents():
    for kind in NW.OBSERVATIONS:
        assert NW.build(kind, 1, 1, 0) == [[]]
        two = NW.build(kind, 2, 1, 0)
        assert two[0] == [] and set(two[1]) <= {0}
