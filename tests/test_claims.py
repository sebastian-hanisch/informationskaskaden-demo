"""Jede Zahl aus README, App-Hilfen und Verdikten, mit dem Code der Demo gemessen (DEMO-PLAYBOOK §4, §11a). Exakte Größen sind exakt (Brüche), Simulationen stehen in Bändern.

Die Zahlen der Vormessung (docs/planung/koordinationsspiele-planung/STUECK-8-informationskaskaden.md) sind NICHT übernommen, sondern hier neu gemessen; Abweichungen stehen in der README unter „Befunde und Korrekturen“."""

from fractions import Fraction as F

import numpy as np
import pytest

import ikd_chain as CH
import ikd_constants as C
import ikd_enum as EN
import ikd_evaluation as V
import ikd_experiments as XP
import ikd_formulas as FO
import ikd_model as M
import ikd_network as NW
import ikd_scenario as S

HALF = F(1, 2)
QS = (F(11, 20), F(3, 5), F(7, 10), F(4, 5), F(9, 10))


def close(x, y, places=4):
    return x == pytest.approx(y, abs=0.5 * 10 ** -places)


@pytest.fixture(scope="module")
def meas():
    m = XP.load_measurements()
    assert m is not None
    return m


# --- E1: Formel -------------------------------------------------------------------------------------------------------------------------------
def test_false_cascade_formula_values():
    for q, expected in zip(QS, (0.4010, 0.3077, 0.1552, 0.0588, 0.0122)):
        assert close(float(FO.false_cascade_limit(q)), expected)
        assert close(CH.summary(40, q, HALF, HALF).false_H, expected)


def test_first_two_agents_use_their_signal_and_two_equal_actions_start_the_cascade():
    """Standard (Kosten ½, Vorwissen ½, eigenes Signal): Betrieb 1 und 2 sind in allen Welten informativ; nach zwei gleichen Handlungen ist die Kette in der Kaskade, nach zwei verschiedenen nicht."""
    q = F(7, 10)
    s = CH.summary(4, q, HALF, HALF)
    assert s.informative_exact[:2] == (1, 1) and s.informative_exact[2] == 2 * q * (1 - q)          # vor Betrieb 3 ist offen, wer verschieden gehandelt hat: 2 · 0,7 · 0,3 = 21/50
    for theta in ("H", "L"):
        dist, _ = CH.run_chain(2, q, theta, HALF, HALF)
        for o, mass in dist.items():
            direction = M.cascade_direction(*M.policy(o, q, F(1), M.TIE_OWN))
            same = o != 1                       # gleiche Handlungen: Chance r² oder 1/r²; verschiedene: Chance 1
            assert (direction is not None) == same
            assert o in (q ** 2 / (1 - q) ** 2, (1 - q) ** 2 / q ** 2, F(1))


def test_mean_first_cascade_agent_is_the_number_of_informative_agents_plus_one():
    """Die Kaskade ist absorbierend: wer vor dem Kaskadenbeginn handelt, ist informativ. Der erste Betrieb ohne Signalnutzung ist also im Mittel Nummer „informative Betriebe + 1“."""
    for q, expected in zip(QS, (4.960, 4.846, 4.448, 3.941, 3.439)):
        s = CH.summary(300, q, HALF, HALF)
        assert close(s.informative_agents + 1, expected, 3)
        p_before = [float(x) for x in s.informative_exact]            # P(Betrieb i ohne Kaskade vor sich)
        assert close(1 + sum(p_before), expected, 3)                # E[T] = Summe über P(T > i), P(T > 0) = 1 und P(T > i) = P(Betrieb i informativ)


# --- E2 ---------------------------------------------------------------------------------------------------------------------------------------
def test_informative_agents_of_101():
    for q, expected in zip(QS, (3.960, 3.846, 3.448, 2.941, 2.439)):
        assert close(CH.summary(101, q, HALF, HALF).informative_agents, expected, 3)


def test_cap_and_majority_of_101():
    for q, cap, maj in zip(QS, (0.5990, 0.6923, 0.8448, 0.9412, 0.9878), (0.8438, 0.9791, 1.0000, 1.0000, 1.0000)):
        s = CH.summary(101, q, HALF, HALF)
        assert close(float(FO.cascade_cap(q)), cap) and close(s.acc[-1], cap)
        assert close(float(FO.majority(101, q)), maj)
        assert s.acc[-1] <= float(FO.cascade_cap(q)) + 1e-12


