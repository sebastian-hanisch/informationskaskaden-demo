"""Auswertung: Ansichten (Kette, kleine Gruppe), Zeilen der Experimente und Verdikte als reine Funktionen (Art, Text).

Jedes Verdikt bekommt Zeilen, nicht Seeds (tests/test_verdicts.py prüft Schwellen und jede Zahl im Text an handgesetzten Zeilen). Zahlen im Text kommen aus der Rechnung, nie von Hand."""

from __future__ import annotations

import math
from dataclasses import dataclass
from fractions import Fraction

import numpy as np

import ikd_chain as CH
import ikd_constants as C
import ikd_enum as EN
import ikd_experiments as XP
import ikd_formulas as FO
import ikd_model as M
import ikd_network as NW
import ikd_scenario as S
import ikd_sim as SIM

HALF = Fraction(1, 2)


# --- Formatierung ---------------------------------------------------------------------------------------------------------------------------
def de(x: float, nd: int = 2) -> str:
    """Zahl mit Dezimalkomma."""
    return f"{x:.{nd}f}".replace(".", ",")


def pct(x: float, nd: int = 1) -> str:
    """Anteil (0 bis 1) als Prozentzahl mit Dezimalkomma."""
    return de(100.0 * x, nd) + " %"


def thousands(x: int) -> str:
    return f"{x:,}".replace(",", ".")


def sci(x: float) -> str:
    """Kleine Abweichung als Zehnerpotenz: 4,2·10⁻¹⁴; null als 0."""
    if x == 0:
        return "0"
    exp = math.floor(math.log10(abs(x)))
    mant = x / 10 ** exp
    sup = str(exp).replace("-", "⁻").translate(str.maketrans("0123456789", "⁰¹²³⁴⁵⁶⁷⁸⁹"))
    return f"{de(mant, 1)}·10{sup}"


def kind_label(kind: str, k: int) -> str:
    if kind == NW.OBS_WINDOW:
        return f"Fenster {k}"
    if kind == NW.OBS_RANDOM:
        return f"Zufallsauswahl {k}"
    return kind


# --- Hauptansicht: Kette --------------------------------------------------------------------------------------------------------------------
@dataclass(frozen=True)
class ChainView:
    settings: S.Settings
    summary: CH.Summary
    sim: SIM.SimResult
    world: SIM.World
    majority_n: float            # Mehrheit von n unabhängigen Signalen (gleiche Güte)
    majority_curve: tuple[float, ...]   # Mehrheit von 1 bis n Signalen


def analyse_chain(s: S.Settings) -> ChainView:
    q, pH, c = M.dec(s.q), M.dec(s.pH), M.dec(s.c)
    follows = S.price_follows(s)
    summary = CH.summary(s.n, q, pH, c, s.tie, follows, S.hint_of(s))
    sim = SIM.simulate(s.n, s.q, s.runs, XP.seed_of(f"sim|{s.seed}"), s.pH, s.c, s.tie, follows, S.hint_float(s))
    world = SIM.one_world(s.n, q, pH, c, s.tie, follows, S.hint_of(s), XP.seed_of(f"world|{s.seed}"))
    curve = tuple(float(FO.majority(m, q)) for m in range(1, s.n + 1))
    return ChainView(s, summary, sim, world, curve[-1], curve)


def verdict_chain(view: ChainView) -> tuple[str, str]:
    s, sm = view.settings, view.summary
    n = s.n
    if S.price_follows(s):
        return "info", (f"Der Preis folgt der öffentlichen Meinung: jeder Betrieb übernimmt genau bei Signal h, jede Handlung verrät also sein Signal, und es entsteht keine Kaskade. "
                        f"Die Handlung des letzten Betriebs ist richtig mit {pct(sm.acc[-1])}, das ist die Güte eines einzelnen Signals; ein Beobachter aller {n} Handlungen läge bei {pct(view.majority_n)} (Mehrheit der {n} Signale).")
    if n == 1:
        return "info", f"Ein einzelner Betrieb hat keinen Vorgänger und folgt seinem Signal: richtig mit {pct(sm.acc[0])}."
    worst = max(sm.false_H, sm.false_L)
    kind = "warning" if worst >= 0.10 else "info"
    return kind, (f"Nach {n} Betrieben steht in {pct(sm.false_H)} der Welten mit gutem Format eine Kaskade zum Ablehnen und in {pct(sm.false_L)} der Welten mit schlechtem Format eine Kaskade zum Übernehmen "
                  f"(der nächste Betrieb handelt dann unabhängig von seinem Signal). Im Mittel nutzen nur {de(sm.informative_agents, 2)} der {n} Betriebe ihr Signal noch. "
                  f"Der letzte Betrieb liegt mit {pct(sm.acc[-1])} richtig; die Mehrheit von {n} unabhängigen Signalen läge bei {pct(view.majority_n)}.")


