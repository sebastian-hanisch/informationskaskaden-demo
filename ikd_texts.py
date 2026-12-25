"""Texte der App. Zahlen, die ein Befund sind, stehen nicht hier, sondern kommen aus der Rechnung (Verdikte in ikd_evaluation) oder stehen in tests/test_claims.py."""

INTRO = """
**Stück 8 der Reihe Koordinationsspiele.** Betriebe entscheiden **nacheinander**, ob sie ein neues Format **A** am Hub bündeln (übernehmen) oder beim alten **B** bleiben, und sie **sehen, was ihre Vorgänger gewählt haben**, nicht
warum. Jeder Betrieb hat einen privaten Probelauf (Signal) der **Güte q**. Die Demo rechnet das Lehrbuchmodell der **Informationskaskade** auf drei Wegen (Kette in Brüchen, Aufzählung aller Signalfolgen, Simulation) und fragt:
Wann folgen Betriebe der Menge statt ihrem eigenen Signal, **wie viel Information der Vielen geht dabei verloren**, und was beendet eine falsche Herde?

**Einordnung, und warum das Stück trotzdem in der Reihe steht:** Das ist **kein Koordinationsspiel im Auszahlungssinn**. Die Auszahlung eines Betriebs hängt vom Zustand der Welt ab, nicht von den Handlungen der anderen; es gibt keine
strategische Komplementarität und je Gleichstandsregel ein eindeutiges Bayes-Gleichgewicht. „Mehrere Gleichgewichte“ sind hier **mehrere Verläufe** (richtige oder falsche Kaskade, nach den ersten Handlungen entschieden).
Koordination entsteht durch **Information, nicht durch Auszahlung**: das Stück zeigt, wie aus dem Beobachten eine Konvention wird, die falsch und trotzdem stabil sein kann. Der Reiter „8 Konformität“ verbindet beides.
Abgrenzung: nicht `kaskaden-demo` (Ausfälle und Ansteckung auf Netzen, anderes Thema), nicht `mehrheitsurteil-demo` (unabhängige Gutachter ohne Beobachten, der statische Gegenpol).

**Bayes-Akteure, Signale und Güte sind Modellannahmen, keine Aussage über echte Betriebe.** Weiter unten: die Reiter 1 bis 8, **🚧 Wo die Annahmen enden** und der Expander **📐 Mathematische Formulierung**.
"""

CASCADE_EXPLAINER = """
Die **öffentliche Chance** o = P(gut) / P(schlecht) ändert sich nur durch Handlungen, die das Signal verraten. Ein Betrieb mit Signal h multipliziert sie in seinem Kopf mit r = q / (1 − q), mit Signal l teilt er durch r;
er **übernimmt**, wenn das Ergebnis über der Schwelle k = c / (1 − c) liegt (Kosten c, Gewinn 1 − c im guten, Verlust c im schlechten Fall).

1. Bei Kosten ½ und Vorwissen ½ folgen **die ersten beiden Betriebe ihrem Signal**: nach einer Handlung steht die Chance bei r oder 1/r, ein Gegensignal bringt sie genau auf die Schwelle (Gleichstand).
2. Haben **die ersten beiden Betriebe gleich gehandelt** (allgemein: sobald zwei Signale mehr für die eine als für die andere Seite gesprochen haben), liegt die Chance bei r² oder 1/r², und auch ein Gegensignal bringt sie nur auf r oder 1/r, nicht über die Schwelle. Der dritte Betrieb handelt **in jedem Fall wie die beiden**,
   seine Handlung enthält keine Information, die öffentliche Chance steht still: das ist die **Kaskade**, und alle weiteren Betriebe tun dasselbe.
3. Bei **Gleichstand** (die Chance liegt genau auf der Schwelle) entscheidet eine Regel: eigenes Signal, Münze, ablehnen oder übernehmen. Sie ist eine Konvention und verschiebt die Zahlen stark (Reiter 3).
4. Die Kaskade ist **zerbrechlich**: ein einziger öffentlicher Hinweis **gegen** ihre Richtung beendet sie, wenn er mindestens so gut ist wie ein privates Signal (bei Kosten ½, Vorwissen ½ und Gleichstand „eigenes Signal“; noch bessere Hinweise lösen eine neue Kaskade aus, ein bestätigender Hinweis verfestigt die alte, Reiter 4).
"""