def test_cap_is_reached_at_the_21st_agent_for_q_07():
    s = CH.summary(21, F(7, 10), HALF, HALF)
    assert close(s.acc[20], float(FO.cascade_cap(F(7, 10)))) and not close(s.acc[10], float(FO.cascade_cap(F(7, 10))))


def test_unused_signals_of_101():
    for q, expected in zip(QS, (96.1, 96.2, 96.6, 97.1, 97.6)):
        assert close(100 * (1 - CH.summary(101, q, HALF, HALF).informative_agents / 101), expected, 1)


def test_majority_bracket_of_the_101st_agent():
    got = [FO.majority_bracket(CH.summary(101, q, HALF, HALF).acc_exact[-1], q) for q in QS]
    assert got == [(5, 7), (5, 7), (5, 7), (3, 5), (3, 5)]


def test_cascade_against_majority_at_q_07():
    s = CH.summary(101, F(7, 10), HALF, HALF)
    for n, cascade, maj in ((3, 0.7840, 0.7840), (5, 0.8193, 0.8369), (11, 0.8429, 0.9218), (21, 0.8448, 0.9736), (101, 0.8448, 1.0000)):
        assert close(s.acc[n - 1], cascade) and close(float(FO.majority(n, F(7, 10))), maj)


def test_mean_of_the_first_40_against_alone_and_first_two_agents():
    for q, expected in zip(QS, (0.5942, 0.6834, 0.8323, 0.9308, 0.9825)):
        s = CH.summary(40, q, HALF, HALF)
        assert close(s.mean_accuracy, expected) and s.mean_accuracy > float(q)
        assert s.acc_exact[0] == q and s.acc_exact[1] == q and s.acc[2] > float(q)
    s = CH.summary(40, F(7, 10), HALF, HALF)
    assert close(s.acc[2] - 0.7, 0.0840) and close(CH.summary(40, F(7, 10), HALF, HALF, M.TIE_COIN).acc[2] - 0.7, 0.0420)


# --- E3 ---------------------------------------------------------------------------------------------------------------------------------------
def test_tie_rules_at_q_07():
    expected = {M.TIE_OWN: (0.1552, 0.1552, 0.8323, 3.448), M.TIE_COIN: (0.2468, 0.2468, 0.7498, 2.532), M.TIE_REJECT: (0.3797, 0.1139, 0.7498, 1.899), M.TIE_ADOPT: (0.1139, 0.3797, 0.7498, 1.899)}
    for tie, (fh, fl, mean, inf) in expected.items():
        s = CH.summary(40, F(7, 10), HALF, HALF, tie)
        assert close(s.false_H, fh) and close(s.false_L, fl) and close(s.mean_accuracy, mean) and close(s.informative_agents, inf, 3)


def test_costs_at_q_07():
    for c, fh, fl in ((F(3, 10), 0.0466, 0.4086), (F(1, 2), 0.1552, 0.1552), (F(7, 10), 0.4086, 0.0466)):
        s = CH.summary(40, F(7, 10), HALF, c)
        assert close(s.false_H, fh) and close(s.false_L, fl)


def test_cost_too_high_against_quality_at_q_06():
    for c, inf, mean in ((F(3, 10), 0.0, 0.5), (F(2, 5), 2.923, 0.6406), (F(1, 2), 3.846, 0.6834), (F(3, 5), 2.923, 0.6406), (F(7, 10), 0.0, 0.5)):
        s = CH.summary(40, F(3, 5), HALF, c)
        assert close(s.informative_agents, inf, 3) and close(s.mean_accuracy, mean)
    assert CH.summary(1, F(3, 5), HALF, F(3, 10)).informative_agents == 0
    assert FO.ruin_false_cascade(F(3, 5), HALF, F(2, 5)) == F(8, 65) and close(float(F(8, 65)), 0.1231)


def test_prior_at_q_06():
    s3, s4 = CH.summary(40, F(3, 5), F(3, 10), HALF), CH.summary(40, F(3, 5), F(2, 5), HALF)
    assert close(s3.false_H, 1.0) and close(s3.mean_accuracy, 0.7000) and close(s4.false_H, 0.5846)