def verdict_three_ways(view: ChainView) -> tuple[str, str]:
    """Kette (exakt), Simulation und Aufzählung (bis n = 12) für die falsche Kaskade in H und die Richtigkeit des letzten Betriebs."""
    s, sm, sim = view.settings, view.summary, view.sim
    runs_h = max(sim.runs * s.pH, 1.0)
    p = sm.false_H
    se = math.sqrt(max(p * (1 - p), 1e-12) / runs_h)
    dev = abs(sim.false_H - p)
    ok = dev <= 4 * se
    return ("success" if ok else "warning"), (f"Falsche Kaskade in H: Kette (exakt) {pct(p, 2)}, Simulation mit {thousands(sim.runs)} Läufen {pct(sim.false_H, 2)} "
                                              f"(Abstand {de(dev * 100, 2)} Prozentpunkte, {de(dev / se if se else 0.0, 1)} Standardfehler).")


# --- Kleine Gruppe, exakt -------------------------------------------------------------------------------------------------------------------
@dataclass(frozen=True)
class NetView:
    settings: S.Settings
    n: int
    structures: int
    acc: np.ndarray              # Richtigkeit je Betrieb, gemittelt über die Strukturen
    acc_all: np.ndarray
    acc_none: np.ndarray
    measures: dict[str, float]
    measures_all: dict[str, float]
    measures_none: dict[str, float]
    coin_replaced: bool
    capped_n: bool
    capped_structs: bool


def _solve_mean(s: S.Settings, kind: str, structures: int, kappa: float, share: float) -> tuple[np.ndarray, dict[str, float]]:
    n, tie = S.net_n(s), S.net_tie(s)
    accs, ms = [], []
    for i in range(structures):
        obs = NW.build(kind, n, s.k_obs, XP.seed_of(f"net|{s.seed}|{kind}|{i}"))
        eq = EN.solve(n, s.q, s.pH, s.c, tie, kappa, obs, s.qg if share > 0 else None, share)
        accs.append(EN.accuracy(eq))
        ms.append(EN.measures(eq, min(5, n)))
    return np.mean(accs, axis=0), {k: float(np.mean([m[k] for m in ms])) for k in ms[0]}


def analyse_net(s: S.Settings) -> NetView:
    n = S.net_n(s)
    structs = S.n_structures(s)
    acc, ms = _solve_mean(s, s.obs, structs, s.kappa, s.share)
    if s.obs == NW.OBS_ALL:
        acc_all, ms_all = acc, ms
    else:
        acc_all, ms_all = _solve_mean(s, NW.OBS_ALL, 1, s.kappa, s.share)
    if s.obs == NW.OBS_NONE:
        acc_none, ms_none = acc, ms
    else:
        acc_none, ms_none = _solve_mean(s, NW.OBS_NONE, 1, s.kappa, s.share)
    return NetView(s, n, structs, acc, acc_all, acc_none, ms, ms_all, ms_none, s.tie == M.TIE_COIN, n < s.n_net,
                   s.obs in NW.RANDOM_KINDS and structs < s.n_struct)


def net_rows(view: NetView) -> list[dict]:
    rows = []
    for label, m in ((f"gewählt: {kind_label(view.settings.obs, view.settings.k_obs)}", view.measures), ("alle Vorgänger", view.measures_all), ("keine Beobachtung", view.measures_none)):
        rows.append({"Beobachtung": label, "Richtigkeit letzter Betrieb": pct(m["last"], 2), "Mittel zweite Hälfte": pct(m["late"], 2), "Mittel aller": pct(m["mean"], 2),
                     "letzte fünf alle richtig": pct(m["herd_right"], 1), "letzte fünf alle falsch": pct(m["herd_wrong"], 1)})
    return rows


def verdict_net(view: NetView) -> tuple[str, str]:
    s, m, ma, mn = view.settings, view.measures, view.measures_all, view.measures_none
    base = (f"Mit {view.n} Betrieben, {kind_label(s.obs, s.k_obs)}: der letzte Betrieb liegt mit {pct(m['last'], 2)} richtig (alle Vorgänger sichtbar: {pct(ma['last'], 2)}, keine Beobachtung: {pct(mn['last'], 2)}); "
            f"die letzten fünf Betriebe handeln in {pct(m['herd_wrong'], 1)} der Welten alle falsch ({pct(ma['herd_wrong'], 1)} bei allen Vorgängern).")
    if s.kappa != 0:
        base += f" Konformitätsprämie κ = {de(s.kappa, 2)}."
    if s.share > 0:
        base += f" {pct(s.share, 0)} der Betriebe sind gut (Güte {de(s.qg, 2)})."
    kind = "info"
    if m["last"] < mn["last"] - 1e-9:
        kind = "warning"
        base += " Der letzte Betrieb liegt hier schlechter als ohne jede Beobachtung."
    return kind, base


