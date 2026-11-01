"""Verdikte an von Hand gesetzten Werten (DEMO-PLAYBOOK §12): jede Zahl im Text und jede Schwelle der Art steht hier. Ein Verdikt ist eine reine Funktion (Art, Text) und bekommt Zeilen, nicht Seeds."""

from dataclasses import replace

import numpy as np

import ikd_constants as C
import ikd_evaluation as V
import ikd_scenario as S


def _view(**changes):
    view = V.analyse_chain(S.Settings(runs=2000, **{**{"n": 40}, **changes}))
    return view


def test_formatting_helpers():
    assert V.de(3.14159, 2) == "3,14" and V.pct(0.1552) == "15,5 %" and V.pct(0.15517, 2) == "15,52 %" and V.thousands(20000) == "20.000"
    assert V.sci(4.2e-14) == "4,2·10⁻¹⁴" and V.sci(0) == "0" and V.sci(0.038) == "3,8·10⁻²"


def test_verdict_chain_threshold_is_inclusive_at_ten_percent():
    view = _view()
    for value, kind in ((0.10, "warning"), (0.0999, "info"), (0.5, "warning")):
        v = replace(view, summary=replace(view.summary, down_H=value, up_L=0.0))
        assert V.verdict_chain(v)[0] == kind
    v = replace(view, summary=replace(view.summary, down_H=0.0, up_L=0.10))
    assert V.verdict_chain(v)[0] == "warning"          # auch die andere Fehlerart zählt


def test_verdict_chain_names_every_number():
    view = _view()
    kind, text = V.verdict_chain(view)
    sm = view.summary
    assert V.pct(sm.false_H) in text and V.pct(sm.false_L) in text and V.de(sm.informative_agents, 2) in text and V.pct(sm.acc[-1]) in text and V.pct(view.majority_n) in text
    assert "15,5 %" in text and "3,45" in text and "84,5 %" in text and "99,6 %" in text and "40 Betriebe" in text


def test_verdict_chain_for_the_price_rule_and_for_one_agent():
    price = _view(price=C.PRICE_FOLLOWS)
    kind, text = V.verdict_chain(price)
    assert kind == "info" and "keine Kaskade" in text and "70,0 %" in text and "99,6 %" in text
    one = _view(n=1)
    kind, text = V.verdict_chain(one)
    assert kind == "info" and "keinen Vorgänger" in text and "70,0 %" in text


def test_verdict_three_ways_threshold_is_four_standard_errors():
    view = _view()
    runs_h = view.sim.runs * view.settings.pH
    p = view.summary.false_H
    se = (p * (1 - p) / runs_h) ** 0.5
    ok = V.verdict_three_ways(replace(view, sim=replace(view.sim, false_H=p + 3.9 * se)))
    bad = V.verdict_three_ways(replace(view, sim=replace(view.sim, false_H=p + 4.1 * se)))
    assert ok[0] == "success" and bad[0] == "warning" and "3,9 Standardfehler" in ok[1] and "4,1 Standardfehler" in bad[1]


def _e1_row(q, dev300=0.0, dev_enum=1e-15, sim=0.15, chain=0.15):
    return {"q": q, "formula": chain, "chain40": chain, "chain300_dev": dev300, "enum_dev": dev_enum, "sim": sim, "sim_se": 0.01, "runs": 1000}


def test_verdict_e1_counts_and_thresholds():
    rows = [_e1_row(0.6), _e1_row(0.7, sim=0.189), _e1_row(0.8)]          # Abstand 3,9 Standardfehler: innerhalb
    kind, text = V.verdict_e1(rows)
    assert kind == "success" and "3 von 3 Güten auf 10⁻¹²" in text and "3 von 3 Güten innerhalb von 4 Standardfehlern" in text
    kind, text = V.verdict_e1([_e1_row(0.6), _e1_row(0.7, sim=0.191), _e1_row(0.8, dev300=1e-9)])
    assert kind == "warning" and "2 von 3 Güten auf 10⁻¹²" in text and "2 von 3 Güten innerhalb" in text