# --- E4 ---------------------------------------------------------------------------------------------------------------------------------------
def test_hint_table_at_q_07():
    d = V.e4_rows(0.7)
    assert close(d["mass"], 0.1531) and close(d["limit"], 0.1552) and close(d["lo"], 0.7) and close(d["hi"], 0.9270, 4)
    got = {r["qp"]: r for r in d["rows"]}
    for qp in (0.55, 0.60):
        assert got[qp]["picks"] == [0.0, 0.0, 0.0] and got[qp]["class"].startswith("zu schwach")
    for qp, picks in ((0.70, (0.4900, 0.3842, 0.4140)), (0.80, (0.5600, 0.4990, 0.4962)), (0.90, (0.6300, 0.7901, 0.7975)), (0.99, (0.99, 0.99, 0.99))):
        assert all(close(a, b) for a, b in zip(got[qp]["picks"], picks)), qp
    assert [got[qp]["class"] for qp in (0.70, 0.80, 0.90)] == ["beendet die Kaskade"] * 3 and got[0.99]["class"] == "neue Kaskade nach oben"
    assert d["without"] == [0.0, 0.0, 0.0]


def test_hint_unconditional_at_q_07():
    d = V.e4_rows(0.7)
    assert close(d["base40"], 0.8448)
    for qp, expected in ((0.55, 0.8438), (0.60, 0.8440), (0.70, 0.8966), (0.80, 0.9012), (0.90, 0.9360), (0.99, 0.9900)):
        assert close(next(r for r in d["rows"] if r["qp"] == qp)["uncond"], expected)


def test_hint_window_at_q_06_and_08_by_exact_chain():
    for q, qp_new, expected in ((F(3, 5), F(4, 5), 0.8), (F(4, 5), F(7, 10), 0.0)):
        d = V.e4_rows(float(q))
        row = next(r for r in d["rows"] if r["qp"] == float(qp_new))
        assert all(close(x, expected) for x in row["picks"]), (q, qp_new)


# --- E5 ---------------------------------------------------------------------------------------------------------------------------------------
def test_price_follows_the_opinion():
    rows = {r["k"]: r for r in V.e5_rows(0.7)}
    for k, expected in ((5, 0.8369), (10, 0.9012), (20, 0.9674), (40, 0.9957)):
        assert close(rows[k]["obs_follows"], expected) and close(rows[k]["majority"], expected)
    for k in (5, 10, 20, 40):
        assert close(rows[k]["act_follows"], 0.7000) and close(rows[k]["act_fixed"], {5: 0.8193, 10: 0.8403, 20: 0.8448, 40: 0.8448}[k])
    assert close(rows[40]["obs_fixed"], 0.8448)


# --- E6: Netz ---------------------------------------------------------------------------------------------------------------------------------
def test_window_three_equals_all_predecessors_at_n_16():
    """Fenster 3, 4, 5 geben bei n = 16 in allen 15 Zellen (5 Güten × {eigenes Signal mit Kosten ½, eigenes Signal mit Kosten 3/5, ablehnen mit Kosten ½}) genau die Richtigkeit aller Vorgänger; Fenster 2 weicht ab."""
    worst2 = {}
    for tie, c in ((M.TIE_OWN, 0.5), (M.TIE_OWN, 0.6), (M.TIE_REJECT, 0.5)):
        for q in (0.55, 0.6, 0.7, 0.8, 0.9):
            ref = EN.accuracy(EN.solve(16, q, 0.5, c, tie))
            for k in (3, 4, 5):
                assert np.array_equal(EN.accuracy(EN.solve(16, q, 0.5, c, tie, 0.0, NW.window_obs(16, k))), ref), (tie, c, q, k)
            worst2[(tie, c, q)] = float(np.max(np.abs(EN.accuracy(EN.solve(16, q, 0.5, c, tie, 0.0, NW.window_obs(16, 2))) - ref)))
    assert close(worst2[(M.TIE_OWN, 0.5, 0.7)], 0.038, 3)
    assert all(worst2[(M.TIE_REJECT, 0.5, q)] == 0.0 for q in (0.55, 0.6, 0.7, 0.8, 0.9))           # bei Gleichstand „ablehnen“ genügt schon Fenster 2 (alle fünf Güten)
    assert sum(v > 1e-9 for v in worst2.values()) >= 1