# --- E1: Kette, Aufzählung, Simulation, Formel -----------------------------------------------------------------------------------------------
def e1_rows(runs: int, seed: int) -> list[dict]:
    rows = []
    for q in XP.Q_GRID:
        fq = M.dec(q)
        s40, s300 = CH.summary(40, fq, HALF, HALF), CH.summary(300, fq, HALF, HALF)
        s10 = CH.summary(10, fq, HALF, HALF)
        acc10 = EN.accuracy(EN.solve(10, q))
        sim = SIM.simulate(40, q, runs, XP.seed_of(f"e1|{seed}|{q}"))
        p = s40.false_H
        rows.append({"q": q, "formula": float(FO.false_cascade_limit(fq)), "chain40": p, "chain300_dev": abs(s300.false_H - float(FO.false_cascade_limit(fq))),
                     "enum_dev": float(max(abs(s10.acc[i] - acc10[i]) for i in range(10))), "sim": sim.false_H, "sim_se": math.sqrt(p * (1 - p) / (runs / 2)), "runs": runs})
    return rows


def e1_table(rows: list[dict]) -> list[dict]:
    return [{"Güte q": de(r["q"], 2), "Formel (n → ∞)": pct(r["formula"], 2), "Kette (n = 40)": pct(r["chain40"], 2), "Kette n = 300 minus Formel": sci(r["chain300_dev"]),
             "Aufzählung gegen Kette (n = 10)": sci(r["enum_dev"]), f"Simulation ({thousands(r['runs'])} Läufe)": pct(r["sim"], 2), "Abstand in Standardfehlern": de(abs(r["sim"] - r["chain40"]) / r["sim_se"], 1)} for r in rows]


def verdict_e1(rows: list[dict]) -> tuple[str, str]:
    m = len(rows)
    formula_ok = sum(r["chain300_dev"] < 1e-12 for r in rows)
    enum_ok = sum(r["enum_dev"] < 1e-12 for r in rows)
    sim_ok = sum(abs(r["sim"] - r["chain40"]) <= 4 * r["sim_se"] for r in rows)
    worst_formula = max(r["chain300_dev"] for r in rows)
    kind = "success" if formula_ok == enum_ok == sim_ok == m else "warning"
    return kind, (f"Kette und Formel stimmen in {formula_ok} von {m} Güten auf 10⁻¹² überein (größter Abstand {sci(worst_formula)}); Aufzählung und Kette in {enum_ok} von {m} (n = 10); "
                  f"die Simulation liegt in {sim_ok} von {m} Güten innerhalb von 4 Standardfehlern der Kette.")


# --- E2: gedeckelt gegen unabhängige Mehrheit --------------------------------------------------------------------------------------------------
E2_NS = (3, 5, 11, 21, 101)


def e2_rows(q: float) -> list[dict]:
    fq = M.dec(q)
    sm = CH.summary(101, fq, HALF, HALF)
    rows = []
    for m in E2_NS:
        rows.append({"n": m, "cascade": sm.acc[m - 1], "majority": float(FO.majority(m, fq))})
    return rows


def e2_cap_rows() -> list[dict]:
    rows = []
    for q in XP.Q_GRID:
        fq = M.dec(q)
        s101, s40 = CH.summary(101, fq, HALF, HALF), CH.summary(40, fq, HALF, HALF)
        lo, hi = FO.majority_bracket(s101.acc_exact[-1], fq)
        rows.append({"q": q, "cap": float(FO.cascade_cap(fq)), "cascade101": s101.acc[-1], "majority101": float(FO.majority(101, fq)), "informative101": s101.informative_agents,
                     "unused": 1 - s101.informative_agents / 101, "bracket": (lo, hi), "mean40": s40.mean_accuracy, "alone": q})
    return rows


def e2_table(rows: list[dict]) -> list[dict]:
    return [{"Betriebe n": r["n"], "n-ter Betrieb in der Kaskade": pct(r["cascade"], 2), "Mehrheit von n unabhängigen Signalen": pct(r["majority"], 2)} for r in rows]


def e2_cap_table(rows: list[dict]) -> list[dict]:
    return [{"Güte q": de(r["q"], 2), "Deckel q²/(q²+(1−q)²)": pct(r["cap"], 2), "101. Betrieb": pct(r["cascade101"], 2), "Mehrheit von 101": pct(r["majority101"], 2),
             "informative Betriebe von 101": de(r["informative101"], 3), "ungenutzte Signale": pct(r["unused"], 1), "entspricht der Mehrheit von …": f"{r['bracket'][0]} bis {r['bracket'][1]} Signalen",
             "Mittel der ersten 40": pct(r["mean40"], 2), "allein": pct(r["alone"], 0)} for r in rows]