CONTROLS_TABLE = """
| Wer setzt an | Regler | Was er festlegt |
|---|---|---|
| Zustand der Welt | Vorwissen P(H) | wie wahrscheinlich es vorab ist, dass das neue Format gut ist |
| Probelauf | Güte q | wie oft das private Signal stimmt (h im guten, l im schlechten Fall) |
| Umstellungsaufwand | Kosten c | Übernehmen lohnt sich ab der Chance c / (1 − c) |
| Regel bei Gleichstand | Gleichstandsregel | was ein Betrieb tut, dessen Chance genau auf der Schwelle liegt |
| Preis | Preis | fest (Schwelle aus c) oder folgt der öffentlichen Meinung (Schwelle = öffentliche Chance) |
| Außenstehender | Hinweis | ein allen bekanntes Signal der Güte qp vor einem Betrieb (0,50 = kein Hinweis) |
| Sichtbarkeit | Beobachtung (Ansicht „Kleine Gruppe“) | wer wessen Handlung sieht: alle, die letzten k, zufällige, Ring, Gitter, Stern, Zufallsgraph, Barabási–Albert |
| Berater | Anteil guter Betriebe, Güte | Betriebe mit besserem Probelauf; ihre Güte kennt nur der Betrieb selbst |
| Anpassungsdruck | Konformitätsprämie κ | Zusatznutzen des Übernehmens, wenn die gesehenen Betriebe übernommen haben |
"""

RELATED = """
- `vorabsignale-demo` (Stück 7 der Reihe): Worte vor dem Spiel, kostenlos und ohne Bindung. Hier tragen **Taten** Information, weil man sie beobachtet.
- `konventionswechsel-demo`: wie lange es dauert, eine Konvention durch Fehler zu verlassen. Hier kann schon **ein öffentlicher Hinweis gegen die Richtung der Kaskade** genügen; die Zeitskalen beider Stücke sind **nicht** gemessen verglichen.
- `kaskaden-demo`: gleiches Wort, anderes Thema (lastbasierte Ausfälle und Ansteckung auf Netzen). Hier geht es um Information und Entscheidung.
- `mehrheitsurteil-demo`: die Mehrheit **unabhängiger** Gutachter, also derselbe Signalgehalt ohne Beobachten. Reiter 2 rechnet beide Wege nebeneinander.
- `meinungsbildung-demo`: naives Mitteln statt Schluss auf fremde Information; das Stück hier ist die rationale Gegenseite (Modellannahme), nachgebaut wird das naive Lernen nicht.
"""

ASSUMPTIONS_MARKDOWN = """
**Annahmen**
- Zwei Zustände (Format gut oder schlecht), **binäre Signale** gleicher Güte q (Ausnahme: Reiter 7 mit zwei Güten), jede Handlung sichtbar, die Gründe nicht. Alle Betriebe sind **Bayes-Akteure** mit bekannter Güte der anderen: eine Modellannahme.
- Das Gleichgewicht ist je Gleichstandsregel eindeutig und folgt durch Vorwärtsinduktion. **Die Gleichstandsregel ist eine Konvention**, die in der Literatur verschieden gesetzt wird: Easley und Kleinberg (2010, Kap. 16) lassen dem eigenen Signal folgen, die Übersicht von Bikhchandani u. a. (2021, Abschnitt 2.2) wirft eine Münze.
- Die Schwellen des Hinweises in Reiter 4 (qp = q bis qp = q³ / (q³ + (1 − q)³)) gelten für Kosten ½, Vorwissen ½ und Gleichstand „eigenes Signal“.
- Der Preis in Reiter 5 ist die öffentliche Chance selbst (stilisiert), nicht ein Marktpreis.

**Grenzen**
- Kein Rauschen: zufällige Handlungsfehler würden Kaskaden umkehrbar machen (**offen**, nicht gemessen); Verbindung zur Wechselzeit in `konventionswechsel-demo` nicht gemessen.
- **Naives Lernen** (Zählen der Nachbarn statt Bayes im Netz) und **stetige Signale** (unbeschränkte private Überzeugungen) sind nicht umgesetzt (**offen**); Netze mit **n > 20** auch nicht (die Aufzählung wächst mit 2ⁿ, live bis n = 16, vorgerechnet bis n = 20).
- Die Netzbefunde gelten für **eine Modellklasse** (binäre Signale fester Güte, Gleichstand „eigenes Signal“, Kosten ½, Vorwissen ½, Reihenfolge der Entscheidung zufällig) und für n ≤ 20. Die Literatur zum Lernen im Grenzwert in Netzen (Übersicht von Bikhchandani u. a. 2021, Abschnitt 11.2) betrifft unendlich lange Folgen und belegt die Plateaus im Ring bei n ≤ 20 nicht.
- Reiter 8 ist eine **Messerkante**: bei Kosten ½ steht jeder Betrieb nach einer Handlung genau auf der Schwelle, und das Ergebnis gilt für diese eine Form der Prämie.
- Gelesen sind Easley und Kleinberg (2010, Kap. 16) und die Übersicht von Bikhchandani u. a. (2021) in den einschlägigen Abschnitten; die übrige Literatur wird nur nach diesen beiden zitiert. Alle Zahlen sind eigene Rechnung.

**Bekannte Probleme und Unsicherheiten**
- Die Münze als Gleichstandsregel rechnen Kette und Simulation, die Aufzählung nicht: in der Ansicht „Kleine Gruppe“ gilt dann das eigene Signal (die App sagt es).
- Simulationszahlen schwanken mit dem Zufalls-Seed; die exakten Zahlen nicht. Die Plotly-Diagramme wurden nur im Browser-Durchlauf und mit AppTest geprüft, nicht mit echtem Mausklick auf jede Figur.
"""

