"""Geschlossene Formeln und exakte Mehrheit: unabhängige Gegenrechnungen zur Kette (Fall: Gleichstand = eigenes Signal, fester Preis, kein Hinweis).

Die öffentliche Chance der Kaskade ist eine Irrfahrt mit zwei absorbierenden Rändern (wie die Grenzen eines sequentiellen Tests): die Differenz d = (Zahl der Signale h) − (Zahl der Signale l)
unter den Betrieben, die noch informativ handeln. Das gilt nur, solange jede informative Handlung das Signal vollständig verrät (Gleichstandsregel „eigenes Signal“)."""

from __future__ import annotations

import math
from fractions import Fraction

import ikd_model as M


def false_cascade_limit(q: Fraction) -> Fraction:
    """Grenzwert der Wahrscheinlichkeit einer falschen Kaskade (Vorwissen ½, Kosten ½, Gleichstand eigenes Signal): (1 − q)² / (q² + (1 − q)²)."""
    return (1 - q) ** 2 / (q ** 2 + (1 - q) ** 2)


def cascade_cap(q: Fraction) -> Fraction:
    """Deckel der Richtigkeit eines Betriebs in der Kaskade (gleicher Fall): q² / (q² + (1 − q)²), also 1 − false_cascade_limit."""
    return q ** 2 / (q ** 2 + (1 - q) ** 2)


def ruin_bounds(q: Fraction, pH: Fraction, c: Fraction) -> tuple[int, int]:
    """Ränder (d_unten, d_oben) der Irrfahrt für Gleichstand „eigenes Signal“: bei d = d_oben übernimmt jeder (auch mit Signal l), bei d = d_unten lehnt jeder ab.

    Per Vergleich der Chancen o0 · r^m mit der Schwelle k, ohne Logarithmus (Gleichstände exakt): informativ ist, wer mit Signal l höchstens und mit Signal h mindestens die Schwelle erreicht."""
    r, o0, k = M.signal_odds(q), pH / (1 - pH), M.cost_odds(c)
    d_up = 0
    while not o0 * r ** (d_up - 1) > k:
        d_up += 1
    while o0 * r ** (d_up - 2) > k:
        d_up -= 1
    d_down = 0
    while not o0 * r ** (d_down + 1) < k:
        d_down -= 1
    while o0 * r ** (d_down + 2) < k:
        d_down += 1
    return d_down, d_up


def ruin_false_cascade(q: Fraction, pH: Fraction, c: Fraction) -> Fraction:
    """Spielerruin: Wahrscheinlichkeit in H, am unteren Rand (falsche Kaskade, alle lehnen ab) zu enden, statt am oberen; Schritt +1 mit Wahrscheinlichkeit q."""
    d_down, d_up = ruin_bounds(q, pH, c)
    if d_down >= 0:        # schon das Vorwissen allein hält jeden vom Übernehmen ab: Ablehnen-Kaskade vom ersten Betrieb an
        return Fraction(1)
    if d_up <= 0:          # das Vorwissen allein genügt zum Übernehmen: die Kaskade ist von Anfang an richtig
        return Fraction(0)
    rho = (1 - q) / q
    start, width = -d_down, d_up - d_down
    p_up = (1 - rho ** start) / (1 - rho ** width)
    return 1 - p_up


def hint_window(q: Fraction) -> tuple[Fraction, Fraction]:
    """Güten qp, zwischen denen ein öffentlicher Hinweis eine falsche Kaskade (c = ½, pH = ½, Gleichstand eigenes Signal) beendet: von qp = q bis qp = q³ / (q³ + (1 − q)³).
    Darunter ändert er nichts (Chance rp < r), darüber entsteht eine neue Kaskade in die Richtung des Hinweises (rp > r³)."""
    return q, q ** 3 / (q ** 3 + (1 - q) ** 3)


def majority(n: int, q: Fraction) -> Fraction:
    """Wahrscheinlichkeit, dass die Mehrheit von n unabhängigen Signalen der Güte q stimmt (bei Gleichstand zählt es halb)."""
    total = Fraction(0)
    for kk in range(n + 1):
        p = math.comb(n, kk) * q ** kk * (1 - q) ** (n - kk)
        if 2 * kk > n:
            total += p
        elif 2 * kk == n:
            total += p / 2
    return total


def majority_bracket(accuracy: Fraction, q: Fraction, m_max: int = 301) -> tuple[int, int]:
    """(a, a + 2): a ist die größte ungerade Zahl unabhängiger Signale, deren Mehrheit höchstens so gut ist wie `accuracy`; a = 0, wenn schon ein Signal besser ist.
    Der Betrieb liegt also zwischen der Mehrheit von a und von a + 2 Signalen (Mehrheit(a) ≤ Richtigkeit < Mehrheit(a + 2))."""
    best = 0
    for m in range(1, m_max + 1, 2):
        if majority(m, q) <= accuracy:
            best = m
        else:
            break
    return best, best + 2