def verdict_e2(rows: list[dict], cap_rows: list[dict]) -> tuple[str, str]:
    under = sum(r["cascade101"] <= r["cap"] + 1e-12 for r in cap_rows)
    over = sum(r["majority101"] > r["cascade101"] for r in cap_rows)
    last = rows[-1]
    return "info", (f"Beim {last['n']}. Betrieb liegt die Kaskade bei {pct(last['cascade'], 2)}, die Mehrheit von {last['n']} unabhängigen Signalen bei {pct(last['majority'], 2)}. "
                    f"Über die {len(cap_rows)} Güten der Tabelle bleibt der 101. Betrieb in {under} von {len(cap_rows)} Fällen unter dem Deckel, und die Mehrheit von 101 liegt in {over} von {len(cap_rows)} Fällen höher; "
                    f"ungenutzt bleiben {pct(min(r['unused'] for r in cap_rows), 1)} bis {pct(max(r['unused'] for r in cap_rows), 1)} der 101 Signale.")


# --- E3: Gleichstand, Kosten, Vorwissen --------------------------------------------------------------------------------------------------------
def e3_tie_rows(q: float, c: float, pH: float, n: int) -> list[dict]:
    rows = []
    for tie in M.TIES:
        sm = CH.summary(n, M.dec(q), M.dec(pH), M.dec(c), tie)
        rows.append({"tie": tie, "false_H": sm.false_H, "false_L": sm.false_L, "mean": sm.mean_accuracy, "informative": sm.informative_agents})
    return rows


def e3_cost_rows(q: float, n: int = 40) -> list[dict]:
    rows = []
    for c in (0.3, 0.5, 0.7):
        sm = CH.summary(n, M.dec(q), HALF, M.dec(c))
        rows.append({"c": c, "false_H": sm.false_H, "false_L": sm.false_L, "mean": sm.mean_accuracy})
    return rows


def e3_prior_rows(q: float = 0.6, n: int = 40) -> list[dict]:
    rows = []
    for pH in (0.3, 0.4, 0.5, 0.6, 0.7):
        sm = CH.summary(n, M.dec(q), M.dec(pH), HALF)
        rows.append({"pH": pH, "false_H": sm.false_H, "false_L": sm.false_L, "mean": sm.mean_accuracy})
    return rows


def e3_weak_rows(q: float = 0.6, n: int = 40) -> list[dict]:
    rows = []
    for c in (0.3, 0.4, 0.5, 0.6, 0.7):
        sm = CH.summary(n, M.dec(q), HALF, M.dec(c))
        rows.append({"c": c, "informative": sm.informative_agents, "mean": sm.mean_accuracy})
    return rows


def e3_tie_table(rows: list[dict]) -> list[dict]:
    return [{"Gleichstandsregel": r["tie"], "falsche Kaskade bei gutem Format": pct(r["false_H"], 2), "falsche Kaskade bei schlechtem Format": pct(r["false_L"], 2),
             "Mittel der Richtigkeit": pct(r["mean"], 2), "informative Betriebe": de(r["informative"], 3)} for r in rows]


def e3_cost_table(rows: list[dict]) -> list[dict]:
    return [{"Kosten c": de(r["c"], 1), "falsche Kaskade bei gutem Format (nie übernommen)": pct(r["false_H"], 2), "falsche Kaskade bei schlechtem Format (übernommen)": pct(r["false_L"], 2),
             "Mittel der Richtigkeit": pct(r["mean"], 2)} for r in rows]


def e3_prior_table(rows: list[dict]) -> list[dict]:
    return [{"Vorwissen P(H)": de(r["pH"], 1), "falsche Kaskade bei gutem Format": pct(r["false_H"], 2), "falsche Kaskade bei schlechtem Format": pct(r["false_L"], 2), "Mittel der Richtigkeit": pct(r["mean"], 2)} for r in rows]


def e3_weak_table(rows: list[dict]) -> list[dict]:
    return [{"Kosten c": de(r["c"], 1), "informative Betriebe": de(r["informative"], 3), "Mittel der Richtigkeit": pct(r["mean"], 2)} for r in rows]


def verdict_e3(tie_rows: list[dict]) -> tuple[str, str]:
    lo = min(tie_rows, key=lambda r: r["false_H"])
    hi = max(tie_rows, key=lambda r: r["false_H"])
    return "warning", (f"Die Gleichstandsregel verschiebt die falsche Kaskade bei gutem Format von {pct(lo['false_H'], 2)} („{lo['tie']}“) bis {pct(hi['false_H'], 2)} („{hi['tie']}“) "
                       f"und die informativen Betriebe von {de(min(r['informative'] for r in tie_rows), 2)} bis {de(max(r['informative'] for r in tie_rows), 2)}; die Aussage hängt an einer Konvention, "
                       f"die in der Literatur verschieden gesetzt wird (Easley und Kleinberg: eigenes Signal; die Übersicht von Bikhchandani u. a. 2021: Münze).")


