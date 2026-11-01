"""Modell der Informationskaskade (Bikhchandani-Hirshleifer-Welch-Art): die kleinen Regeln, jede als eigene Funktion und in Brüchen (fractions), damit Gleichstände exakt erkannt werden.

Zwei Zustände: H (das neue Format spart Zeit) mit Vorwissen pH, L (es kostet Zeit). Jeder Betrieb hat ein privates Signal s mit P(s = h | H) = q und P(s = h | L) = 1 − q
(Probelauf der Güte q) und wählt nacheinander, ob er das neue Format A übernimmt oder beim alten B bleibt. Übernehmen bringt in H den Gewinn 1 − c, in L den Verlust c, Ablehnen 0:
Übernehmen lohnt sich genau dann, wenn P(H | Information) größer ist als c, in Chancen (Odds) o = P(H)/P(L): wenn o größer ist als die Schwelle k = c / (1 − c).
Die Betriebe sehen die Handlungen ihrer Vorgänger, nicht deren Signale; die öffentliche Chance o ändert sich nur durch Handlungen, die das Signal verraten.
Bayes-Akteure, Signale und Güte sind Modellannahmen, keine Aussage über echte Betriebe."""

from fractions import Fraction

TIE_OWN = "eigenes Signal"
TIE_COIN = "Münze"
TIE_REJECT = "ablehnen"
TIE_ADOPT = "übernehmen"
TIES = (TIE_OWN, TIE_COIN, TIE_REJECT, TIE_ADOPT)


def dec(x) -> Fraction:
    """Regler- oder Dezimalwert als exakter Bruch (0,7 wird 7/10, nicht der nächste Gleitkommawert)."""
    if isinstance(x, Fraction):
        return x
    return Fraction(str(round(float(x), 6)))


def signal_odds(q: Fraction) -> Fraction:
    """Chance eines Signals r = q / (1 − q): so viel mehr spricht ein Signal h für H als für L."""
    return q / (1 - q)


def cost_odds(c: Fraction) -> Fraction:
    """Schwelle k = c / (1 − c): oberhalb dieser Chance lohnt sich Übernehmen."""
    return c / (1 - c)


def adopt_probability(post_odds: Fraction, threshold_odds: Fraction, signal: int, tie: str) -> Fraction:
    """Wahrscheinlichkeit zu übernehmen: 1 über der Schwelle, 0 darunter, bei genauem Gleichstand die Gleichstandsregel (eigenes Signal / Münze / ablehnen / übernehmen)."""
    if post_odds > threshold_odds:
        return Fraction(1)
    if post_odds < threshold_odds:
        return Fraction(0)
    if tie == TIE_OWN:
        return Fraction(signal)
    if tie == TIE_COIN:
        return Fraction(1, 2)
    if tie == TIE_REJECT:
        return Fraction(0)
    if tie == TIE_ADOPT:
        return Fraction(1)
    raise ValueError(f"unbekannte Gleichstandsregel: {tie}")


def policy(o: Fraction, q: Fraction, k: Fraction, tie: str, price_follows: bool = False) -> tuple[Fraction, Fraction]:
    """(P(übernehmen | Signal h), P(übernehmen | Signal l)) bei öffentlicher Chance o.

    Fester Preis: Schwelle k. Preis folgt der Meinung: der Preis ist die öffentliche Chance selbst, die Schwelle also o (Modellannahme)."""
    r = signal_odds(q)
    threshold = o if price_follows else k
    return adopt_probability(o * r, threshold, 1, tie), adopt_probability(o / r, threshold, 0, tie)


def action_probabilities(q: Fraction, p_h: Fraction, p_l: Fraction) -> tuple[Fraction, Fraction]:
    """(P(Übernehmen | H), P(Übernehmen | L)) für einen Betrieb mit den Handlungsregeln (p_h, p_l)."""
    return q * p_h + (1 - q) * p_l, (1 - q) * p_h + q * p_l


def odds_after_action(o: Fraction, a_h: Fraction, a_l: Fraction, adopted: bool) -> Fraction:
    """Bayes-Schritt des Beobachters: die öffentliche Chance nach einer beobachteten Handlung (Verhältnis der Handlungswahrscheinlichkeiten)."""
    if adopted:
        return o * a_h / a_l
    return o * (1 - a_h) / (1 - a_l)


def is_informative(p_h: Fraction, p_l: Fraction) -> bool:
    """Eine Handlung trägt Information, wenn sie vom Signal abhängt; sonst steht der Betrieb in einer Kaskade (immer übernehmen oder immer ablehnen)."""
    return not (p_h == p_l and p_h in (0, 1))


def cascade_direction(p_h: Fraction, p_l: Fraction) -> str | None:
    """'up' (jeder übernimmt), 'down' (jeder lehnt ab) oder None (die Handlung hängt vom eigenen Signal ab)."""
    if p_h == p_l == 1:
        return "up"
    if p_h == p_l == 0:
        return "down"
    return None