def test_verdict_e2_counts():
    rows = [{"n": 3, "cascade": 0.784, "majority": 0.784}, {"n": 101, "cascade": 0.8448, "majority": 1.0}]
    cap = [{"q": 0.7, "cap": 0.8448, "cascade101": 0.8448, "majority101": 1.0, "unused": 0.966}, {"q": 0.9, "cap": 0.9878, "cascade101": 0.9878, "majority101": 1.0, "unused": 0.976},
           {"q": 0.6, "cap": 0.6923, "cascade101": 0.7, "majority101": 0.6, "unused": 0.961}]
    kind, text = V.verdict_e2(rows, cap)
    assert "Beim 101. Betrieb liegt die Kaskade bei 84,48 %" in text and "100,00 %" in text
    assert "in 2 von 3 Fällen unter dem Deckel" in text and "in 2 von 3 Fällen höher" in text and "96,1 % bis 97,6 %" in text


def test_verdict_e3_names_lowest_and_highest_tie_rule():
    rows = [{"tie": "a", "false_H": 0.2, "informative": 3.0}, {"tie": "b", "false_H": 0.38, "informative": 1.9}, {"tie": "c", "false_H": 0.11, "informative": 2.5}]
    kind, text = V.verdict_e3(rows)
    assert kind == "warning" and "von 11,00 % („c“) bis 38,00 % („b“)" in text and "von 1,90 bis 3,00" in text


def test_verdict_e3_cost_with_and_without_zero_rows():
    cost = [{"c": 0.3, "false_H": 0.0466, "false_L": 0.4086}, {"c": 0.7, "false_H": 0.4086, "false_L": 0.0466}]
    kind, text = V.verdict_e3_cost(cost, [{"c": 0.3, "informative": 0.0, "mean": 0.5}, {"c": 0.5, "informative": 3.8, "mean": 0.68}, {"c": 0.7, "informative": 0.0, "mean": 0.5}])
    assert "Bei c = 0,3 endet" in text and "4,66 %" in text and "bei c = 0,7 in 40,86 %" in text and "c = 0,3 und 0,7" in text and "50,0 %" in text
    kind, text = V.verdict_e3_cost(cost, [{"c": 0.5, "informative": 3.8, "mean": 0.68}])
    assert "keine Zeile" in text


def test_verdict_e4_classifies_rows():
    data = {"mass": 0.15, "lo": 0.7, "hi": 0.927, "base40": 0.8448, "rows": [
        {"qp": 0.55, "class": "zu schwach: Kaskade bleibt", "picks": [0.0, 0.0, 0.0], "uncond": 0.8438},
        {"qp": 0.7, "class": "beendet die Kaskade", "picks": [0.49, 0.38, 0.41], "uncond": 0.8966},
        {"qp": 0.99, "class": "neue Kaskade nach oben", "picks": [0.99, 0.99, 0.99], "uncond": 0.99}]}
    kind, text = V.verdict_e4(data)
    assert "Masse 15,0 %" in text and "1 Hinweise darunter lassen die Richtigkeit bei Null (1 von 1 Zeilen" in text and "1 beenden" in text and "oberhalb von qp = 0,927" in text
    assert "in 1 von 3 Zeilen kleiner als ohne (84,48 %)" in text


def test_verdict_e5_counts_equal_rows():
    rows = [{"k": 3, "act_fixed": 0.784, "act_follows": 0.7, "obs_fixed": 0.784, "obs_follows": 0.784, "majority": 0.784},
            {"k": 40, "act_fixed": 0.8448, "act_follows": 0.7, "obs_fixed": 0.8448, "obs_follows": 0.9957, "majority": 0.9957}]
    kind, text = V.verdict_e5(rows)
    assert "70,00 % beim 40. Betrieb gegen 84,48 %" in text and "99,57 %" in text and "in 2 von 2 Zeilen" in text
    rows[1]["majority"] = 0.9
    assert "in 1 von 2 Zeilen" in V.verdict_e5(rows)[1]


def _cell(mean, se=0.0):
    return {"mean": mean, "se": se}