def verdict_e3_cost(cost_rows: list[dict], weak_rows: list[dict]) -> tuple[str, str]:
    lo, hi = cost_rows[0], cost_rows[-1]
    zero = [r for r in weak_rows if r["informative"] == 0]
    zero_txt = (f"Bei Güte 0,6 hat ein Aufwand von c = {' und '.join(de(r['c'], 1) for r in zero)} die Kaskade ab dem ersten Betrieb (informative Betriebe 0, Richtigkeit {pct(zero[0]['mean'], 1)})."
                if zero else "In den gezeigten Kosten bei Güte 0,6 hat keine Zeile eine Kaskade ab dem ersten Betrieb.")
    return "info", (f"Bei c = {de(lo['c'], 1)} endet eine falsche Kaskade bei gutem Format in {pct(lo['false_H'], 2)} der Welten, bei c = {de(hi['c'], 1)} in {pct(hi['false_H'], 2)}; "
                    f"bei schlechtem Format ist es umgekehrt ({pct(lo['false_L'], 2)} gegen {pct(hi['false_L'], 2)}). " + zero_txt)


# --- E4: öffentlicher Hinweis ------------------------------------------------------------------------------------------------------------------
HINT_T0, HINT_M = 10, 30
HINT_QPS = (0.55, 0.60, 0.70, 0.80, 0.90, 0.99)
HINT_PICKS = (1, 5, 30)


def hint_class(q: Fraction, qp: Fraction) -> str:
    lo, hi = FO.hint_window(q)
    if qp < lo:
        return "zu schwach: Kaskade bleibt"
    if qp <= hi:
        return "beendet die Kaskade"
    return "neue Kaskade nach oben"


def e4_rows(q: float) -> dict:
    """Bedingt auf eine falsche Kaskade nach HINT_T0 Betrieben (Zustand H): Richtigkeit des 1., 5. und 30. Betriebs danach, ohne und mit Hinweis; dazu unbedingt der Betrieb 40."""
    fq = M.dec(q)
    dist, _ = CH.run_chain(HINT_T0, fq, "H", HALF, HALF)
    wrong = {o: m for o, m in dist.items() if M.cascade_direction(*M.policy(o, fq, Fraction(1), M.TIE_OWN)) == "down"}
    mass = sum(wrong.values())
    start = {o: m / mass for o, m in wrong.items()}
    _, recs0 = CH.run_chain(HINT_M, fq, "H", HALF, HALF, start=start)
    base40 = CH.summary(40, fq, HALF, HALF).acc[-1]
    rows = []
    for qp in HINT_QPS:
        fqp = M.dec(qp)
        _, recs = CH.run_chain(HINT_M, fq, "H", HALF, HALF, start=CH.apply_hint(start, "H", fqp))
        uncond = CH.summary(40, fq, HALF, HALF, M.TIE_OWN, False, (HINT_T0 + 1, fqp)).acc[-1]
        rows.append({"qp": qp, "class": hint_class(fq, fqp), "picks": [float(recs[i - 1].p_correct) for i in HINT_PICKS], "uncond": uncond})
    lo, hi = FO.hint_window(fq)
    return {"q": q, "mass": float(mass), "limit": float(FO.false_cascade_limit(fq)), "without": [float(recs0[i - 1].p_correct) for i in HINT_PICKS], "base40": base40, "rows": rows, "lo": float(lo), "hi": float(hi)}


def e4_table(data: dict) -> list[dict]:
    out = [{"Hinweis qp": "kein Hinweis", "Wirkung": "–", **{f"Betrieb {i} danach": pct(v, 2) for i, v in zip(HINT_PICKS, data["without"])}, "Betrieb 40 unbedingt": pct(data["base40"], 2)}]
    for r in data["rows"]:
        out.append({"Hinweis qp": de(r["qp"], 2), "Wirkung": r["class"], **{f"Betrieb {i} danach": pct(v, 2) for i, v in zip(HINT_PICKS, r["picks"])}, "Betrieb 40 unbedingt": pct(r["uncond"], 2)})
    return out


def verdict_e4(data: dict) -> tuple[str, str]:
    rows = data["rows"]
    weak = [r for r in rows if r["class"].startswith("zu schwach")]
    end = [r for r in rows if r["class"].startswith("beendet")]
    new = [r for r in rows if r["class"].startswith("neue")]
    weak_zero = sum(all(v == 0.0 for v in r["picks"]) for r in weak)
    uncond_worse = sum(r["uncond"] < data["base40"] - 1e-12 for r in rows)
    return "info", (f"Bedingt auf eine falsche Kaskade nach {HINT_T0} Betrieben (Masse {pct(data['mass'], 1)} der Welten mit gutem Format) wirkt ein Hinweis erst ab der Güte qp = q = {de(data['lo'], 2)}: "
                    f"{len(weak)} Hinweise darunter lassen die Richtigkeit bei Null ({weak_zero} von {len(weak)} Zeilen an allen drei Stellen), {len(end)} beenden die Kaskade, wenn sie gegen ihre Richtung zeigen, {len(new)} oberhalb von qp = {de(data['hi'], 3)} "
                    f"setzen eine neue Kaskade in die Richtung des Hinweises. Unbedingt (beide Zustände, Betrieb 40) ist die Richtigkeit mit Hinweis in {uncond_worse} von {len(rows)} Zeilen kleiner als ohne ({pct(data['base40'], 2)}): "
                    f"ein schwacher Hinweis ist nicht neutral, er liegt auch falsch.")