def test_window_one_and_random_one_give_no_learning(meas):
    for q in XP.NET_QS:
        none = XP.find_cell(meas["cells"], family="net", q=q, kind=NW.OBS_NONE, k=0)["result"]["last"]["mean"]
        for kind, k in ((NW.OBS_WINDOW, 1), (NW.OBS_RANDOM, 1)):
            r = XP.find_cell(meas["cells"], family="net", q=q, kind=kind, k=k)["result"]
            assert r["last"]["mean"] == pytest.approx(q, abs=1e-12) == pytest.approx(none, abs=1e-12)


def test_thin_networks_at_q_07(meas):
    rows = {r["label"]: r for r in V.net_meas_rows(meas, 0.7)}
    assert close(rows["alle Vorgänger"]["last"]["mean"], 0.8445) and close(rows["alle Vorgänger"]["herd_wrong"]["mean"], 0.1546)
    assert close(rows["Ring"]["last"]["mean"], 0.7840)
    wrong = {k: v["herd_wrong"]["mean"] for k, v in rows.items()}
    assert wrong["Ring"] < wrong["Gitter"] < wrong["Barabási–Albert"] < wrong["Zufallsauswahl 2"] < wrong["alle Vorgänger"]
    late = {k: v["late"]["mean"] for k, v in rows.items()}
    assert late["keine Beobachtung"] < late["Ring"] < late["Gitter"] < late["alle Vorgänger"]
    for q in XP.NET_QS:       # weniger Beobachtung: in jeder Güte weniger falsche Herden und weniger Richtigkeit als bei allen Vorgängern
        r = {x["label"]: x for x in V.net_meas_rows(meas, q)}
        for label in ("Ring", "Gitter", "Zufallsauswahl 2", "Zufallsauswahl 3", "keine Beobachtung"):
            assert r[label]["herd_wrong"]["mean"] < r["alle Vorgänger"]["herd_wrong"]["mean"] and r[label]["late"]["mean"] < r["alle Vorgänger"]["late"]["mean"], (q, label)


def test_last_agent_in_hub_networks_is_better_than_with_all_predecessors_but_the_mean_is_not(meas):
    """Gegen die Erwartung: der letzte Betrieb allein liegt bei Stern, Zufallsgraph und Barabási–Albert über „alle Vorgänger“, das Mittel der zweiten Hälfte nicht."""
    rows = {r["label"]: r for r in V.net_meas_rows(meas, 0.7)}
    alle = rows["alle Vorgänger"]
    for label, last, late in (("Stern", 0.8593, 0.8237), ("Zufallsgraph", 0.8563, 0.8183), ("Barabási–Albert", 0.8691, 0.8221)):
        assert close(rows[label]["last"]["mean"], last) and close(rows[label]["late"]["mean"], late)
        assert rows[label]["last"]["mean"] > alle["last"]["mean"] and rows[label]["late"]["mean"] < alle["late"]["mean"]
    assert close(alle["last"]["mean"], 0.8445) and close(alle["late"]["mean"], 0.8429)


def test_ring_scale_has_no_rise(meas):
    sc = V.scale_rows(meas)
    ring = [r["ring_late"]["mean"] for r in sc]
    allp = [r["all_late"]["mean"] for r in sc]
    assert [r["n"] for r in sc] == [8, 12, 16, 20]
    assert max(ring) - min(ring) < 0.01 and all(a < b for a, b in zip(allp, allp[1:])) and all(r < a for r, a in zip(ring, allp))
    assert close(min(ring), 0.7499) and close(max(ring), 0.7525) and close(allp[0], 0.8267) and close(allp[-1], 0.8442)
    wrong = [r["ring_wrong"]["mean"] for r in sc]
    assert all(a > b for a, b in zip(wrong, wrong[1:]))


# --- E7: Berater -----------------------------------------------------------------------------------------------------------------------------
def test_good_agents_at_06_09(meas):
    rows = [r for r in V.types_rows(meas) if (r["ql"], r["qh"]) == (0.6, 0.9)]
    by = {r["share"]: r for r in rows}
    assert close(by[0.0]["last"], 0.6874) and close(by[0.1]["last"], 0.7957) and close(by[0.2]["last"], 0.8689)
    assert close(by[0.0]["herd_wrong"], 0.2914) and close(by[0.1]["herd_wrong"], 0.1834) and close(by[0.2]["herd_wrong"], 0.0936)
    assert close(by[0.1]["same_last"], 0.7382)