def test_verdict_e6_reads_the_named_rows():
    def row(label, last, wrong):
        return {"label": label, "last": _cell(last), "herd_wrong": _cell(wrong), "late": _cell(last), "mean": _cell(last), "herd_right": _cell(0.5), "blocks": False}
    rows = [row("Fenster 1", 0.7, 0.002), row(NW_NONE, 0.7, 0.002), row("Ring", 0.784, 0.0034), row("alle Vorgänger", 0.8445, 0.1546)]
    scale = [{"n": 8, "ring_late": _cell(0.7525), "ring_wrong": _cell(0.0095), "all_late": _cell(0.8267)}, {"n": 20, "ring_late": _cell(0.7499), "ring_wrong": _cell(0.0025), "all_late": _cell(0.8442)}]
    kind, text = V.verdict_e6(rows, scale)
    assert "Bei Güte 0,7 bringt es kein Lernen, nur den unmittelbaren Vorgänger zu sehen" in text and "70,00 %" in text and "78,40 %" in text and "84,45 %" in text and "0,34 %" in text and "15,46 %" in text and "n = 8 bis n = 20 zwischen 74,99 % und 75,25 %" in text


NW_NONE = "keine Beobachtung"


def test_verdict_e7_counts_mixed_rows():
    rows = [{"ql": 0.6, "qh": 0.9, "share": 0.0, "last": 0.6874, "same_last": 0.6874}, {"ql": 0.6, "qh": 0.9, "share": 0.1, "last": 0.7957, "same_last": 0.7382},
            {"ql": 0.6, "qh": 0.9, "share": 0.2, "last": 0.70, "same_last": 0.75}, {"ql": 0.6, "qh": 0.9, "share": 1.0, "last": 0.9877, "same_last": 0.9877}]
    kind, text = V.verdict_e7(rows)
    assert "von 68,74 % auf 79,57 %" in text and "in 1 von 2 Zeilen mit gemischtem Anteil höher und in 1 niedriger" in text


def test_verdict_e8_counts_locked_rows():
    def r(c, kappa, last, mean):
        return {"c": c, "kappa": kappa, "acc2": 0.7, "last": last, "mean": mean, "herd_wrong": 0.3}
    rows = [r(0.5, 0.0, 0.844, 0.809), r(0.5, 0.05, 0.7, 0.7), r(0.5, 0.1, 0.7, 0.7), r(0.5, 0.2, 0.75, 0.72), r(0.55, 0.0, 0.7532, 0.74), r(0.55, 0.05, 0.7532, 0.74), r(0.55, 0.1, 0.7, 0.7)]
    kind, text = V.verdict_e8(rows, 0.7)
    assert kind == "warning" and "Von 3 Prämien κ > 0 sperren 2 das Lernen" in text and "bei κ = 0 bei 84,40 %" in text and "ändern 1 von 2 Prämien κ > 0 den letzten Betrieb nicht" in text


def test_verdict_net_flags_a_worse_than_none_case_and_names_options():
    view = V.analyse_net(S.Settings(part=C.PART_NET, n_net=6, obs="Ring", kappa=0.1))
    kind, text = V.verdict_net(view)
    assert "Mit 6 Betrieben, Ring" in text and "Konformitätsprämie κ = 0,10" in text
    worse = replace(view, measures={**view.measures, "last": view.measures_none["last"] - 0.01})
    assert V.verdict_net(worse)[0] == "warning" and "schlechter als ohne jede Beobachtung" in V.verdict_net(worse)[1]
    good = V.analyse_net(S.Settings(part=C.PART_NET, n_net=5, share=0.2, qg=0.9))
    assert "20 % der Betriebe sind gut (Güte 0,90)" in V.verdict_net(good)[1]


def test_net_rows_have_three_options():
    view = V.analyse_net(S.Settings(part=C.PART_NET, n_net=5))
    rows = V.net_rows(view)
    assert [r["Beobachtung"] for r in rows] == ["gewählt: alle Vorgänger", "alle Vorgänger", "keine Beobachtung"] and np.isfinite(view.acc).all()