# --- E5: Preis folgt der Meinung ------------------------------------------------------------------------------------------------------------------
E5_KS = (1, 2, 3, 5, 10, 20, 40)


def e5_rows(q: float) -> list[dict]:
    fq = M.dec(q)
    fixed, follows = CH.summary(40, fq, HALF, HALF), CH.summary(40, fq, HALF, HALF, M.TIE_OWN, True)
    rows = []
    for k in E5_KS:
        rows.append({"k": k, "act_fixed": fixed.acc[k - 1], "act_follows": follows.acc[k - 1],
                     "obs_fixed": float(CH.observer_accuracy(k, fq, HALF, HALF, M.TIE_OWN, False)), "obs_follows": float(CH.observer_accuracy(k, fq, HALF, HALF, M.TIE_OWN, True)),
                     "majority": float(FO.majority(k, fq))})
    return rows


def e5_table(rows: list[dict]) -> list[dict]:
    return [{"nach k Betrieben": r["k"], "Handlung, fester Preis": pct(r["act_fixed"], 2), "Handlung, Preis folgt": pct(r["act_follows"], 2), "Beobachter, fester Preis": pct(r["obs_fixed"], 2),
             "Beobachter, Preis folgt": pct(r["obs_follows"], 2), "Mehrheit von k Signalen": pct(r["majority"], 2)} for r in rows]


def verdict_e5(rows: list[dict]) -> tuple[str, str]:
    last = rows[-1]
    same = sum(abs(r["obs_follows"] - r["majority"]) < 1e-12 for r in rows)
    return "info", (f"Die Handlung jedes Betriebs bleibt bei Preis, der der Meinung folgt, so gut wie ein einzelnes Signal ({pct(last['act_follows'], 2)} beim {last['k']}. Betrieb gegen {pct(last['act_fixed'], 2)} bei festem Preis), "
                    f"aber ein Beobachter, der alle Handlungen sieht, liegt nach {last['k']} Betrieben bei {pct(last['obs_follows'], 2)} (fester Preis: {pct(last['obs_fixed'], 2)}). "
                    f"Der Beobachter bei folgendem Preis entspricht in {same} von {len(rows)} Zeilen genau der Mehrheit der k Signale: die Information steckt im Preis, nicht im Verhalten (Modellannahme: Preis = öffentliche Chance).")


# --- E6: Netz -----------------------------------------------------------------------------------------------------------------------------------
def net_meas_rows(meas: dict, q: float) -> list[dict]:
    rows = []
    for kind, k in XP.NET_FIXED + XP.NET_RANDOM:
        r = XP.find_cell(meas["cells"], family="net", q=q, kind=kind, k=k)["result"]
        rows.append({"label": kind_label(kind, k), "last": r["last"], "late": r["late"], "mean": r["mean"], "herd_wrong": r["herd_wrong"], "herd_right": r["herd_right"], "blocks": r["last"]["se"] > 0})
    return rows


def net_meas_table(rows: list[dict]) -> list[dict]:
    def cell(x, nd=2):
        return pct(x["mean"], nd) + (f" ± {de(100 * x['se'], 1)}" if x["se"] > 0 else "")
    return [{"Beobachtung": r["label"], "Richtigkeit letzter Betrieb": cell(r["last"]), "Mittel Betriebe 9 bis 16": cell(r["late"]), "letzte fünf alle falsch": cell(r["herd_wrong"], 1), "letzte fünf alle richtig": cell(r["herd_right"], 1)} for r in rows]


def scale_rows(meas: dict) -> list[dict]:
    rows = []
    for n in XP.SCALE_NS:
        ring = XP.find_cell(meas["cells"], family="scale", n=n, kind=NW.OBS_RING, k=0)["result"]
        everyone = XP.find_cell(meas["cells"], family="scale", n=n, kind=NW.OBS_ALL, k=0)["result"]
        rows.append({"n": n, "ring_late": ring["late"], "ring_wrong": ring["herd_wrong"], "all_late": everyone["late"]})
    return rows


def scale_table(rows: list[dict]) -> list[dict]:
    return [{"Betriebe n": r["n"], "Ring: Mittel zweite Hälfte": pct(r["ring_late"]["mean"], 2) + f" ± {de(100 * r['ring_late']['se'], 1)}", "Ring: letzte fünf alle falsch": pct(r["ring_wrong"]["mean"], 2),
             "alle Vorgänger: Mittel zweite Hälfte": pct(r["all_late"]["mean"], 2)} for r in rows]


