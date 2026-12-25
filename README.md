# Informationskaskaden: folgen, was die Vorgänger getan haben – Streamlit-Demo

**[→ Demo live ausprobieren](https://sebastianhanisch-informationskaskaden-demo.streamlit.app/)**

Achtes Stück der Reihe **Koordinationsspiele** in der „Konzepte“-Reihe für die Website „Sebastian Hanisch – Operations Research und Machine Learning“ (dieses Stück ist zusätzlich aus dem Märkte-Plan herübergenommen). Vehikel: **Betriebe, die nacheinander** wählen, ob sie das neue Format **A** am Hub bündeln (übernehmen) oder beim alten **B** bleiben, und dabei **sehen, was ihre Vorgänger gewählt haben**, nicht warum. Jeder hat einen privaten Probelauf (Signal) der Güte q; Übernehmen bringt im guten Fall den Gewinn 1 − c, im schlechten den Verlust c, Ablehnen 0. Die Demo rechnet das Lehrbuchmodell der **Informationskaskade** (Bikhchandani, Hirshleifer, Welch 1992; Banerjee 1992) auf drei Wegen, **Kette in Brüchen, Aufzählung aller Signalfolgen und Simulation**, und fragt, wann Betriebe der Menge statt ihrem Signal folgen, wie viel Information der Vielen dabei verloren geht und was eine falsche Herde beendet.

## Einordnung: kein Koordinationsspiel im Auszahlungssinn

BHW ist **kein Koordinationsspiel im Auszahlungssinn**. Die Auszahlung eines Betriebs hängt vom Zustand der Welt ab, nicht von den Handlungen der anderen; es gibt keine strategische Komplementarität und je Gleichstandsregel ein eindeutiges Bayes-Gleichgewicht. „Mehrere Gleichgewichte“ der Reihe sind hier **mehrere Verläufe**: richtige oder falsche Kaskade, nach den ersten Handlungen entschieden. Das Stück steht trotzdem in der Reihe, weil Koordination hier durch **Information** entsteht, nicht durch Auszahlung: aus dem Beobachten wird eine Konvention, und sie kann falsch und trotzdem stabil sein. Die ersten Handlungen wirken wie die gemeinsame Vorgeschichte in `fokalpunkt-demo` (Stück 6); der Reiter „8 Konformität“ verbindet beides, indem die Auszahlung dort erstmals von den Handlungen anderer abhängt. **Bayes-Akteure, Signale und Güte sind Modellannahmen, keine Aussage über echte Betriebe.**

**Abgrenzung.** `vorabsignale-demo` (Stück 7): Worte vor dem Spiel, kostenlos und ohne Bindung; hier tragen **Taten** Information. `konventionswechsel-demo` (Stück 3): wie lange es dauert, eine Konvention durch Fehler zu verlassen; hier kann schon **ein öffentlicher Hinweis gegen die Richtung der Kaskade** sie beenden, die Zeitskalen sind **nicht** gemessen verglichen. `kaskaden-demo`: **gleiches Wort, anderes Thema**, nämlich lastbasierte Ausfälle und Ansteckung auf Netzen; hier geht es um Information und Entscheidung. `mehrheitsurteil-demo`: die Mehrheit **unabhängiger** Gutachter, also dieselben Signale ohne Beobachten (der statische Gegenpol); Reiter 2 rechnet beide Wege nebeneinander, und die Mehrheitswerte stimmen mit den dortigen Zahlen überein (11 / 101 / 1001 Gutachter bei Trefferquote 55 %: 63,3 / 84,4 / 99,9 %, laut README gelesen am 2026-11-01).

## Kernfrage

*Wann folgen Betriebe dem, was die Vorgänger getan haben, statt ihrem eigenen Signal, und was geht dabei an Information der Vielen verloren?*

## Befunde (gemessen, keine Behauptungen)

Alle Zahlen sind mit dem Code dieser Demo neu gemessen (exakt in Brüchen, durch Aufzählung oder in Bändern simuliert); die Zahlen der Vormessung (Wegwerfskripte im Einzelplan) sind **nicht** übernommen, Abweichungen stehen unter „Befunde und Korrekturen“. Standard, wenn nichts anderes steht: Güte q = 0,7, Kosten ½, Vorwissen ½, Gleichstand „eigenes Signal“, 40 Betriebe. „Falsche Kaskade“: nach n Betrieben handelt der nächste unabhängig von seinem Signal und liegt damit falsch (bei gutem Format: Ablehnen; bei schlechtem: Übernehmen).

| Frage | Befund | Test |
|---|---|---|
| Wie oft steht am Ende eine falsche Kaskade? | Bei Kosten ½, Vorwissen ½ und Gleichstand „eigenes Signal“ genau (1 − q)² / (q² + (1 − q)²): 40,1 / 30,8 / 15,5 / 5,9 / 1,2 % bei q = 0,55 / 0,6 / 0,7 / 0,8 / 0,9; die Kette mit 300 Betrieben weicht in Gleitkomma nicht ab; Spielerruin mit Rändern gegen die Kette in 45 Zellen unter 10⁻⁹ | `test_false_cascade_formula_values`, `test_closed_formula_equals_the_chain_for_many_agents`, `test_ruin_formula_equals_the_chain_on_a_grid` |
| Stimmen die drei Rechenwege? | Aufzählung gegen Kette auf 10⁻¹² in 120 Zellen (5 Güten × 3 Gleichstandsregeln × 4 Kosten × 2 Vorwissen, n = 9); beide gegen ein Bayes-Orakel in Brüchen über alle Pfade, das auch die Münze trägt (n ≤ 6); Simulation (4 Blöcke zu 20.000 Läufen) liegt bei der falschen Kaskade bei gutem Format in 40 von 40 Zellen innerhalb von 4 Standardfehlern der Kette (binomialer Standardfehler; für andere Kennzahlen wie das Mittel der Richtigkeit streuen 4 Blöcke zu unsicher für diese Marge) | `test_chain_equals_enumeration_on_the_whole_grid`, `test_chain_equals_slow_oracle_including_the_coin`, `test_simulation_cells_agree_with_the_chain` |
| Wie viele Betriebe nutzen ihr Signal? | Im Mittel 3,96 / 3,85 / 3,45 / 2,94 / 2,44 von 101 Betrieben bei q = 0,55 / 0,6 / 0,7 / 0,8 / 0,9, also **96,1 bis 97,6 % der Signale bleiben ungenutzt**; der erste Betrieb ohne Signalnutzung ist im Mittel Nummer 4,96 / 4,85 / 4,45 / 3,94 / 3,44 (immer „informative Betriebe + 1“, weil die Kaskade absorbierend ist) | `test_informative_agents_of_101`, `test_mean_first_cascade_agent_is_the_number_of_informative_agents_plus_one` |
| Ist die Kaskade gedeckelt? | Ja, bei q² / (q² + (1 − q)²): 59,9 / 69,2 / 84,5 / 94,1 / 98,8 %, bei q = 0,7 schon beim 21. Betrieb auf vier Stellen erreicht; die Mehrheit von 101 unabhängigen Signalen liegt bei 84,4 / 97,9 / 100,0 / 100,0 / 100,0 % (Tabelle E2) | `test_cap_and_majority_of_101`, `test_cap_is_reached_at_the_21st_agent_for_q_07` |
| Wie viele unabhängige Signale ist eine Kaskade wert? | Der 101. Betrieb liegt zwischen der Mehrheit von 5 und 7 Signalen (q = 0,55 bis 0,7) bzw. zwischen 3 und 5 (q = 0,8 und 0,9) | `test_majority_bracket_of_the_101st_agent` |
| Hilft Beobachten? | Dem Einzelnen hilft Beobachten stark, der Gesamtheit deutlich weniger als die Mehrheit unabhängiger Signale (83 gegen 100 % bei q = 0,7): Betrieb 1 und 2 sind so gut wie allein, Betrieb 3 ist bei q = 0,7 um 8,4 Punkte besser (mit Münze 4,2), das Mittel der ersten 40 liegt bei 59,4 / 68,3 / 83,2 / 93,1 / 98,2 % gegen 55 / 60 / 70 / 80 / 90 % allein | `test_mean_of_the_first_40_against_alone_and_first_two_agents` |
| Wie stark verschiebt die Gleichstandsregel die falsche Kaskade? | Bei q = 0,7: eigenes Signal 15,5 %, Münze 24,7 %, ablehnen 38,0 % (bei schlechtem Format 11,4 %), übernehmen 11,4 % (bei schlechtem Format 38,0 %); informative Betriebe 3,45 / 2,53 / 1,90 / 1,90 | `test_tie_rules_at_q_07`, `test_each_tie_rule_changes_the_false_cascade` |
| Was tun Kosten und Vorwissen? | Kosten 0,3 / 0,5 / 0,7: falsche Kaskade bei gutem Format 4,7 / 15,5 / 40,9 % (bei schlechtem Format umgekehrt). Bei Güte 0,6 und Kosten 0,3 oder 0,7 gibt es die Kaskade ab dem ersten Betrieb (Richtigkeit 50,0 %); bei Vorwissen 0,3 steht sie bei gutem Format in 100,0 % der Welten | `test_costs_at_q_07`, `test_cost_too_high_against_quality_at_q_06`, `test_prior_at_q_06` |
| Beendet ein öffentlicher Hinweis die Kaskade? | Nur ein Hinweis gegen die Richtung der Kaskade, ein bestätigender verfestigt sie. Bedingt auf eine falsche Kaskade beendet er sie im Fenster qp = q bis qp = q³ / (q³ + (1 − q)³) (bei q = 0,7: 0,70 bis 0,927): darunter bleibt die Richtigkeit bei 0, darüber entsteht eine neue Kaskade in Richtung des Hinweises. Unbedingt (beide Zustände, Betrieb 40) ist ein Hinweis, der schwächer ist als das private Signal, leicht schädlich (qp = 0,55 und 0,6: 84,38 und 84,40 % statt 84,48 %) | `test_hint_table_at_q_07`, `test_hint_unconditional_at_q_07`, `test_hint_window_at_q_06_and_08_by_exact_chain`, `test_hint_window_boundaries_by_exact_chain` |
| Rettet ein Preis, der der Meinung folgt, die Information? | Im Preis, nicht im Verhalten: die Handlung jedes Betriebs bleibt bei 70,0 %, ein Beobachter aller Handlungen liegt nach 5 / 10 / 20 / 40 Betrieben bei 83,7 / 90,1 / 96,7 / 99,6 % (fester Preis: 81,9 / 84,0 / 84,5 / 84,5 %), genau die Mehrheit der Signale | `test_price_follows_the_opinion`, `test_price_follows_hand_instance` |
| Genügt es, nur den Vorgänger zu sehen? | Nein: Fenster 1 und eine Zufallsauswahl von 1 geben keine Verbesserung gegenüber keiner Beobachtung (Richtigkeit genau q; gilt mit Gleichstand „eigenes Signal“ und gleicher Güte). Fenster 3, 4 und 5 geben bei n = 16 in 15 von 15 Zellen genau die Richtigkeit aller Vorgänger, Fenster 2 weicht bis 3,8 · 10⁻² ab (nicht bei Gleichstand „ablehnen“) | `test_window_one_and_random_one_give_no_learning`, `test_window_three_equals_all_predecessors_at_n_16` |
| Weniger sehen: besser oder schlechter? | In jeder der drei Güten (n = 16) haben Ring, Gitter, Zufallsauswahl 2 und 3 weniger falsche Herden **und** ein kleineres Mittel der zweiten Hälfte als bei allen Vorgängern; bei q = 0,7 liegt der letzte Betrieb im Ring bei 78,4 % gegen 84,4 %, und die letzten fünf handeln in 0,3 % statt 15,5 % der Welten alle falsch (Tabelle E6; ein Stichprobenwert aus 32 Strukturen, mit 500 Strukturen und in der Skala-Tabelle 0,4 %). **Gegen die Erwartung:** der letzte Betrieb allein liegt bei Stern, Zufallsgraph und Barabási–Albert (85,9 / 85,6 / 86,9 %, Stichprobe von 32 Strukturen, auf etwa ± 1 Punkt unsicher) um rund 1 bis 2 Punkte über „alle Vorgänger“, das Mittel der zweiten Hälfte (82,4 / 81,8 / 82,2 gegen 84,3 %) nicht; das Mittel ist das ehrlichere Maß | `test_thin_networks_at_q_07`, `test_last_agent_in_hub_networks_is_better_than_with_all_predecessors_but_the_mean_is_not` |
| Wächst der Ring mit der Gruppe? | Nein bis n = 20: Mittel der zweiten Hälfte zwischen 74,99 und 75,25 % bei n = 8, 12, 16, 20, während „alle Vorgänger“ von 82,7 auf 84,4 % wächst; über n = 20 wird nichts behauptet | `test_ring_scale_has_no_rise` |
| Lösen wenige gute Betriebe falsche Herden auf? | Bei Güte 0,6 / 0,9 hebt ein Anteil von 0 / 10 / 20 % guter Betriebe die Richtigkeit des 10. Betriebs von 68,7 auf 79,6 und 86,9 %; **nicht immer besser als gleichartige Betriebe** mit derselben mittleren Güte: in 10 von 12 gemischten Zeilen höher, in 2 niedriger | `test_good_agents_at_06_09`, `test_good_agents_not_always_better_than_uniform_agents` |
| Sperrt eine Konformitätsprämie das Lernen? | Bei Kosten ½: jedes getestete κ > 0 (0,02 bis 0,4) lässt alle Betriebe nur mit q richtig sein (70,0 %), der letzte liegt ohne Prämie bei 84,4 %. **Messerkante**: bei Kosten 0,55 greifen κ = 0,02 und 0,05 noch nicht (75,3 %), erst κ = 0,1 (70,0 %) | `test_conformity_locks_learning_at_cost_one_half`, `test_conformity_everyone_repeats_the_first_agents_action` |

### E1: falsche Kaskade bei gutem Format: Formel, Kette, Aufzählung, Simulation (Standard, 20.000 Läufe, Zufalls-Seed 35)

| Güte q | Formel (n → ∞) | Kette (n = 40) | Kette n = 300 minus Formel | Aufzählung gegen Kette (n = 10) | Simulation (20.000 Läufe) | Abstand in Standardfehlern |
|---|---|---|---|---|---|---|
| 0,55 | 40,10 % | 40,10 % | 0 | 1,4·10⁻¹⁵ | 39,99 % | 0,2 |
| 0,60 | 30,77 % | 30,77 % | 0 | 1,2·10⁻¹⁵ | 30,97 % | 0,4 |
| 0,70 | 15,52 % | 15,52 % | 0 | 1,2·10⁻¹⁵ | 15,45 % | 0,2 |
| 0,80 | 5,88 % | 5,88 % | 0 | 1,8·10⁻¹⁵ | 5,80 % | 0,3 |
| 0,90 | 1,22 % | 1,22 % | 0 | 8,9·10⁻¹⁶ | 1,37 % | 1,4 |

Von Hand (`tests/conftest.py`): bei q = 2/3 und drei Betrieben ist die Richtigkeit des dritten 20/27 (Kaskaden 4/9 und 1/9, offen 4/9); bei q = 3/5 und Kosten 2/5 ist die falsche Kaskade 8/65 (Spielerruin mit Rändern +1 und −3), Kette und Formel geben beide 8/65.

### E2: der n-te Betrieb gegen die Mehrheit von n unabhängigen Signalen (q = 0,7) und die Deckel

| Betriebe n | n-ter Betrieb in der Kaskade | Mehrheit von n unabhängigen Signalen |
|---|---|---|
| 3 | 78,40 % | 78,40 % |
| 5 | 81,93 % | 83,69 % |
| 11 | 84,29 % | 92,18 % |
| 21 | 84,48 % | 97,36 % |
| 101 | 84,48 % | 100,00 % |

| Güte q | Deckel q²/(q²+(1−q)²) | 101. Betrieb | Mehrheit von 101 | informative Betriebe von 101 | ungenutzte Signale | entspricht der Mehrheit von … | Mittel der ersten 40 | allein |
|---|---|---|---|---|---|---|---|---|
| 0,55 | 59,90 % | 59,90 % | 84,38 % | 3,960 | 96,1 % | 5 bis 7 Signalen | 59,42 % | 55 % |
| 0,60 | 69,23 % | 69,23 % | 97,91 % | 3,846 | 96,2 % | 5 bis 7 Signalen | 68,34 % | 60 % |
| 0,70 | 84,48 % | 84,48 % | 100,00 % | 3,448 | 96,6 % | 5 bis 7 Signalen | 83,23 % | 70 % |
| 0,80 | 94,12 % | 94,12 % | 100,00 % | 2,941 | 97,1 % | 3 bis 5 Signalen | 93,08 % | 80 % |
| 0,90 | 98,78 % | 98,78 % | 100,00 % | 2,439 | 97,6 % | 3 bis 5 Signalen | 98,25 % | 90 % |

Die 100,00 % der Mehrheit von 101 sind gerundet (bei q = 0,7: 99,9987 %). Die Spalte „entspricht der Mehrheit von …“ nennt die beiden ungeraden Signalzahlen, zwischen deren Mehrheiten der 101. Betrieb liegt (Mehrheit(a) ≤ Richtigkeit < Mehrheit(a + 2)).

### E3: Gleichstandsregel und Kosten (q = 0,7, 40 Betriebe), Vorwissen (q = 0,6), zu hohe Kosten

| Gleichstandsregel | falsche Kaskade bei gutem Format | falsche Kaskade bei schlechtem Format | Mittel der Richtigkeit | informative Betriebe |
|---|---|---|---|---|
| eigenes Signal | 15,52 % | 15,52 % | 83,23 % | 3,448 |
| Münze | 24,68 % | 24,68 % | 74,98 % | 2,532 |
| ablehnen | 37,97 % | 11,39 % | 74,98 % | 1,899 |
| übernehmen | 11,39 % | 37,97 % | 74,98 % | 1,899 |

| Kosten c | falsche Kaskade bei gutem Format (nie übernommen) | falsche Kaskade bei schlechtem Format (übernommen) | Mittel der Richtigkeit |
|---|---|---|---|
| 0,3 | 4,66 % | 40,86 % | 76,44 % |
| 0,5 | 15,52 % | 15,52 % | 83,23 % |
| 0,7 | 40,86 % | 4,66 % | 76,44 % |

Vorwissen (q = 0,6, Kosten ½, 40 Betriebe):

| Vorwissen P(H) | falsche Kaskade bei gutem Format | falsche Kaskade bei schlechtem Format | Mittel der Richtigkeit |
|---|---|---|---|
| 0,3 | 100,00 % | 0,00 % | 70,00 % |
| 0,4 | 58,46 % | 12,31 % | 68,57 % |
| 0,5 | 30,77 % | 30,77 % | 68,34 % |
| 0,6 | 12,31 % | 58,46 % | 68,57 % |
| 0,7 | 0,00 % | 100,00 % | 70,00 % |

Zu hohe Kosten gegen die Güte (q = 0,6, Vorwissen ½, 40 Betriebe):

| Kosten c | informative Betriebe | Mittel der Richtigkeit |
|---|---|---|
| 0,3 | 0,000 | 50,00 % |
| 0,4 | 2,923 | 64,06 % |
| 0,5 | 3,846 | 68,34 % |
| 0,6 | 2,923 | 64,06 % |
| 0,7 | 0,000 | 50,00 % |

### E4: öffentlicher Hinweis nach einer falschen Kaskade (q = 0,7)

Bedingt auf eine falsche Kaskade nach 10 Betrieben bei gutem Format (Masse 15,3 % der Welten, Grenzwert 15,5 %), Richtigkeit des 1., 5. und 30. Betriebs danach; die letzte Spalte ist unbedingt (beide Zustände, Hinweis vor Betrieb 11). Die Spalte „Wirkung“ meint einen Hinweis gegen die Richtung der Kaskade. Die Nullen der bedingten Spalten sind kein toter Zweig: dieselben Hinweise geben unbedingt 84,38 und 84,40 % statt 84,48 %.

| Hinweis qp | Wirkung | Betrieb 1 danach | Betrieb 5 danach | Betrieb 30 danach | Betrieb 40 unbedingt |
|---|---|---|---|---|---|
| kein Hinweis | – | 0,00 % | 0,00 % | 0,00 % | 84,48 % |
| 0,55 | zu schwach: Kaskade bleibt | 0,00 % | 0,00 % | 0,00 % | 84,38 % |
| 0,60 | zu schwach: Kaskade bleibt | 0,00 % | 0,00 % | 0,00 % | 84,40 % |
| 0,70 | beendet die Kaskade | 49,00 % | 38,42 % | 41,40 % | 89,66 % |
| 0,80 | beendet die Kaskade | 56,00 % | 49,90 % | 49,62 % | 90,12 % |
| 0,90 | beendet die Kaskade | 63,00 % | 79,01 % | 79,75 % | 93,60 % |
| 0,99 | neue Kaskade nach oben | 99,00 % | 99,00 % | 99,00 % | 99,00 % |

### E5: Preis folgt der Meinung (q = 0,7)

| nach k Betrieben | Handlung, fester Preis | Handlung, Preis folgt | Beobachter, fester Preis | Beobachter, Preis folgt | Mehrheit von k Signalen |
|---|---|---|---|---|---|
| 1 | 70,00 % | 70,00 % | 70,00 % | 70,00 % | 70,00 % |
| 2 | 70,00 % | 70,00 % | 70,00 % | 70,00 % | 70,00 % |
| 3 | 78,40 % | 70,00 % | 78,40 % | 78,40 % | 78,40 % |
| 5 | 81,93 % | 70,00 % | 81,93 % | 83,69 % | 83,69 % |
| 10 | 84,03 % | 70,00 % | 84,03 % | 90,12 % | 90,12 % |
| 20 | 84,48 % | 70,00 % | 84,48 % | 96,74 % | 96,74 % |
| 40 | 84,48 % | 70,00 % | 84,48 % | 99,57 % | 99,57 % |

### E6: dünne Netze (n = 16, q = 0,7; 4 Blöcke zu 8 zufälligen Strukturen, zufällige Reihenfolge; ± Standardfehler der Blöcke)

| Beobachtung | Richtigkeit letzter Betrieb | Mittel Betriebe 9 bis 16 | letzte fünf alle falsch | letzte fünf alle richtig |
|---|---|---|---|---|
| keine Beobachtung | 70,00 % | 70,00 % | 0,2 % | 16,8 % |
| Fenster 1 | 70,00 % | 70,00 % | 0,2 % | 16,8 % |
| Fenster 2 | 80,63 % | 80,63 % | 19,4 % | 80,6 % |
| Fenster 3 | 84,45 % | 84,29 % | 15,5 % | 84,2 % |
| Fenster 4 | 84,45 % | 84,29 % | 15,5 % | 84,2 % |
| Fenster 5 | 84,45 % | 84,29 % | 15,5 % | 84,2 % |
| alle Vorgänger | 84,45 % | 84,29 % | 15,5 % | 84,2 % |
| Zufallsauswahl 1 | 70,00 % | 70,00 % | 0,2 % | 16,8 % |
| Zufallsauswahl 2 | 82,13 % ± 0,1 | 81,31 % ± 0,1 | 11,2 % ± 0,4 | 70,5 % ± 0,8 |
| Zufallsauswahl 3 | 84,31 % ± 0,0 | 83,48 % ± 0,1 | 11,7 % ± 0,3 | 77,0 % ± 0,6 |
| Ring | 78,40 % ± 0,0 | 75,12 % ± 0,2 | 0,3 % ± 0,0 | 32,0 % ± 0,1 |
| Gitter | 83,10 % ± 0,2 | 79,60 % ± 0,3 | 0,9 % ± 0,1 | 47,6 % ± 1,2 |
| Stern | 85,93 % ± 1,5 | 82,37 % ± 1,3 | 9,8 % ± 1,1 | 73,0 % ± 6,2 |
| Zufallsgraph | 85,63 % ± 1,3 | 81,83 % ± 0,6 | 2,4 % ± 0,3 | 56,6 % ± 2,2 |
| Barabási–Albert | 86,91 % ± 0,5 | 82,21 % ± 0,0 | 3,6 % ± 0,4 | 62,4 % ± 1,5 |

Skala (q = 0,7): Ring gegen alle Vorgänger.

| Betriebe n | Ring: Mittel zweite Hälfte | Ring: letzte fünf alle falsch | alle Vorgänger: Mittel zweite Hälfte |
|---|---|---|---|
| 8 | 75,25 % ± 0,4 | 0,95 % | 82,67 % |
| 12 | 75,12 % ± 0,2 | 0,54 % | 83,91 % |
| 16 | 75,22 % ± 0,2 | 0,40 % | 84,29 % |
| 20 | 74,99 % ± 0,2 | 0,25 % | 84,42 % |

### E7: Betriebe verschiedener Güte (10 Betriebe, exakt über alle (Güte, Signal)-Folgen)

| Güte schlecht / gut | Anteil guter Betriebe | Richtigkeit 10. Betrieb | letzte vier alle falsch | gleichartige Betriebe, gleiche mittlere Güte |
|---|---|---|---|---|
| 0,60 / 0,90 | 0 % | 68,74 % | 29,1 % | 68,74 % (Güte 0,600) |
| 0,60 / 0,90 | 10 % | 79,57 % | 18,3 % | 73,82 % (Güte 0,630) |
| 0,60 / 0,90 | 20 % | 86,89 % | 9,4 % | 78,50 % (Güte 0,660) |
| 0,60 / 0,90 | 30 % | 89,38 % | 9,7 % | 82,73 % (Güte 0,690) |
| 0,60 / 0,90 | 50 % | 93,59 % | 6,0 % | 89,70 % (Güte 0,750) |
| 0,60 / 0,90 | 100 % | 98,77 % | 1,2 % | 98,77 % (Güte 0,900) |
| 0,60 / 0,80 | 0 % | 68,74 % | 29,1 % | 68,74 % (Güte 0,600) |
| 0,60 / 0,80 | 10 % | 73,07 % | 22,9 % | 72,17 % (Güte 0,620) |
| 0,60 / 0,80 | 20 % | 78,95 % | 16,7 % | 75,42 % (Güte 0,640) |
| 0,60 / 0,80 | 30 % | 81,08 % | 16,9 % | 78,50 % (Güte 0,660) |
| 0,60 / 0,80 | 50 % | 83,89 % | 15,6 % | 84,03 % (Güte 0,700) |
| 0,60 / 0,80 | 100 % | 93,97 % | 5,8 % | 93,97 % (Güte 0,800) |
| 0,70 / 0,95 | 0 % | 84,03 % | 15,0 % | 84,03 % (Güte 0,700) |
| 0,70 / 0,95 | 10 % | 86,31 % | 12,5 % | 87,04 % (Güte 0,725) |
| 0,70 / 0,95 | 20 % | 92,71 % | 5,2 % | 89,70 % (Güte 0,750) |
| 0,70 / 0,95 | 30 % | 95,09 % | 4,2 % | 92,01 % (Güte 0,775) |
| 0,70 / 0,95 | 50 % | 96,66 % | 3,2 % | 95,60 % (Güte 0,825) |
| 0,70 / 0,95 | 100 % | 99,72 % | 0,3 % | 99,72 % (Güte 0,950) |

### E8: Konformitätsprämie (14 Betriebe, q = 0,7, Vorwissen ½)

| Kosten c | κ | Richtigkeit Betrieb 2 | letzter Betrieb | Mittel aller | letzte fünf alle falsch |
|---|---|---|---|---|---|
| 0,50 | -0,20 | 70,00 % | 87,40 % | 82,19 % | 12,3 % |
| 0,50 | -0,05 | 70,00 % | 84,40 % | 80,92 % | 15,4 % |
| 0,50 | 0,00 | 70,00 % | 84,40 % | 80,92 % | 15,4 % |
| 0,50 | 0,02 | 70,00 % | 70,00 % | 70,00 % | 30,0 % |
| 0,50 | 0,05 | 70,00 % | 70,00 % | 70,00 % | 30,0 % |
| 0,50 | 0,10 | 70,00 % | 70,00 % | 70,00 % | 30,0 % |
| 0,50 | 0,20 | 70,00 % | 70,00 % | 70,00 % | 30,0 % |
| 0,50 | 0,40 | 70,00 % | 70,00 % | 70,00 % | 30,0 % |
| 0,55 | -0,20 | 70,00 % | 86,47 % | 81,38 % | 12,8 % |
| 0,55 | -0,05 | 70,00 % | 80,63 % | 78,71 % | 19,4 % |
| 0,55 | 0,00 | 70,00 % | 75,32 % | 74,36 % | 24,7 % |
| 0,55 | 0,02 | 70,00 % | 75,32 % | 74,36 % | 24,7 % |
| 0,55 | 0,05 | 70,00 % | 75,32 % | 74,36 % | 24,7 % |
| 0,55 | 0,10 | 70,00 % | 70,00 % | 70,00 % | 30,0 % |
| 0,55 | 0,20 | 70,00 % | 70,00 % | 70,00 % | 30,0 % |
| 0,55 | 0,40 | 70,00 % | 70,00 % | 70,00 % | 30,0 % |

## Befunde und Korrekturen gegenüber dem Plan

Der Einzelplan (`STUECK-8-informationskaskaden.md`) stützt sich auf Wegwerfskripte; hier ist alles mit dem Strom des Projekts (SplitMix64) neu gemessen. Was sich ändert oder präzisiert:

- **„Kaskadenbeginn bei Agent 4,0 / 3,9 / 3,5 / 3,0 / 2,5“ (Märkte-Plan V6)** ist die **Zahl informativer Betriebe**, nicht der Index des ersten Betriebs ohne Signalnutzung; der ist im Mittel 4,96 / 4,85 / 4,45 / 3,94 / 3,44 (exakt „informative + 1“, weil die Kaskade absorbierend ist; der Plan nannte das nur abgeleitet, hier ist es getestet).
- **„Ein öffentlicher Hinweis kippt die Kaskade“ (Märkte-Plan)** gilt nur für einen Hinweis gegen die Richtung der Kaskade: im Fenster qp ∈ [q, q³ / (q³ + (1 − q)³)] als „beendet“ und darüber als „neue Kaskade in die andere Richtung“. Die Grenze r³ ist die obere Grenze der Beendigung, **nicht** die untere für „kippt“: dazwischen sind die Betriebe wieder informativ, aber noch nicht in der richtigen Kaskade. Darunter wirkt der Hinweis gar nicht, unbedingt schadet er leicht.
- **„Eine Kaskade ist 5 bis 7 unabhängige Signale wert“** gilt nur für q = 0,55 bis 0,7; bei q = 0,8 und 0,9 liegt der 101. Betrieb zwischen der Mehrheit von 3 und 5 Signalen. Die Plan-Zahl „5 bzw. 7“ war die jeweils kleinste ungerade Signalzahl, deren Mehrheit mindestens so gut ist; die Demo nennt beide Seiten.
- **Orakel**: die Differenzkette allein ist als Orakel zu schwach (sie teilt die Abkürzung „nur die Differenz zählt“ mit dem Modell); die Aufzählung aus Rohdaten und ein Bayes-Orakel in Brüchen über alle Pfade ergänzen sie, das auch die Münze trägt.
- **Netzzahlen mit neuem Zufallsstrom**: Strukturen und Reihenfolgen stammen hier aus SplitMix64 (eigene Erzeuger für Ring, Gitter, Stern, Zufallsgraph, Barabási–Albert) statt aus `networkx` und `numpy`. Die Aussagen und die deterministischen Zahlen bleiben (alle Vorgänger 84,45 %, Ring 78,40 %, Fenster 2 weicht um 3,8 · 10⁻² ab); die Zufallsstrukturen unterscheiden sich in den Nachkommastellen (z. B. letzte fünf im Ring alle falsch: 0,34 % hier, 0,26 % in der Vormessung; Barabási–Albert letzter Betrieb 86,9 gegen 86,4 %).
- **Aufbau**: Die Reiter Netz, Berater und Konformität des Plans sind in einer Ansicht „Kleine Gruppe, exakt“ der Seitenleiste zusammengefasst (Beobachtung, guter Anteil und κ lassen sich dort kombinieren); die Reiter 6 bis 8 zeigen die Messreihen. Das ist eine Abweichung vom Plan, kein neuer Befund.
- **Konformität** ist als Reiter 8 aufgenommen und ausdrücklich als Messerkante gekennzeichnet (bei Kosten 0,55 erst ab κ = 0,1).

## Modell

Zwei Zustände H (Format gut) und L, Vorwissen pH; privates Signal h oder l mit P(h | H) = q = P(l | L); die öffentliche Chance o ändert sich nur durch Handlungen, die das Signal verraten; Übernehmen genau dann, wenn die Chance über k = c / (1 − c) liegt; bei genauem Gleichstand eine von vier Regeln (eigenes Signal, Münze, ablehnen, übernehmen). Das Gleichgewicht folgt je Regel eindeutig durch Vorwärtsinduktion. Formeln im 📐-Expander der App.

## Methodik

- **Kette** (`ikd_chain.py`, Brüche): Verteilung der öffentlichen Chance je Zustand, ein Betrieb nach dem anderen; Kaskaden sind absorbierend; Hinweis, Preis-Regel und Gleichstandsregeln als Einheiten (`ikd_model.py`).
- **Aufzählung** (`ikd_enum.py`): alle 2ⁿ Signalfolgen (4ⁿ mit zwei Güten), jeder Betrieb bildet seinen Posterior durch Bayes aus den Handlungen, die er sieht, und den festgelegten Strategien der Vorgänger; trägt beliebige Beobachtungsstrukturen, eine Konformitätsprämie und Betriebe verschiedener Güte; live bis n = 16 (mit zwei Güten bis 10), vorgerechnet bis n = 20.
- **Simulation** (`ikd_sim.py`): Gleitkomma in Logarithmen der Chance mit SplitMix64, gleiche Ergebnisse bei jeder Blockgröße; eine einzelne Welt in Brüchen für die Anzeige.
- **Strukturen** (`ikd_network.py`): Fenster, Zufallsauswahl, Ring, Gitter, Stern, Zufallsgraph (p = 0,25), Barabási–Albert (m = 2), Reihenfolge zufällig.
- **Messreihen** (`tools/make_measurements.py`, `data/measurements.json` mit Erzeuger-Hash): Simulationsvergleich (40 Zellen), Netzstrukturen (45), Skala (8), Betriebe verschiedener Güte (18); Zufalls-Seed je Zelle und Block aus ihrer Bezeichnung (FNV-1a, nicht Pythons `hash`).

## Ehrliche Grenzen

- **Kein Koordinationsspiel im Auszahlungssinn** (siehe Einordnung); „mehrere Gleichgewichte“ sind mehrere Verläufe.
- **Die Gleichstandsregel ist eine Konvention** und verschiebt die Zahlen stark (15,5 gegen 38,0 % falsche Kaskade bei q = 0,7); in der Literatur wird sie verschieden gesetzt. Easley und Kleinberg (Kap. 16) lassen dem eigenen Signal folgen, das ist hier der Standard. Die Übersicht von Bikhchandani u. a. (2021, Abschnitt 2.2) wirft im Grundmodell eine Münze und nennt für die richtige Kaskade p(p+1) / (2(1 − p + p²)) als Gleichung (3) von BHW; daraus folgt bei p = 0,7 eine falsche Kaskade in 24,7 % der Welten, die Zeile „Münze“ in E3 (das Original von BHW selbst ist hier nicht gelesen).
- **Binäre Signale gleicher Güte** (Ausnahme E7), ein Zustand, vollständig rationale Bayes-Akteure, kein Rauschen. Die Grenzen des Hinweises gelten für Kosten ½, Vorwissen ½ und Gleichstand „eigenes Signal“.
- **Netze nur bis n = 20 und nur in einer Modellklasse** (binäre Signale fester Güte, Gleichstand „eigenes Signal“, Kosten ½, zufällige Reihenfolge). Zum Lernen im Grenzwert nennt die Übersicht (Abschnitt 11.2): Sehen alle alle Vorgänger und sind die privaten Signale beschränkt, lernt die Folge nicht; in manchen zufälligen Netzen mit unvollständiger Sicht lernt sie es trotzdem (Ergebnisse von Acemoglu u. a. 2011). Das betrifft unendlich lange Folgen und **belegt die Plateaus im Ring bei n ≤ 20 nicht**; „kein Lernen im Fenster 1“ ist eine Folge der Gleichstandsregel bei gleicher Güte, kein allgemeiner Satz über Nachbarschaften (Çelen und Kariv untersuchen „nur der Vorgänger sichtbar“ in einem anderen Modell, in dem der Zustand die Summe der Signale ist; zitiert nach der Übersicht, nicht verglichen).
- **Preis** ist die öffentliche Chance selbst, stilisiert; in einem Marktmodell mit Rauschhändlern, in dem die Preise die öffentliche Information spiegeln, entstehen nach Avery und Zemsky keine Informationskaskaden (zitiert nach der Übersicht, Abschnitt 9.2). Das stützt die Richtung, nicht diese Form.
- **Konformität** ist eine Messerkante: bei Kosten ½ steht jeder Betrieb nach einer Handlung genau auf der Schwelle, die Aussage gilt für diese eine Bonusform.
- Die Zeitskalen gegenüber `konventionswechsel-demo` sind nicht gemessen verglichen; die Münze rechnen Kette und Simulation, die Aufzählung nicht.
- Simulationszahlen schwanken mit dem Zufalls-Seed, die exakten nicht; Diagramme sind nur im Browser-Durchlauf und mit AppTest geprüft, nicht mit echtem Mausklick auf jede Figur.

## Hypothesen des Plans

| Hypothese | Stand |
|---|---|
| H1 Formel (1 − q)² / (q² + (1 − q)²) | Ja |
| H2 Kette = Aufzählung (Kosten, Vorwissen, drei Regeln); Münze: Kette gegen Simulation und gegen das Orakel in Brüchen | Ja |
| H3 Deckel gegen unabhängige Mehrheit | Ja (mit Korrektur: 3 bis 7 Signale statt 5 bis 7) |
| H4 Gleichstandsregel verschiebt die Fehlkaskade | Ja |
| H5 Kosten und Vorwissen wählen die Art des Fehlers | Ja |
| H6 Hinweis: beendet im Fenster [q, q³ / (q³ + (1 − q)³)], neue Kaskade darüber | Ja (Grenzen gegen die Kette bei q = 0,7, dazu q = 0,6 und 0,8) |
| H7 Preis folgt der Meinung: Information im Preis | Ja |
| H8 Fenster 1 kein Lernen, Fenster 3 gleich alle, dünne Netze | Ja (n ≤ 20, eine Modellklasse) |
| H9 Gute Berater | Ja, nicht immer besser als gleichartige |
| H10 Konformität sperrt das Lernen | Ja, als Messerkante |
| H11 Rauschen macht Kaskaden umkehrbar | **offen** |
| H12 Naives Lernen gegen Bayes im Netz | **offen** |
| H13 Netze mit n > 20 | **offen** |
| H14 Stetige Signale | **offen** |

## Quellen

Gelesen: D. Easley, J. Kleinberg (2010), *Networks, Crowds, and Markets*, Cambridge University Press, Kap. 16 ([Autorenfassung](https://www.cs.cornell.edu/home/kleinber/networks-book/networks-book-ch16.pdf)): Urnenversuch, Modell, Kaskade nach zwei gleichen Wahlen, Zerbrechlichkeit. S. Bikhchandani, D. Hirshleifer, O. Tamuz, I. Welch (2021), *Information Cascades and Social Learning* ([arXiv:2105.11044](https://arxiv.org/abs/2105.11044)), einschlägige Abschnitte: Grundmodell und Gleichstand, Zerbrechlichkeit, Netze, Märkte.

Nach diesen beiden zitiert, die Originale sind nicht gelesen: Bikhchandani, Hirshleifer, Welch, Journal of Political Economy 100(5), 1992, S. 992–1026 ([IDEAS](https://ideas.repec.org/a/ucp/jpolec/v100y1992i5p992-1026.html)); Banerjee, Quarterly Journal of Economics 107(3), 1992, S. 797–817 ([IDEAS](https://ideas.repec.org/a/oup/qjecon/v107y1992i3p797-817..html)); Anderson, Holt, American Economic Review 87(5), 1997, S. 847–862 ([IDEAS](https://ideas.repec.org/a/aea/aecrev/v87y1997i5p847-62.html)); Çelen, Kariv, Games and Economic Behavior 47, 2004 ([IDEAS](https://ideas.repec.org/a/eee/gamebe/v47y2004i1p72-86.html)); Acemoglu, Dahleh, Lobel, Ozdaglar, Review of Economic Studies 78, 2011, S. 1201–1236 ([NBER-Fassung](https://nber.org/system/files/working_papers/w14040/w14040.pdf)); Avery, Zemsky, American Economic Review 88(4), 1998, S. 724–748 ([IDEAS](https://ideas.repec.org/a/aea/aecrev/v88y1998i4p724-48.html)). Alle Zahlen dieser Demo sind eigene Rechnung.

## Tests

**192 Tests**, Laufzeit rund 3 Minuten (166 s, gemessen am 2. November 2026) seriell auf Windows mit Python 3.14 (den größten Teil brauchen die AppTest-Dateien `test_app.py` und `test_layout.py`; der wöchentliche Lauf der Linux-CI mit Python 3.12 vom 21. Dezember 2026 war grün). Zusammensetzung:

- **Orakel (26, `test_oracle_informationskaskaden.py`):** Handinstanzen, Bayes-Orakel in Brüchen über alle Pfade (mit Münze, Strukturen, Konformität, zwei Güten), Kette gegen Aufzählung in 120 Zellen, Formel und Spielerruin, Simulation in Bändern, Mehrheit gegen Aufzählung aller 2ⁿ Folgen und `scipy`.
- **Zweig-Tests (11, `test_branches.py`):** jede Gleichstandsregel, Kosten, Vorwissen, Hinweis (mit der unbedingten Zelle neben den erwarteten Nullen), Preis-Regel, Fenster 2 gegen Fenster 3, Konformität, gute Berater, n = 1 als Kontrolle.
- **Claims (32, `test_claims.py`):** jede Zahl der README, der Preset-Hilfen und der Befund-Tabelle; die README-Tabellen werden mit denselben Zeilenbauern der App erzeugt und im Test als Text in der README gesucht.
- **Messdatei (9, `test_measurements.py`):** Erzeuger-Hash, Zellen, Nullspalten, 40 Simulationszellen gegen die Kette, Reproduktion einzelner Zellen.
- **Strukturen und Simulation (9 + 7):** eigene Erzeuger gegen `networkx`, Strom und Blockgröße, einzelne Welt.
- **Einheiten:** Randfälle (11), Verdikte und Formate an Handwerten (16), Presets (8), Kopie des Zufallsgenerators (5), Laufzeit-Importe (1).
- **Oberfläche (25 + 30 + 2):** AppTest-Rauchtest (jeder Knopf einzeln, jedes Preset mit allen Reiter-Knöpfen und PDF, jeder Regler an beiden Rändern in beiden Ansichten, jede Auswahl, Kombination aller Minima und Maxima, Entartungen, Permalink), Layout (fester Kopf, Schnellstart, Hervorhebung, jeder Regler hebt sie auf), Footer.
- Simulationszahlen stehen nur als Bänder (Standardfehler) in Tests, alles Übrige ist exakt oder aus den gespeicherten Messdateien.

## Dateistruktur

| Datei | Zweck |
|---|---|
| `.github/workflows/tests.yml` | CI: Push, Pull Request, wöchentlicher Canary |
| `.gitignore` | venv, Caches, Streamlit-Secrets |
| `.streamlit/config.toml` | Streamlit-Einstellungen (keine Nutzungsstatistik) |
| `app.py` | Streamlit-App: Hauptansicht (Kette oder kleine Gruppe), acht Experimente, Grenzen, Formeln, PDF |
| `data/measurements.json` | vorgerechnete Messreihen (Erzeuger-Hash) |
| `ikd_chain.py` | Kette in Brüchen: Verteilung der öffentlichen Chance, Hinweis, Beobachter |
| `ikd_constants.py` | Regler-Grenzen, Farben, Presets mit Hilfetexten |
| `ikd_enum.py` | Aufzählung aller Signalfolgen (Beobachtungsstruktur, Konformität, zwei Güten) |
| `ikd_evaluation.py` | Ansichten, Zeilenbauer der Tabellen, Verdikte als reine Funktionen |
| `ikd_experiments.py` | Zellen, Aufträge, Messdatei |
| `ikd_formulas.py` | geschlossene Formeln, Spielerruin, exakte Mehrheit |
| `ikd_layout.py` | fester Kopf (Stylesheet) |
| `ikd_model.py` | Handlungsregel, Gleichstandsregeln, Bayes-Schritt |
| `ikd_network.py` | Beobachtungsstrukturen |
| `ikd_pdf_export.py` | PDF-Export (fpdf2), erst nach Klick |
| `ikd_presets.py` | Permalink, Presets (Schnellstart oben in der Seitenleiste), Zufalls-Seed-Button |
| `ikd_rng.py` | SplitMix64 (wörtliche Kopie aus `ab-test-demo`) |
| `ikd_scenario.py` | Einstellungen und abgeleitete Größen |
| `ikd_sim.py` | Simulation und einzelne Welt |
| `ikd_texts.py` | feste Texte der App |
| `ikd_visualization.py` | Plotly-Abbildungen (Achsen gesperrt) |
| `requirements-dev.txt` | Laufzeit plus pytest, scipy, networkx (nur Gegenproben) |
| `requirements.txt` | Laufzeit-Bibliotheken (ungepinnt) |
| `tools/make_measurements.py` | rechnet `data/measurements.json` neu |
| `tests/` | Orakel, Zweig-Tests, Claims, Messdatei, Strukturen, Simulation, Presets, Layout, AppTest-Smoke-Test, Footer, Laufzeit-Importe |

## Bewusst nicht umgesetzt

- **Naives Lernen** (Zählen der Nachbarn statt Bayes im Netz; H12) und die Gegenüberstellung mit `meinungsbildung-demo`: verwiesen, nicht nachgebaut.
- **Stetige Signale** und Lernen im Grenzwert (H14); **Netze mit n > 20** (H13).
- **Rauschen** (zufällige Handlungsfehler, H11): Verweis auf `konventionswechsel-demo`.
- Bankenpanik und andere Anwendungen, echte Betriebsdaten, Menschenexperimente, Sprachmodelle als Akteure.
- Ein eigenes Lock-in-Stück (Netzeffekte, Kipppunkte): das gehört zu den Märkte-Plänen, der Reiter 8 bleibt eine Messerkante.

## Lokal ausführen

```bash
python3 -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate

pip install -r requirements.txt
streamlit run app.py
```

Python 3.12 oder neuer; die in der Streamlit Community Cloud eingestellte Python-Version ist beim Deploy zu notieren.

## Tests ausführen

```bash
pip install -r requirements-dev.txt
pytest tests/ -v
```

Gebaut mit Streamlit, Plotly, NumPy und fpdf2.

---

Diese Demo ist Teil des Portfolios von [Sebastian Hanisch](https://sebastianhanisch.net) – Operations Research und Machine Learning ([Über mich](https://sebastianhanisch.net/ueber-mich.html)). Mehr zur Reihe: [Koordinationsspiele: von Gleichwahl bis Kaskade](https://sebastianhanisch.net/konzepte-koordinationsspiele.html).