def test_good_agents_not_always_better_than_uniform_agents(meas):
    rows = {(r["ql"], r["qh"], r["share"]): r for r in V.types_rows(meas)}
    a, b = rows[(0.7, 0.95, 0.1)], rows[(0.6, 0.8, 0.1)]
    assert close(a["last"], 0.8631) and a["last"] < a["same_last"]
    assert close(a["same_last"], 0.8704) and close(b["last"], 0.7307) and close(b["same_last"], 0.7217) and b["last"] > b["same_last"]
    mixed = [r for r in rows.values() if 0 < r["share"] < 1]
    assert (sum(r["last"] > r["same_last"] for r in mixed), sum(r["last"] < r["same_last"] for r in mixed), len(mixed)) == (10, 2, 12)


# --- E8: Konformität -------------------------------------------------------------------------------------------------------------------------
def test_conformity_locks_learning_at_cost_one_half():
    rows = {(r["c"], r["kappa"]): r for r in V.e8_rows(0.7)}
    assert close(rows[(0.5, 0.0)]["last"], 0.8440) and close(rows[(0.5, -0.05)]["last"], 0.8440) and close(rows[(0.5, -0.2)]["last"], 0.8740)
    for kappa in (0.02, 0.05, 0.1, 0.2, 0.4):
        r = rows[(0.5, kappa)]
        assert close(r["last"], 0.7) and close(r["mean"], 0.7) and close(r["herd_wrong"], 0.3)
    for kappa in (0.02, 0.05):
        assert close(rows[(0.55, kappa)]["last"], rows[(0.55, 0.0)]["last"]) and close(rows[(0.55, 0.0)]["last"], 0.7532)
    assert close(rows[(0.55, 0.1)]["last"], 0.7) and close(rows[(0.55, -0.2)]["last"], 0.8647)


def test_conformity_everyone_repeats_the_first_agents_action():
    eq = EN.solve(8, 0.7, 0.5, 0.5, M.TIE_OWN, 0.1)
    assert (eq.actions == eq.actions[:, [0]]).all()
    eq0 = EN.solve(8, 0.7, 0.5, 0.5, M.TIE_OWN, 0.0)
    assert not (eq0.actions == eq0.actions[:, [0]]).all()