def window_rows(q: float, n: int) -> list[dict]:
    """Live: Fenster 1 bis 5 gegen alle Vorgänger (Gleichstand eigenes Signal, Kosten ½, Vorwissen ½)."""
    ref = EN.accuracy(EN.solve(n, q))
    rows = []
    for k in range(1, C.K_OBS_MAX + 1):
        acc = EN.accuracy(EN.solve(n, q, 0.5, 0.5, M.TIE_OWN, 0.0, NW.window_obs(n, k)))
        rows.append({"k": k, "last": float(acc[-1]), "max_dev": float(np.max(np.abs(acc - ref))), "ref_last": float(ref[-1])})
    return rows


def window_table(rows: list[dict]) -> list[dict]:
    return [{"Fenster k": r["k"], "Richtigkeit letzter Betrieb": pct(r["last"], 2), "größter Abstand zu „alle Vorgänger“ (je Betrieb)": sci(r["max_dev"]) if r["max_dev"] > 0 else "0"} for r in rows]


def verdict_e6(rows: list[dict], scale: list[dict]) -> tuple[str, str]:
    by = {r["label"]: r for r in rows}
    ring, alle, keine = by[NW.OBS_RING], by[NW.OBS_ALL], by[NW.OBS_NONE]
    w1 = by["Fenster 1"]
    first, last = scale[0], scale[-1]
    return "info", (f"Bei Güte 0,7 bringt es kein Lernen, nur den unmittelbaren Vorgänger zu sehen (Richtigkeit des letzten Betriebs {pct(w1['last']['mean'], 2)}, wie ohne Beobachtung: {pct(keine['last']['mean'], 2)}; "
                    f"gilt mit der Gleichstandsregel „eigenes Signal“ und gleicher Güte). Im Ring liegt der letzte Betrieb bei {pct(ring['last']['mean'], 2)} (alle Vorgänger: {pct(alle['last']['mean'], 2)}), "
                    f"die letzten fünf handeln aber in {pct(ring['herd_wrong']['mean'], 2)} der Welten alle falsch gegen {pct(alle['herd_wrong']['mean'], 2)} bei allen Vorgängern. "
                    f"Im Ring bleibt das Mittel der zweiten Hälfte von n = {first['n']} bis n = {last['n']} zwischen {pct(min(r['ring_late']['mean'] for r in scale), 2)} und {pct(max(r['ring_late']['mean'] for r in scale), 2)}; über n = {last['n']} wird nichts behauptet.")


# --- E7: Betriebe verschiedener Güte ------------------------------------------------------------------------------------------------------------
def types_rows(meas: dict) -> list[dict]:
    rows = []
    for ql, qh in XP.TYPES_COMBOS:
        for share in XP.TYPES_SHARES:
            r = XP.find_cell(meas["cells"], family="types", ql=ql, qh=qh, share=share)["result"]
            rows.append({"ql": ql, "qh": qh, "share": share, "last": r["last"]["mean"], "herd_wrong": r["herd_wrong"]["mean"], "same_last": r["same_last"]["mean"], "q_mean": r["q_mean"]["mean"]})
    return rows


def types_live_row(q: float, qg: float, share: float, n: int = XP.TYPES_N) -> dict:
    eq = EN.solve(n, q, 0.5, 0.5, M.TIE_OWN, 0.0, None, qg if share > 0 else None, share)
    acc = EN.accuracy(eq)
    right, wrong = EN.herd_shares(eq, XP.TYPES_LAST)
    q_mean = (1 - M.dec(share)) * M.dec(q) + M.dec(share) * M.dec(qg)
    same = CH.summary(n, q_mean, HALF, HALF)
    return {"ql": q, "qh": qg, "share": share, "last": float(acc[-1]), "herd_wrong": wrong, "same_last": same.acc[-1], "q_mean": float(q_mean)}


def types_table(rows: list[dict]) -> list[dict]:
    return [{"Güte schlecht / gut": f"{de(r['ql'], 2)} / {de(r['qh'], 2)}", "Anteil guter Betriebe": pct(r["share"], 0), "Richtigkeit 10. Betrieb": pct(r["last"], 2), "letzte vier alle falsch": pct(r["herd_wrong"], 1),
             "gleichartige Betriebe, gleiche mittlere Güte": f"{pct(r['same_last'], 2)} (Güte {de(r['q_mean'], 3)})"} for r in rows]


def verdict_e7(rows: list[dict]) -> tuple[str, str]:
    mixed = [r for r in rows if 0 < r["share"] < 1]
    better = [r for r in mixed if r["last"] > r["same_last"] + 1e-12]
    worse = [r for r in mixed if r["last"] < r["same_last"] - 1e-12]
    first = rows[0]
    nxt = next(r for r in rows if r["ql"] == first["ql"] and r["qh"] == first["qh"] and r["share"] == 0.1)
    return "info", (f"Ein Anteil von 10 % guten Betrieben hebt die Richtigkeit des 10. Betriebs bei Güte {de(first['ql'], 1)} / {de(first['qh'], 1)} von {pct(first['last'], 2)} auf {pct(nxt['last'], 2)}. "
                    f"Gegenüber gleichartigen Betrieben mit derselben mittleren Güte liegt die gemischte Gruppe in {len(better)} von {len(mixed)} Zeilen mit gemischtem Anteil höher und in {len(worse)} niedriger: "
                    f"kein allgemeiner Vorteil der Mischung.")


