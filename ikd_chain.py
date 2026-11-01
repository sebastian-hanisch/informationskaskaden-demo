"""Die Kette: exakte Markovkette auf der öffentlichen Chance o, in Brüchen (Rechenweg 1 von dreien: Kette, Aufzählung `ikd_enum`, Simulation `ikd_sim`).

Die öffentliche Chance ändert sich nur durch Handlungen, die das Signal verraten; in einer Kaskade ändert sie sich nicht mehr. Verteilung der Chance o je Zustand (unter H bzw. L), ein Betrieb nach dem anderen.
Ein öffentlicher Hinweis (allen bekannt) der Güte qp vor Betrieb t verschiebt die Chance um den Faktor rp = qp / (1 − qp) nach oben (Hinweis +) oder unten (Hinweis −)."""

from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction

import ikd_model as M

Dist = dict[Fraction, Fraction]
THETAS = ("H", "L")


@dataclass(frozen=True)
class Record:
    """Was ein einzelner Betrieb in einem Zustand erlebt: Wahrscheinlichkeit richtig zu handeln und Masse der Zustände vor ihm, in denen schon eine Kaskade nach oben/unten läuft."""
    p_correct: Fraction
    up: Fraction
    down: Fraction


def _signal_prob(q: Fraction, theta: str) -> Fraction:
    return q if theta == "H" else 1 - q


def step_dist(dist: Dist, theta: str, q: Fraction, k: Fraction, tie: str, price_follows: bool = False) -> tuple[Dist, Record]:
    """Ein Betrieb: aus der Verteilung der öffentlichen Chance vor ihm die Verteilung danach, dazu seine Richtigkeit im Zustand theta."""
    new: Dist = {}
    p_correct = up = down = Fraction(0)
    ps = _signal_prob(q, theta)
    for o, mass in dist.items():
        p_h, p_l = M.policy(o, q, k, tie, price_follows)
        direction = M.cascade_direction(p_h, p_l)
        if direction == "up":
            up += mass
        elif direction == "down":
            down += mass
        a_h, a_l = M.action_probabilities(q, p_h, p_l)
        p_adopt = ps * p_h + (1 - ps) * p_l
        p_correct += mass * (p_adopt if theta == "H" else 1 - p_adopt)
        for adopted, p_act in ((True, p_adopt), (False, 1 - p_adopt)):
            if p_act == 0:
                continue
            o2 = M.odds_after_action(o, a_h, a_l, adopted)
            new[o2] = new.get(o2, Fraction(0)) + mass * p_act
    return new, Record(p_correct, up, down)


def apply_hint(dist: Dist, theta: str, qp: Fraction) -> Dist:
    """Öffentlicher Hinweis der Güte qp, allen bekannt: Chance mal rp (Hinweis +, Wahrscheinlichkeit qp unter H) oder durch rp (Hinweis −)."""
    rp = M.signal_odds(qp)
    p_plus = qp if theta == "H" else 1 - qp
    new: Dist = {}
    for o, mass in dist.items():
        for o2, p in ((o * rp, p_plus), (o / rp, 1 - p_plus)):
            if p == 0:
                continue
            new[o2] = new.get(o2, Fraction(0)) + mass * p
    return new


def start_dist(pH: Fraction) -> Dist:
    return {pH / (1 - pH): Fraction(1)}


def run_chain(n: int, q: Fraction, theta: str, pH: Fraction, c: Fraction, tie: str = M.TIE_OWN, price_follows: bool = False,
              hint: tuple[int, Fraction] | None = None, start: Dist | None = None) -> tuple[Dist, list[Record]]:
    """n Betriebe im Zustand theta. hint = (Position t, Güte qp): der Hinweis kommt vor Betrieb t (1 = vor dem ersten). start ersetzt das Vorwissen."""
    k = M.cost_odds(c)
    dist = start if start is not None else start_dist(pH)
    records: list[Record] = []
    for i in range(1, n + 1):
        if hint is not None and i == hint[0]:
            dist = apply_hint(dist, theta, hint[1])
        dist, rec = step_dist(dist, theta, q, k, tie, price_follows)
        records.append(rec)
    return dist, records


