"""Konstanten: Regler-Grenzen, Auswahllisten, Farben und Presets.

Rechenaufwand am Slider-Maximum (DEMO-PLAYBOOK §1c): Die Kette in Brüchen kostet O(n · Zustände) mit höchstens 2n + 1 Zuständen (Preis folgt der Meinung) bzw. wenigen Dutzend (fester Preis):
n = 100 rund 0,1 s, mit Preis-Regel rund 1 s (gemessen auf dem Entwicklungsrechner, nur Größenordnung). Die Simulation ist O(Läufe · n), 20 000 Läufe mit n = 40 rund 0,1 s.
Die Aufzählung ist O(2^n · n): n = 16 rund 0,1 s, n = 18 rund 0,7 s; mit zwei Güten je Betrieb O(4^n · n): n = 10 rund 1,2 s (Obergrenze TYPES_MAX_N, mehr braucht Gigabytes).
Die App rechnet die Aufzählung nur bis N_NET_MAX = 16; n = 20 steht nur in der vorgerechneten Reihe (data/measurements.json, rund 3 s je Struktur)."""

import ikd_model as M
import ikd_network as NW

# --- Regler: Modell -------------------------------------------------------------------------------------------------------------------------
Q_MIN, Q_MAX, DEFAULT_Q = 0.55, 0.95, 0.70           # Güte q des privaten Signals (Probelauf)
N_MIN, N_MAX, DEFAULT_N = 1, 100, 40                 # Zahl der Betriebe in der Kette
C_MIN, C_MAX, DEFAULT_C = 0.10, 0.90, 0.50           # Umstellungsaufwand c relativ zum Gewinn (Skala 0 bis 1)
PH_MIN, PH_MAX, DEFAULT_PH = 0.10, 0.90, 0.50        # Vorwissen P(H)
PRICE_FIXED = "fest"
PRICE_FOLLOWS = "folgt der Meinung"
PRICES = (PRICE_FIXED, PRICE_FOLLOWS)
# --- Regler: öffentlicher Hinweis -----------------------------------------------------------------------------------------------------------
QP_MIN, QP_MAX, DEFAULT_QP = 0.50, 0.99, 0.50        # Güte qp des Hinweises; 0,50 = kein Hinweis (ein Hinweis ohne Information)
HINT_MIN, HINT_MAX, DEFAULT_HINT = 2, 100, 11        # der Hinweis kommt vor dem Betrieb mit dieser Nummer
# --- Ansichten und Regler: kleine Gruppe ----------------------------------------------------------------------------------------------------
PART_CHAIN = "Kette: alle sehen alle Vorgänger"
PART_NET = "Kleine Gruppe, exakt"
PARTS = (PART_CHAIN, PART_NET)
N_NET_MIN, N_NET_MAX, DEFAULT_N_NET = 4, 16, 12      # Zahl der Betriebe in der Aufzählung (2^n Signalfolgen)
TYPES_MAX_N = 10                                     # mit zwei Güten je Betrieb 4^n Folgen: höchstens so viele Betriebe
K_OBS_MIN, K_OBS_MAX, DEFAULT_K_OBS = 1, 5, 2        # Fenster bzw. Zahl zufällig gesehener Vorgänger
STRUCT_MIN, STRUCT_MAX, DEFAULT_STRUCT = 1, 8, 8     # Zufallsstrukturen, über die gemittelt wird
SHARE_MIN, SHARE_MAX, DEFAULT_SHARE = 0.0, 0.5, 0.0  # Anteil guter Betriebe
QG_MIN, QG_MAX, DEFAULT_QG = 0.60, 0.99, 0.90        # Güte der guten Betriebe
KAPPA_MIN, KAPPA_MAX, DEFAULT_KAPPA = -0.20, 0.40, 0.0   # Konformitätsprämie κ
# --- Regler: Lauf ---------------------------------------------------------------------------------------------------------------------------
RUNS_MIN, RUNS_MAX, DEFAULT_RUNS = 1_000, 40_000, 20_000
SEED_MAX, DEFAULT_SEED = 999_999, 35

# --- Farben ---------------------------------------------------------------------------------------------------------------------------------
COLOR_ADOPT = "#2F6B65"        # Format A übernommen
COLOR_REJECT = "#C0762B"       # Format B beibehalten
COLOR_WRONG = "#d62728"
COLOR_LINE = "#4c78a8"
COLOR_GREY = "rgba(150,150,150,0.65)"