# --- E8: Konformität (Messerkante) -----------------------------------------------------------------------------------------------------------
KAPPAS = (-0.2, -0.05, 0.0, 0.02, 0.05, 0.1, 0.2, 0.4)
E8_N = 14
E8_COSTS = (0.5, 0.55)


def e8_rows(q: float) -> list[dict]:
    rows = []
    for c in E8_COSTS:
        for kappa in KAPPAS:
            eq = EN.solve(E8_N, q, 0.5, c, M.TIE_OWN, kappa)
            acc = EN.accuracy(eq)
            right, wrong = EN.herd_shares(eq, 5)
            rows.append({"c": c, "kappa": kappa, "acc2": float(acc[1]), "last": float(acc[-1]), "mean": float(acc.mean()), "herd_wrong": wrong})
    return rows


def e8_table(rows: list[dict]) -> list[dict]:
    return [{"Kosten c": de(r["c"], 2), "κ": de(r["kappa"], 2), "Richtigkeit Betrieb 2": pct(r["acc2"], 2), "letzter Betrieb": pct(r["last"], 2), "Mittel aller": pct(r["mean"], 2), "letzte fünf alle falsch": pct(r["herd_wrong"], 1)} for r in rows]


def verdict_e8(rows: list[dict], q: float) -> tuple[str, str]:
    at_half = [r for r in rows if r["c"] == 0.5]
    zero = next(r for r in at_half if r["kappa"] == 0.0)
    positive = [r for r in at_half if r["kappa"] > 0]
    locked = [r for r in positive if abs(r["last"] - q) < 1e-9 and abs(r["mean"] - q) < 1e-9]
    at_055 = [r for r in rows if r["c"] == 0.55 and r["kappa"] > 0]
    unchanged = sum(abs(r["last"] - next(x for x in rows if x["c"] == 0.55 and x["kappa"] == 0.0)["last"]) < 1e-9 for r in at_055)
    return "warning", (f"Messerkante, nicht Regel: bei Kosten c = 0,50 steht jeder Betrieb nach einer Handlung genau auf der Schwelle; jede Prämie κ > 0 entscheidet diesen Gleichstand für das Folgen. "
                       f"Von {len(positive)} Prämien κ > 0 sperren {len(locked)} das Lernen (alle Betriebe richtig mit nur q = {de(q, 2)}), der letzte Betrieb liegt bei κ = 0 bei {pct(zero['last'], 2)}. "
                       f"Bei c = 0,55 ändern {unchanged} von {len(at_055)} Prämien κ > 0 den letzten Betrieb nicht (sie greifen erst ab einer Schwelle). Das gilt für diese eine Bonusform (κ · (2 · Anteil der Übernehmer − 1)).")


# --- Tabellen der README (dieselben Zeilenbauer wie in der App; tests/test_claims.py sucht sie als Text in der README) ----------------------------------
def md_table(rows: list[dict]) -> str:
    """Zeilen als Markdown-Tabelle."""
    head = list(rows[0])
    lines = ["| " + " | ".join(head) + " |", "|" + "|".join("---" for _ in head) + "|"]
    lines += ["| " + " | ".join(str(r[h]) for h in head) + " |" for r in rows]
    return "\n".join(lines)


README_RUNS, README_SEED = 20_000, 35


def readme_tables(meas: dict) -> dict[str, list[dict]]:
    """Alle Tabellen der README: Standardwerte der App (q = 0,7, c = ½, Vorwissen ½, Läufe 20.000, Zufalls-Seed 35)."""
    e4 = e4_rows(0.7)
    return {
        "e1": e1_table(e1_rows(README_RUNS, README_SEED)),
        "e2": e2_table(e2_rows(0.7)),
        "e2cap": e2_cap_table(e2_cap_rows()),
        "e3tie": e3_tie_table(e3_tie_rows(0.7, 0.5, 0.5, 40)),
        "e3cost": e3_cost_table(e3_cost_rows(0.7)),
        "e3prior": e3_prior_table(e3_prior_rows()),
        "e3weak": e3_weak_table(e3_weak_rows()),
        "e4": e4_table(e4),
        "e5": e5_table(e5_rows(0.7)),
        "e6": net_meas_table(net_meas_rows(meas, 0.7)),
        "scale": scale_table(scale_rows(meas)),
        "e7": types_table(types_rows(meas)),
        "e8": e8_table(e8_rows(0.7)),
    }