def cascade_mass(dist: Dist, q: Fraction, c: Fraction, tie: str, price_follows: bool = False) -> tuple[Fraction, Fraction]:
    """Masse der Zustände, in denen der NÄCHSTE Betrieb unabhängig von seinem Signal übernimmt (up) bzw. ablehnt (down)."""
    k = M.cost_odds(c)
    up = down = Fraction(0)
    for o, mass in dist.items():
        direction = M.cascade_direction(*M.policy(o, q, k, tie, price_follows))
        if direction == "up":
            up += mass
        elif direction == "down":
            down += mass
    return up, down


@dataclass(frozen=True)
class Summary:
    """Beide Zustände zusammen (gewichtet mit dem Vorwissen). Listen je Betrieb (Index 0 = erster Betrieb)."""
    n: int
    acc: tuple[float, ...]                 # Wahrscheinlichkeit, richtig zu handeln (übernehmen in H, ablehnen in L)
    acc_exact: tuple[Fraction, ...]
    acc_H: tuple[float, ...]
    acc_L: tuple[float, ...]
    informative: tuple[float, ...]         # Wahrscheinlichkeit, dass der Betrieb sein Signal noch nutzt (keine Kaskade vor ihm)
    informative_exact: tuple[Fraction, ...]
    up_H: float                            # nach n Betrieben: Masse, in der der nächste immer übernimmt / immer ablehnt, je Zustand
    down_H: float
    up_L: float
    down_L: float
    dist_H: Dist
    dist_L: Dist

    @property
    def false_H(self) -> float:
        """Falsche Kaskade in H: der nächste Betrieb lehnt unabhängig vom Signal ab, obwohl das Format gut ist."""
        return self.down_H

    @property
    def false_L(self) -> float:
        """Falsche Kaskade in L: der nächste Betrieb übernimmt unabhängig vom Signal, obwohl das Format schlecht ist."""
        return self.up_L

    @property
    def mean_accuracy(self) -> float:
        return sum(self.acc) / self.n

    @property
    def informative_agents(self) -> float:
        """Erwartete Zahl der Betriebe, die ihr Signal noch nutzen."""
        return sum(self.informative)


def summary(n: int, q: Fraction, pH: Fraction, c: Fraction, tie: str = M.TIE_OWN, price_follows: bool = False, hint: tuple[int, Fraction] | None = None) -> Summary:
    """Kette für beide Zustände, zusammengefasst."""
    per: dict[str, dict] = {}
    for theta in THETAS:
        dist, recs = run_chain(n, q, theta, pH, c, tie, price_follows, hint)
        up, down = cascade_mass(dist, q, c, tie, price_follows)
        per[theta] = {"dist": dist, "recs": recs, "up": up, "down": down}
    w = {"H": pH, "L": 1 - pH}
    acc = tuple(sum(w[t] * per[t]["recs"][i].p_correct for t in THETAS) for i in range(n))
    inf = tuple(sum(w[t] * (1 - per[t]["recs"][i].up - per[t]["recs"][i].down) for t in THETAS) for i in range(n))
    return Summary(
        n=n, acc=tuple(float(a) for a in acc), acc_exact=acc,
        acc_H=tuple(float(r.p_correct) for r in per["H"]["recs"]), acc_L=tuple(float(r.p_correct) for r in per["L"]["recs"]),
        informative=tuple(float(x) for x in inf), informative_exact=inf,
        up_H=float(per["H"]["up"]), down_H=float(per["H"]["down"]), up_L=float(per["L"]["up"]), down_L=float(per["L"]["down"]),
        dist_H=per["H"]["dist"], dist_L=per["L"]["dist"],
    )


def observer_accuracy(k: int, q: Fraction, pH: Fraction, c: Fraction, tie: str, price_follows: bool) -> Fraction:
    """Ein Beobachter, der die Handlungen der ersten k Betriebe sieht, urteilt nach der öffentlichen Chance (o > 1 für H, o < 1 für L, bei o = 1 zählt es halb).
    Rückgabe: Wahrscheinlichkeit, dass er richtig liegt, gewichtet mit dem Vorwissen."""
    total = Fraction(0)
    for theta, weight in (("H", pH), ("L", 1 - pH)):
        dist, _ = run_chain(k, q, theta, pH, c, tie, price_follows)
        for o, mass in dist.items():
            good = (o > 1) if theta == "H" else (o < 1)
            total += weight * mass * (1 if good else (Fraction(1, 2) if o == 1 else 0))
    return total