MATH_MARKDOWN = r"""
**Lesehilfe.** Gegeben: Güte $q$, Kosten $c$, Vorwissen $p_H$, Gleichstandsregel; gesucht: die Handlungsregel jedes Betriebs und die Richtigkeit des $n$-ten Betriebs.

| Symbol | Bedeutung |
|---|---|
| $q$ | Güte des privaten Signals: $P(s=h\mid H)=q=P(s=l\mid L)$ |
| $r=q/(1-q)$ | Chance eines Signals |
| $o=P(H)/P(L)$ | öffentliche Chance, nur aus beobachteten Handlungen |
| $k=c/(1-c)$ | Schwelle: Übernehmen genau dann, wenn $P(H\mid\text{Info})>c$, also Chance $>k$ |
| $d$ | Zahl der Signale h minus Zahl der Signale l unter den informativ Handelnden |

**Kette.** Ein Betrieb mit Chance $o$ übernimmt mit Signal h, wenn $o\,r>k$, mit Signal l, wenn $o/r>k$ (bei Gleichheit gilt die Gleichstandsregel). Nach einer beobachteten Handlung ist
$o'=o\cdot P(a\mid H)/P(a\mid L)$ mit $P(a=1\mid H)=q\,\pi_h+(1-q)\,\pi_l$ und $P(a=1\mid L)=(1-q)\,\pi_h+q\,\pi_l$; hängt die Handlung nicht vom Signal ab ($\pi_h=\pi_l$), bleibt $o$ stehen (Kaskade).

**Spielerruin.** Bei Gleichstand „eigenes Signal“ verrät jede informative Handlung das Signal: $d$ macht einen Schritt $+1$ mit Wahrscheinlichkeit $q$ in $H$, absorbierend an den Rändern $d_\text{unten}$ und $d_\text{oben}$.
Bei Kosten $\tfrac12$ und Vorwissen $\tfrac12$ sind die Ränder $\pm 2$, und
$$P(\text{falsche Kaskade}\mid H)=\frac{(1-q)^2}{q^2+(1-q)^2},\qquad \text{Deckel der Richtigkeit}=\frac{q^2}{q^2+(1-q)^2}.$$

**Hinweis.** Ein öffentlicher Hinweis der Güte $q_p$ multipliziert die Chance mit $r_p^{\pm1}$, $r_p=q_p/(1-q_p)$. In einer falschen Kaskade ($o=r^{-2}$) macht ein Hinweis **gegen** ihre Richtung die Betriebe wieder informativ für $r\le r_p\le r^3$,
also $q\le q_p\le q^3/(q^3+(1-q)^3)$; darüber entsteht eine neue Kaskade in die Richtung des Hinweises. Ein Hinweis in Richtung der Kaskade beendet sie nicht.

**Preis folgt der Meinung.** Schwelle $=o$: jeder übernimmt genau bei Signal h, die Handlung verrät das Signal, ein Beobachter nach $k$ Handlungen kennt $k$ Signale (Mehrheit der $k$ Signale).

**Mehrheit unabhängiger Signale.** $\sum_{j>n/2}\binom{n}{j}q^j(1-q)^{n-j}$ (bei Gleichstand halb).

**Literatur.** Gelesen: D. Easley, J. Kleinberg (2010), *Networks, Crowds, and Markets*, Kap. 16; S. Bikhchandani, D. Hirshleifer, O. Tamuz, I. Welch (2021), *Information Cascades and Social Learning*, arXiv:2105.11044 (einschlägige Abschnitte).
Nach diesen beiden zitiert: Bikhchandani, Hirshleifer, Welch, Journal of Political Economy 100(5), 1992, S. 992–1026; Banerjee, Quarterly Journal of Economics 107(3), 1992, S. 797–817; Anderson und Holt (Urnenversuch); Çelen und Kariv (Beobachten nur des Vorgängers, anderes Modell);
Acemoglu u. a. (2011, Lernen in Netzen); Avery und Zemsky (Preise und Herdenverhalten). Dass nach zwei gleichen Handlungen die Kaskade beginnt, steht so bei Easley und Kleinberg; Zahlen und Befunde dieser Demo sind eigene Rechnung.
"""
