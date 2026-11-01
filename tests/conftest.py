"""Gemeinsame Fixtures: die Mini-Instanzen, an denen jede Einheit von Hand geprüft wird (DEMO-PLAYBOOK §1b). Alle Erwartungswerte stehen als Rechnung dabei."""

import sys
from fractions import Fraction as F
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))


@pytest.fixture
def hand_three():
    """q = 2/3, n = 3, Kosten ½, Vorwissen ½, Gleichstand eigenes Signal, Zustand H. Chance eines Signals r = 2.
    Betrieb 1: folgt seinem Signal, richtig mit 2/3. Nach Übernehmen ist die öffentliche Chance 2, nach Ablehnen ½.
    Betrieb 2: nach Übernehmen (Chance 2): Signal h → 4 > 1 übernehmen, Signal l → 1 = Gleichstand → eigenes Signal → ablehnen: er folgt seinem Signal, richtig mit 2/3.
    Vor Betrieb 3 steht in H: zweimal übernommen (2/3 · 2/3 = 4/9): Chance 4, Übernehmen-Kaskade; zweimal abgelehnt (1/3 · 1/3 = 1/9): Chance ¼, Ablehnen-Kaskade;
    gemischt (2 · 2/3 · 1/3 = 4/9): Chance 1 wie am Anfang, Betrieb 3 ist wieder informativ. Richtigkeit Betrieb 3 = 4/9 + 4/9 · 2/3 = 20/27."""
    return {"q": F(2, 3), "acc": (F(2, 3), F(2, 3), F(20, 27)), "up": F(4, 9), "down": F(1, 9), "open": F(4, 9)}


@pytest.fixture
def hand_formula():
    """Geschlossene Formel bei q = 2/3 (Kosten ½, Vorwissen ½): P(falsche Kaskade | H) = (1/3)² / ((2/3)² + (1/3)²) = (1/9) / (5/9) = 1/5."""
    return {"q": F(2, 3), "false_limit": F(1, 5), "cap": F(4, 5)}


@pytest.fixture
def hand_ruin():
    """q = 3/5, Kosten 2/5 (Schwelle k = 2/3), Vorwissen ½: r = 3/2. Informativ ist, wer mit Signal l höchstens und mit Signal h mindestens die Schwelle erreicht:
    Chance (3/2)^m mit m = d − 1 (Signal l) muss ≤ 2/3 = (3/2)^(−1) sein, also d ≤ 0 für den Übernehmen-Rand bei d = 1; das Ablehnen: (3/2)^(d+1) < 2/3 ⇔ d + 1 < −1 ⇔ d ≤ −3.
    Ränder d = −3 und d = 1, Start 0, Schritt +1 mit Wahrscheinlichkeit 3/5 in H. Spielerruin mit ρ = 2/3, Start 3 von 4: P(oben) = (1 − ρ³)/(1 − ρ⁴) = (19/27)/(65/81) = 57/65,
    also P(falsche Kaskade | H) = 8/65. Bei Chance 2/3 (m = −1) steht ein Betrieb genau auf der Schwelle."""
    return {"q": F(3, 5), "c": F(2, 5), "bounds": (-3, 1), "false": F(8, 65)}


@pytest.fixture
def hand_tie_rules():
    """q = 2/3, n = 2, Kosten ½, Vorwissen ½. Nach Übernehmen von Betrieb 1 ist die Chance 2, nach Ablehnen ½; Betrieb 2 steht dann bei Signal l bzw. h genau auf der Schwelle (Chance 1).
    Regel übernehmen: nach Übernehmen immer übernehmen (Kaskade); nach Ablehnen: Signal h → Gleichstand → übernehmen, Signal l → ablehnen: er folgt dem Signal.
      H: P(Betrieb 2 übernimmt) = 2/3 · 1 + 1/3 · 2/3 = 8/9. L: Betrieb 1 lehnt mit 2/3 ab; dann lehnt Betrieb 2 mit Signal l (2/3) ab: 4/9; Betrieb 1 übernimmt (1/3): Betrieb 2 übernimmt: falsch.
      Richtig in L: 2/3 · 2/3 = 4/9. Mittel (8/9 + 4/9)/2 = 2/3.
    Regel Münze: nach Übernehmen (Chance 2): Signal h → übernehmen, Signal l → Gleichstand → ½. Nach Ablehnen (Chance ½): Signal h → ½, Signal l → ablehnen.
      H: Betrieb 1 übernimmt mit 2/3: dann übernimmt Betrieb 2 mit 2/3 · 1 + 1/3 · ½ = 5/6; Betrieb 1 lehnt ab (1/3): Betrieb 2 übernimmt mit 2/3 · ½ = 1/3. Gesamt 2/3 · 5/6 + 1/3 · 1/3 = 2/3."""
    return {"q": F(2, 3), "adopt_H": F(8, 9), "adopt_correct_L": F(4, 9), "coin_H": F(2, 3)}


@pytest.fixture
def hand_price():
    """Preis folgt der Meinung (q = 7/10, Vorwissen ½): der Preis ist die öffentliche Chance, jeder übernimmt genau bei Signal h, jede Handlung verrät das Signal.
    Ein Beobachter nach 3 Betrieben liegt richtig, wenn die Mehrheit der drei Signale stimmt: 0,7³ + 3 · 0,7² · 0,3 = 0,343 + 0,441 = 0,784. Die Handlung jedes Betriebs bleibt richtig mit 0,7."""
    return {"q": F(7, 10), "observer3": F(784, 1000), "action": F(7, 10)}


@pytest.fixture
def hand_window_one():
    """Jeder sieht nur den unmittelbaren Vorgänger, Gleichstand eigenes Signal, gleiche Güte, Kosten ½, Vorwissen ½: Betrieb i sieht Handlung a von Betrieb i − 1 (= Signal des Vorgängers
    oder, bei Betrieb 2, dessen Signal), die Chance ist r^±1; mit eigenem Signal h gegen Handlung 'abgelehnt': r · r^−1 = 1 = Gleichstand → eigenes Signal. Also folgt jeder seinem Signal:
    Richtigkeit jedes Betriebs genau q."""
    return {"q": F(7, 10)}


@pytest.fixture
def hand_majority():
    """Mehrheit von 3 Signalen der Güte 7/10: 0,7³ + 3 · 0,7² · 0,3 = 0,343 + 0,441 = 0,784. Von 2 Signalen (Gleichstand zählt halb): 0,49 + ½ · 2 · 0,7 · 0,3 = 0,49 + 0,21 = 0,70."""
    return {"three": F(784, 1000), "two": F(7, 10)}