# --- Presets: jede Zahl der Hilfetexte -------------------------------------------------------------------------------------------------------
def test_preset_help_numbers():
    h = C.PRESET_HELP
    std = V.analyse_chain(S.settings_of_preset("Standard (q = 0,7, 40 Betriebe)"))
    assert V.pct(std.summary.false_H) == "15,5 %" and V.de(std.summary.informative_agents) == "3,45" and V.pct(std.summary.acc[-1]) == "84,5 %" and V.pct(std.majority_n) == "99,6 %"
    for text in ("15,5 %", "3,45", "84,5 %", "99,6 %"):
        assert text in h["Standard (q = 0,7, 40 Betriebe)"]
    two = V.analyse_chain(S.settings_of_preset("Zwei Gleiche entscheiden"))
    assert two.settings.n == 6 and V.pct(two.summary.acc[2]) == "78,4 %" and V.de(two.summary.informative_agents) == "3,19"
    assert "78,4 %" in h["Zwei Gleiche entscheiden"] and "3,19" in h["Zwei Gleiche entscheiden"]
    dear = V.analyse_chain(S.settings_of_preset("Teures Format"))
    assert (V.pct(dear.summary.false_H), V.pct(dear.summary.false_L)) == ("38,0 %", "11,4 %")
    assert all(x in h["Teures Format"] for x in ("38,0 %", "15,5 %", "11,4 %"))
    hint = V.analyse_chain(S.settings_of_preset("Hinweis von außen"))
    assert (hint.settings.qp, hint.settings.hint) == (0.8, 11) and V.pct(hint.summary.acc[-1]) == "90,1 %" and V.pct(std.summary.acc[-1]) == "84,5 %"
    assert "90,1 %" in h["Hinweis von außen"] and "84,5 %" in h["Hinweis von außen"]
    price = V.analyse_chain(S.settings_of_preset("Preis folgt der Meinung"))
    assert V.pct(price.summary.acc[-1]) == "70,0 %" and V.pct(float(CH.observer_accuracy(40, F(7, 10), HALF, HALF, M.TIE_OWN, True))) == "99,6 %"
    assert V.pct(float(CH.observer_accuracy(40, F(7, 10), HALF, HALF, M.TIE_OWN, False))) == "84,5 %"
    assert all(x in h["Preis folgt der Meinung"] for x in ("70,0 %", "99,6 %", "84,5 %"))
    ring = V.analyse_net(S.settings_of_preset("Nur Nachbarn sehen"))
    assert (ring.n, ring.structures) == (16, 8) and V.pct(ring.measures["last"]) == "78,4 %" and V.pct(ring.measures_all["last"]) == "84,4 %" and V.pct(ring.measures_none["last"]) == "70,0 %"
    assert V.pct(ring.measures["herd_wrong"]) == "0,3 %" and V.pct(ring.measures_all["herd_wrong"]) == "15,5 %"
    assert all(x in h["Nur Nachbarn sehen"] for x in ("78,4 %", "84,4 %", "70,0 %", "0,3 %", "15,5 %"))
    good = V.analyse_net(S.settings_of_preset("Gute Berater"))
    plain = EN.accuracy(EN.solve(10, 0.6))[-1]
    assert good.n == 10 and V.pct(good.measures["last"]) == "86,9 %" and V.pct(float(plain)) == "68,7 %"
    assert "86,9 %" in h["Gute Berater"] and "68,7 %" in h["Gute Berater"]
    conf = V.analyse_net(S.settings_of_preset("Konformität"))
    assert V.pct(conf.measures["last"]) == "70,0 %" and V.pct(float(EN.accuracy(EN.solve(14, 0.7))[-1])) == "84,4 %"
    assert "70,0 %" in h["Konformität"] and "84,4 %" in h["Konformität"]


def test_the_standard_world_is_a_wrong_or_right_cascade_like_the_text_says():
    """Einzelne Welt des Standard-Presets (Seed 35): Format gut, Kaskade ab Betrieb 5, zum Übernehmen, also richtig. Nur eine Welt, kein Befund."""
    w = V.analyse_chain(S.settings_of_preset("Standard (q = 0,7, 40 Betriebe)")).world
    assert (w.theta, w.cascade_start, w.actions[-1]) == ("H", 5, 1)


def test_measurement_file_has_all_cells(meas):
    fam = [c["spec"]["family"] for c in meas["cells"]]
    assert {f: fam.count(f) for f in set(fam)} == {"sim": 40, "net": 45, "scale": 8, "types": 18} and len(meas["cells"]) == 111


# --- README ------------------------------------------------------------------------------------------------------------------------------------
def _readme() -> str:
    return (V.XP.ROOT / "README.md").read_text(encoding="utf-8")


def test_readme_tables_are_the_app_tables(meas):
    for name, rows in V.readme_tables(meas).items():
        assert V.md_table(rows) in _readme(), name


def test_readme_names_the_pinned_numbers():
    must = ["40,1 / 30,8 / 15,5 / 5,9 / 1,2 %", "3,96 / 3,85 / 3,45 / 2,94 / 2,44", "96,1 bis 97,6 %", "4,96 / 4,85 / 4,45 / 3,94 / 3,44", "59,9 / 69,2 / 84,5 / 94,1 / 98,8 %",
            "84,4 / 97,9 / 100,0 / 100,0 / 100,0 %", "zwischen der Mehrheit von 5 und 7", "um 8,4 Punkte", "59,4 / 68,3 / 83,2 / 93,1 / 98,2 %", "15,5 %, Münze 24,7 %, ablehnen 38,0 %",
            "4,7 / 15,5 / 40,9 %", "0,70 bis 0,927", "83,7 / 90,1 / 96,7 / 99,6 %", "81,9 / 84,0 / 84,5 / 84,5 %", "bis 3,8 · 10⁻²", "78,4 % gegen 84,4 %", "0,3 % statt 15,5 %",
            "68,7 auf 79,6 und 86,9 %", "in 10 von 12 gemischten Zeilen höher, in 2 niedriger", "84,4 %", "75,3 %", "8/65", "20/27"]
    for text in must:
        assert text in _readme(), text