# --- Presets --------------------------------------------------------------------------------------------------------------------------------
BASE = {
    "part": PART_CHAIN, "q": DEFAULT_Q, "n": DEFAULT_N, "c": DEFAULT_C, "pH": DEFAULT_PH, "tie": M.TIE_OWN, "price": PRICE_FIXED,
    "qp": DEFAULT_QP, "hint": DEFAULT_HINT, "obs": NW.OBS_ALL, "k_obs": DEFAULT_K_OBS, "n_net": DEFAULT_N_NET, "n_struct": DEFAULT_STRUCT,
    "share": DEFAULT_SHARE, "qg": DEFAULT_QG, "kappa": DEFAULT_KAPPA, "runs": DEFAULT_RUNS, "seed": DEFAULT_SEED,
}
PRESETS = {
    "Standard (q = 0,7, 40 Betriebe)": dict(BASE),
    "Zwei Gleiche entscheiden": {**BASE, "n": 6},
    "Teures Format": {**BASE, "c": 0.60},
    "Hinweis von außen": {**BASE, "qp": 0.80},
    "Preis folgt der Meinung": {**BASE, "price": PRICE_FOLLOWS},
    "Nur Nachbarn sehen": {**BASE, "part": PART_NET, "obs": NW.OBS_RING, "n_net": 16},
    "Gute Berater": {**BASE, "part": PART_NET, "q": 0.60, "n_net": 10, "share": 0.20},
    "Konformität": {**BASE, "part": PART_NET, "n_net": 14, "kappa": 0.10},
}
# Hilfetexte: jede Zahl steht in tests/test_claims.py (gemessen mit dem Code der Demo, DEMO-PLAYBOOK §11a)
PRESET_HELP = {
    "Standard (q = 0,7, 40 Betriebe)": "Güte 0,7, Kosten ½, Vorwissen ½, Gleichstand eigenes Signal, 40 Betriebe. Exakt: in 15,5 % der Welten mit gutem Format steht am Ende eine Kaskade zum Ablehnen; im Mittel nutzen 3,45 der 40 Betriebe "
                                       "ihr Signal; der letzte Betrieb liegt bei 84,5 % (die Mehrheit von 40 unabhängigen Signalen läge bei 99,6 %).",
    "Zwei Gleiche entscheiden": "Nur 6 Betriebe. Die ersten beiden folgen ihrem Signal; haben sie gleich gehandelt, handelt der dritte in jedem Fall wie sie (Richtigkeit des 3. Betriebs 78,4 %). Im Mittel nutzen 3,19 der 6 Betriebe ihr Signal.",
    "Teures Format": "Kosten 0,6 statt ½: der Fehler kippt. Die Kaskade zum Ablehnen eines guten Formats steht in 38,0 % der Welten (bei Kosten ½: 15,5 %), die zum Übernehmen eines schlechten in 11,4 %.",
    "Hinweis von außen": "Ein allen bekannter Hinweis der Güte 0,8 vor Betrieb 11; er kann auch falsch liegen (die Welt zeigt ihn mit Richtung). Unbedingt liegt der 40. Betrieb mit Hinweis bei 90,1 % statt 84,5 % ohne. "
                         "Reiter 4 zeigt, ab welcher Güte ein Hinweis gegen die Richtung einer falschen Kaskade sie beendet.",
    "Preis folgt der Meinung": "Die Schwelle ist die öffentliche Chance: jeder übernimmt genau bei Signal h, jede Handlung verrät das Signal. Die Handlung jedes Betriebs ist richtig mit 70,0 %, ein Beobachter aller 40 Handlungen "
                               "liegt bei 99,6 % (fester Preis: 84,5 %).",
    "Nur Nachbarn sehen": "Ansicht „Kleine Gruppe“: 16 Betriebe im Ring, zufällige Reihenfolge, 8 Strukturen, Güte 0,7. Der letzte Betrieb liegt bei 78,4 % (alle Vorgänger sichtbar: 84,4 %, keine Beobachtung: 70,0 %); "
                          "die letzten fünf handeln in 0,3 % der Welten alle falsch (Stichprobe von 8 Strukturen, mit mehr Strukturen eher 0,4 %; alle Vorgänger: 15,5 %).",
    "Gute Berater": "Ansicht „Kleine Gruppe“: 10 Betriebe, 20 % gute mit Güte 0,9, die übrigen mit Güte 0,6. Der 10. Betrieb liegt bei 86,9 % gegen 68,7 % ohne gute Betriebe.",
    "Konformität": "Ansicht „Kleine Gruppe“: 14 Betriebe, κ = 0,1 bei Kosten ½. Jeder Betrieb folgt dem ersten und ist nur richtig mit 70,0 % (ohne Prämie liegt der letzte bei 84,4 %). Eine Messerkante, siehe Reiter 8.",
}
