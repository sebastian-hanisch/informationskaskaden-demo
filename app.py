"""Informationskaskaden: folgen, was die Vorgänger getan haben - interaktive Konzept-Demo
Sebastian Hanisch - Operations Research und Machine Learning

Achtes Stück der Reihe Koordinationsspiele (kein Koordinationsspiel im Auszahlungssinn, siehe Einleitung). Betriebe wählen nacheinander das neue Format A oder das alte B und sehen die Wahlen ihrer Vorgänger,
nicht deren Gründe. Die Demo rechnet das Lehrbuchmodell der Informationskaskade auf drei Wegen (Kette in Brüchen, Aufzählung aller Signalfolgen, Simulation) und fragt, wie viel Information der Vielen dabei verloren geht,
wie der Gleichstand, ein öffentlicher Hinweis, der Preis und die Sichtbarkeit wirken.

Lauffähig mit: streamlit run app.py
"""

import streamlit as st

import ikd_constants as C
import ikd_evaluation as V
import ikd_experiments as XP
import ikd_formulas as FO
import ikd_model as M
import ikd_network as NW
import ikd_scenario as S
import ikd_texts as T
import ikd_visualization as Z
from ikd_layout import dunkles_design, kopf_css
from ikd_presets import (
    bounds,
    init_session_state_defaults,
    load_permalink_settings,
    randomize_seed,
    sidebar_presets,
    sync_query_params,
)

st.set_page_config(page_title="Informationskaskaden – Sebastian Hanisch", layout="wide")


# --- Zwischenspeicher (Schlüssel = alle Eingaben inklusive Zufalls-Seed) --------------------------------------------------------------------------------
@st.cache_data(show_spinner=False)
def _meas():
    return XP.load_measurements()


@st.cache_data(show_spinner=False)
def _chain(s):
    return V.analyse_chain(s)


@st.cache_data(show_spinner=False)
def _net(s):
    return V.analyse_net(s)


@st.cache_data(show_spinner=False)
def _e1(runs, seed):
    return V.e1_rows(runs, seed)


@st.cache_data(show_spinner=False)
def _e2(q):
    return V.e2_rows(q)


@st.cache_data(show_spinner=False)
def _e2cap():
    return V.e2_cap_rows()


@st.cache_data(show_spinner=False)
def _e3tie(q, c, pH, n, price_key):
    return V.e3_tie_rows(q, c, pH, n)


@st.cache_data(show_spinner=False)
def _e3cost(q):
    return V.e3_cost_rows(q)


@st.cache_data(show_spinner=False)
def _e3prior():
    return V.e3_prior_rows()


@st.cache_data(show_spinner=False)
def _e3weak():
    return V.e3_weak_rows()


@st.cache_data(show_spinner=False)
def _e4(q):
    return V.e4_rows(q)


@st.cache_data(show_spinner=False)
def _e5(q):
    return V.e5_rows(q)


@st.cache_data(show_spinner=False)
def _windows(q, n):
    return V.window_rows(q, n)


@st.cache_data(show_spinner=False)
def _types_live(q, qg, share):
    return V.types_live_row(q, qg, share)


@st.cache_data(show_spinner=False)
def _e8(q):
    return V.e8_rows(q)


def show(verdict):
    kind, text = verdict
    getattr(st, kind)(text)


def table(rows):
    st.dataframe(rows, hide_index=True, width="stretch")


# Fester Kopf: nur der Titel bleibt beim Scrollen oben (Stylesheet in ikd_layout.py).
st.html(kopf_css(dunkles_design()))
with st.container(key="kopf"):
    st.title("🧩 Informationskaskaden: folgen, was die Vorgänger getan haben")
st.markdown(T.INTRO)

# erklaerseite:einfach:start (erzeugt von tools/set_demo_explainer.py (Website-Repo) aus tools/content/explainers/informationskaskaden-erklaert.json, nicht von Hand ändern)
with st.expander("💬 In einfachen Worten"):
    st.markdown(
        """
Betriebe entscheiden nacheinander, ob sie eine neue Arbeitsweise übernehmen. Jeder hat einen eigenen Probelauf, der öfter richtig als falsch liegt, und sieht, was die Vorgänger getan haben, nicht warum. Im Grundfall gilt: Haben die ersten beiden gleich gewählt, wiegt das schwerer als jeder spätere Probelauf. Alle Folgenden machen es nach, und ihre Wahl verrät nichts Neues mehr. Das heißt **Informationskaskade**. Sie kann in die falsche Richtung gehen und bleibt trotzdem bestehen, obwohl jeder vernünftig handelt. Ein Hinweis gegen die gemeinsame Richtung, den alle sehen und der mindestens so verlässlich ist wie ein Probelauf, kann sie aufbrechen. Die Demo zeigt, wie oft das geschieht, was dabei verloren geht und was sich ändert, wenn man weniger voneinander sieht. Es ist ein Lehrbuchmodell mit angenommenen Zahlen, keine Aussage über echte Betriebe.

[Ausführlich und verständlich erklärt, mit Fachteil](https://sebastianhanisch.net/informationskaskaden-erklaert.html)
        """
    )
# erklaerseite:einfach:end

with st.expander("Kaskade in einem Absatz", expanded=True):
    st.markdown(T.CASCADE_EXPLAINER)

with st.expander("Erklärtabelle: wer setzt woran an"):
    st.markdown(T.CONTROLS_TABLE)

st.caption("🔗 Die Adresszeile oben spiegelt Ihre aktuelle Konfiguration wider – einfach kopieren, um ein Szenario zu teilen.")

load_permalink_settings()
init_session_state_defaults()

is_net = st.session_state.get("part_select") == C.PART_NET
no_hint = st.session_state.get("qp_slider", C.DEFAULT_QP) <= 0.5
obs_now = st.session_state.get("obs_select", NW.OBS_ALL)

with st.sidebar:
    sidebar_presets()  # Schnellstart oben, das aktive Preset ist hervorgehoben
    st.header("🧩 Ansicht und Modell")
    part = st.selectbox("Ansicht", C.PARTS, key="part_select",
                        help="Kette: alle sehen alle Vorgänger, bis 100 Betriebe, exakt in Brüchen. Kleine Gruppe: bis 16 Betriebe, alle 2ⁿ Signalfolgen aufgezählt, mit wählbarer Sichtbarkeit, guten Beratern und Konformitätsprämie.")
    q = st.slider("Güte q des Signals", *bounds("q_slider"), key="q_slider", step=0.01, help="Wie oft der private Probelauf stimmt. Wirkt in beiden Ansichten und in den Reitern 2 bis 5, 6 (Fenster), 7 und 8.")
    n = st.slider("Betriebe n", *bounds("n_slider"), key="n_slider", step=1, disabled=is_net, help="Länge der Kette (nur Ansicht „Kette“). n = 1 ist die Kontrolle: ein Betrieb ohne Vorgänger.")
    c = st.slider("Kosten c", *bounds("c_slider"), key="c_slider", step=0.05, help="Umstellungsaufwand relativ zum Gewinn: Übernehmen bringt im guten Fall 1 − c, im schlechten −c. Übernehmen lohnt sich ab der Chance c / (1 − c).")
    pH = st.slider("Vorwissen P(H)", *bounds("ph_slider"), key="ph_slider", step=0.05, help="Wie wahrscheinlich es vorab ist, dass das neue Format gut ist.")
    tie = st.selectbox("Gleichstandsregel", M.TIES, key="tie_select",
                       help="Was ein Betrieb tut, dessen Chance genau auf der Schwelle liegt: eigenes Signal, Münze, ablehnen oder übernehmen. Die Münze kann die Aufzählung (Ansicht „Kleine Gruppe“) nicht; dort gilt dann das eigene Signal.")
    price = st.selectbox("Preis", C.PRICES, key="price_select", disabled=is_net,
                         help="Fest: die Schwelle kommt aus den Kosten. Folgt der Meinung: der Preis ist die öffentliche Chance selbst (Modellannahme), jeder übernimmt genau bei Signal h.")
    st.header("📣 Öffentlicher Hinweis")
    qp = st.slider("Güte qp des Hinweises", *bounds("qp_slider"), key="qp_slider", step=0.01, disabled=is_net or price == C.PRICE_FOLLOWS,
                   help="Ein allen bekanntes Signal der Güte qp. 0,50 heißt: kein Hinweis. Nur Ansicht „Kette“ mit festem Preis.")
    hint = st.slider("Hinweis vor Betrieb Nr.", *bounds("hint_slider"), key="hint_slider", step=1, disabled=is_net or no_hint or price == C.PRICE_FOLLOWS,
                     help="Der Hinweis kommt vor dem Betrieb mit dieser Nummer. Liegt die Nummer hinter dem letzten Betrieb, hat er keine Wirkung.")
    st.header("🕸️ Kleine Gruppe, exakt")
    obs = st.selectbox("Beobachtung", NW.OBSERVATIONS, key="obs_select", disabled=not is_net,
                       help="Wer wessen Handlung sieht. Graph-Strukturen: die Betriebe entscheiden in zufälliger Reihenfolge und sehen die Nachbarn, die vor ihnen dran waren.")
    k_obs = st.slider("k (Fenster / Zufallsauswahl)", *bounds("kobs_slider"), key="kobs_slider", step=1, disabled=not is_net or obs not in (NW.OBS_WINDOW, NW.OBS_RANDOM),
                      help="Bei „die letzten k“ und „k zufällige Vorgänger“: wie viele Vorgänger jeder sieht.")
    n_net = st.slider("Betriebe in der Gruppe", *bounds("nnet_slider"), key="nnet_slider", step=1, disabled=not is_net,
                      help="Aufgezählt werden alle 2ⁿ Signalfolgen: n = 16 rechnet rund eine Zehntelsekunde je Struktur. Mit guten Beratern höchstens 10 (4ⁿ Folgen).")
    n_struct = st.slider("Zufallsstrukturen", *bounds("nstruct_slider"), key="nstruct_slider", step=1, disabled=not is_net or obs not in NW.RANDOM_KINDS,
                         help="Bei zufälligen Strukturen wird über so viele Ziehungen gemittelt (mit guten Beratern höchstens 3).")
    share = st.slider("Anteil guter Betriebe", *bounds("share_slider"), key="share_slider", step=0.05, disabled=not is_net,
                      help="Jeder Betrieb ist mit dieser Wahrscheinlichkeit „gut“ (bessere Signalgüte). Die eigene Güte kennt nur er, Beobachter sehen Handlungen, nicht Güten.")
    qg = st.slider("Güte der guten Betriebe", *bounds("qg_slider"), key="qg_slider", step=0.01, disabled=not is_net or share == 0,
                   help="Signalgüte der guten Betriebe; die übrigen haben die Güte q.")
    kappa = st.slider("Konformitätsprämie κ", *bounds("kappa_slider"), key="kappa_slider", step=0.01, disabled=not is_net,
                      help="Übernehmen bringt zusätzlich κ · (2 · Anteil der gesehenen Übernehmer − 1). κ = 0: reines Modell. Bei Kosten ½ eine Messerkante (Reiter 8).")
    st.header("🎲 Lauf")
    runs = st.slider("Läufe", *bounds("runs_slider"), key="runs_slider", step=1_000, help="Simulationsläufe der Ansicht „Kette“ und der Kontrolle in Reiter 1.")
    seed = st.number_input("Zufalls-Seed", *bounds("seed_input"), key="seed_input", step=1)
    st.button("🎲 Neuen Zufalls-Seed ziehen", width="stretch", on_click=randomize_seed)

sync_query_params({"part_select": part, "q_slider": float(q), "n_slider": int(n), "c_slider": float(c), "ph_slider": float(pH), "tie_select": tie, "price_select": price, "qp_slider": float(qp),
                   "hint_slider": int(hint), "obs_select": obs, "kobs_slider": int(k_obs), "nnet_slider": int(n_net), "nstruct_slider": int(n_struct), "share_slider": float(share),
                   "qg_slider": float(qg), "kappa_slider": float(kappa), "runs_slider": int(runs), "seed_input": int(seed)})

settings = S.Settings(part=part, q=float(q), n=int(n), c=float(c), pH=float(pH), tie=tie, price=price, qp=float(qp), hint=int(hint), obs=obs, k_obs=int(k_obs), n_net=int(n_net),
                      n_struct=int(n_struct), share=float(share), qg=float(qg), kappa=float(kappa), runs=int(runs), seed=int(seed))
verdicts = []   # Verdikte für den PDF-Export
meas = _meas()
if meas is None:
    st.warning("Die vorgerechneten Messreihen (data/measurements.json) fehlen oder gehören zu einem anderen Rechencode: `python tools/make_measurements.py` ausführen. Die Reiter 6 und 7 zeigen dann keine Reihen.")

default_case = settings.c == 0.5 and settings.pH == 0.5 and settings.tie == M.TIE_OWN and settings.price == C.PRICE_FIXED and S.hint_of(settings) is None

# --- Hauptansicht --------------------------------------------------------------------------------------------------------------------------
if not S.is_net(settings):
    st.markdown("## 📊 Die Kette: wer folgt wem?")
    with st.spinner("Rechne die Kette in Brüchen …"):
        view = _chain(settings)
    sm = view.summary
    m1, m2, m3, m4, m5 = st.columns(5)
    m1.metric("Falsch bei gutem Format", V.pct(sm.false_H, 1), help="Nach n Betrieben: Anteil der Welten mit gutem Format, in denen der nächste Betrieb unabhängig vom Signal ablehnt (exakt).")
    m2.metric("Falsch bei schlechtem Format", V.pct(sm.false_L, 1), help="Anteil der Welten mit schlechtem Format, in denen der nächste Betrieb unabhängig vom Signal übernimmt (exakt).")
    m3.metric("Betriebe mit Signal", V.de(sm.informative_agents, 2), help="Erwartete Zahl der Betriebe, deren Handlung noch von ihrem Signal abhängt.")
    m4.metric("Richtigkeit letzter", V.pct(sm.acc[-1], 1), help="Wahrscheinlichkeit, dass der n-te Betrieb richtig handelt (übernehmen im guten, ablehnen im schlechten Fall).")
    m5.metric("Mehrheit unabhängig", V.pct(view.majority_n, 1), help=f"Mehrheit von {settings.n} unabhängigen Signalen: dieselben Signale ohne Beobachten, mit Mehrheitsentscheid (bei Gleichstand halb).")
    st.markdown("#### ❓ Kernfrage: Wann folgt ein Betrieb der Menge, und was geht dabei verloren?")
    v_main = V.verdict_chain(view)
    show(v_main)
    verdicts.append(v_main)
    v_three = V.verdict_three_ways(view)
    show(v_three)
    verdicts.append(v_three)
    w = view.world
    st.markdown(f"**Eine Welt** (Zufalls-Seed {settings.seed}): das Format ist {'gut' if w.theta == 'H' else 'schlecht'}. "
                + (f"Ab Betrieb {w.cascade_start} nutzt niemand sein Signal mehr; alle handeln {'wie die Vorgänger: übernehmen' if w.actions[-1] else 'wie die Vorgänger: ablehnen'}, "
                   f"und das ist {'richtig' if (w.actions[-1] == 1) == (w.theta == 'H') else 'falsch'}." if w.cascade_start is not None else "Es entsteht in dieser Welt keine Kaskade; jeder Betrieb nutzt sein Signal."))
    st.plotly_chart(Z.build_world(view), width="stretch", key="world_chart")
    st.caption("Oben: die öffentliche Wahrscheinlichkeit für „Format gut“ vor jedem Betrieb (grau) und seine Handlung. Unten: sein privates Signal. Gepunktet: Beginn der Kaskade, gestrichelt rot: ein öffentlicher Hinweis.")
    col_a, col_b = st.columns(2)
    with col_a:
        cap = float(FO.cascade_cap(M.dec(settings.q))) if default_case else None
        st.plotly_chart(Z.build_accuracy(view, cap), width="stretch", key="acc_chart")
        st.caption("Richtigkeit des n-ten Betriebs über alle Läufe und beide Zustände: Kette exakt, Simulation als Punkte, dazu ein Signal allein und die Mehrheit unabhängiger Signale"
                   + (" und der Deckel der Kaskade q²/(q²+(1−q)²)." if cap is not None else "."))
    with col_b:
        st.plotly_chart(Z.build_cascade_share(view), width="stretch", key="share_chart")
        st.caption("Anteil der Welten, in denen der n-te Betrieb sein Signal nicht mehr nutzt (Kaskade): exakt und simuliert.")
else:
    st.markdown("## 🕸️ Eine kleine Gruppe, exakt aufgezählt")
    if settings.tie == M.TIE_COIN:
        st.info("Die Münze als Gleichstandsregel kann die Aufzählung nicht (sie zählt alle Signalfolgen, nicht alle Münzwürfe); hier gilt stattdessen das eigene Signal. Kette und Simulation rechnen mit der Münze.")
    if settings.share > 0 and settings.n_net > C.TYPES_MAX_N:
        st.info(f"Mit guten Beratern hat jede Folge zwei Bits je Betrieb (4ⁿ): gerechnet wird mit {C.TYPES_MAX_N} statt {settings.n_net} Betrieben.")
    if settings.share > 0 and settings.obs in NW.RANDOM_KINDS and settings.n_struct > 3:
        st.info("Mit guten Beratern wird über höchstens 3 Zufallsstrukturen gemittelt.")
    with st.spinner("Zähle alle Signalfolgen …"):
        nview = _net(settings)
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Richtigkeit letzter", V.pct(nview.measures["last"], 1), help="Gemittelt über die gezogenen Strukturen.")
    m2.metric("Mittel zweite Hälfte", V.pct(nview.measures["late"], 1), help="Mittel der Richtigkeit der Betriebe ab der Mitte der Gruppe.")
    m3.metric("Letzte fünf alle falsch", V.pct(nview.measures["herd_wrong"], 1), help="Anteil der Welten, in denen die letzten fünf Betriebe alle falsch handeln (Zustände mit dem Vorwissen gewichtet).")
    m4.metric("Strukturen / Betriebe", f"{nview.structures} / {nview.n}", help="Zahl der gemittelten Zufallsstrukturen und Zahl der Betriebe in der Aufzählung.")
    st.markdown("#### ❓ Kernfrage: Wer sieht wen, und was bleibt von der Information übrig?")
    v_net = V.verdict_net(nview)
    show(v_net)
    verdicts.append(v_net)
    table(V.net_rows(nview))
    st.plotly_chart(Z.build_net_accuracy(nview), width="stretch", key="net_chart")
    st.caption("Richtigkeit je Betrieb, gemittelt über die Strukturen: gewählte Beobachtung, alle Vorgänger sichtbar, keine Beobachtung (jeweils mit den übrigen Einstellungen der Seitenleiste).")

# --- Experimente ---------------------------------------------------------------------------------------------------------------------------
st.markdown("---")
st.subheader("🔬 Experimente")
tabs = st.tabs(["1 Kette und Formel", "2 Gedeckelt gegen Mehrheit", "3 Gleichstand und Kosten", "4 Hinweis von außen", "5 Preis folgt der Meinung", "6 Nur Nachbarn sehen", "7 Gute Berater", "8 Konformität"])


def live_button(label: str, key: str, help_text: str) -> bool:
    """▶️-Knopf: merkt sich die Einstellungen, für die gerechnet wurde; true, solange diese Einstellungen noch gelten."""
    if st.button(label, key=key, help=help_text):
        st.session_state[f"{key}_signature"] = settings
    return st.session_state.get(f"{key}_signature") == settings


with tabs[0]:
    st.subheader("🔬 Experiment E1: Formel, Kette, Aufzählung und Simulation")
    st.caption("Erwartung: Kosten ½, Vorwissen ½ und Gleichstand „eigenes Signal“ geben die geschlossene Formel (1−q)²/(q²+(1−q)²) für die falsche Kaskade im guten Fall. Drei unabhängige Rechenwege sollen übereinstimmen. "
               "Befund: die Tabelle und das Verdikt darunter (Läufe und Zufalls-Seed aus der Seitenleiste).")
    rows1 = _e1(settings.runs, settings.seed)
    table(V.e1_table(rows1))
    v1 = V.verdict_e1(rows1)
    show(v1)
    verdicts.append(v1)
    st.caption("Handinstanz: bei q = 2/3 und drei Betrieben ist die Richtigkeit des dritten 20/27 (Kaskaden 4/9 und 1/9, offen 4/9); sie steht als Test in tests/conftest.py.")

with tabs[1]:
    st.subheader("🔬 Experiment E2: Wie viel Information geht verloren?")
    st.caption("Erwartung: Die Kaskade ist bei q²/(q²+(1−q)²) gedeckelt, die Mehrheit unabhängiger Signale nicht. Befund: der n-te Betrieb gegen die Mehrheit von n Signalen (Güte q aus der Seitenleiste), darunter die Deckel über fünf Güten.")
    rows2 = _e2(settings.q)
    table(V.e2_table(rows2))
    st.plotly_chart(Z.build_lines({"Kaskade": ([str(r["n"]) for r in rows2], [r["cascade"] for r in rows2], None),
                                   "Mehrheit unabhängiger Signale": ([str(r["n"]) for r in rows2], [r["majority"] for r in rows2], None)},
                                  "Betriebe n", "Wahrscheinlichkeit, richtig zu handeln", yrange=[0.4, 1.02], categorical=True), width="stretch", key="e2_chart")
    cap_rows = _e2cap()
    table(V.e2_cap_table(cap_rows))
    v2 = V.verdict_e2(rows2, cap_rows)
    show(v2)
    verdicts.append(v2)
    st.caption("Im Standardfall (Kosten ½, Vorwissen ½, eigenes Signal): die ersten beiden Betriebe sind so gut wie allein, ab dem dritten besser, das Mittel der ersten 40 liegt über dem Einzelsignal, aber die Mehrheit unabhängiger Signale liegt bei großen n höher als jede Kaskade (Tabelle): Beobachten hilft dem Einzelnen mehr als der Gesamtheit.")

with tabs[2]:
    st.subheader("🔬 Experiment E3: Wer trägt die Kosten des Gleichstands?")
    st.caption("Erwartung: Die Gleichstandsregel ändert die Fehlerrate der Kaskade; Kosten und Vorwissen wählen die Art des Fehlers. Befund: vier Regeln mit q, c, Vorwissen und n aus der Seitenleiste; darunter Kosten, Vorwissen und zu hohe Kosten gegen die Güte (n = 40).")
    tie_rows = _e3tie(settings.q, settings.c, settings.pH, settings.n, "x")
    table(V.e3_tie_table(tie_rows))
    v3 = V.verdict_e3(tie_rows)
    show(v3)
    verdicts.append(v3)
    st.markdown("**Kosten** (Güte q aus der Seitenleiste, Vorwissen ½, Gleichstand eigenes Signal, n = 40)")
    cost_rows = _e3cost(settings.q)
    table(V.e3_cost_table(cost_rows))
    st.markdown("**Vorwissen** (Güte 0,6, Kosten ½)")
    table(V.e3_prior_table(_e3prior()))
    st.markdown("**Zu hohe Kosten gegen die Güte** (Güte 0,6, Vorwissen ½)")
    weak_rows = _e3weak()
    table(V.e3_weak_table(weak_rows))
    v3c = V.verdict_e3_cost(cost_rows, weak_rows)
    show(v3c)
    verdicts.append(v3c)

with tabs[3]:
    st.subheader("🔬 Experiment E4: Wie stark muss ein Hinweis von außen sein?")
    st.caption(f"Erwartung: Ein allen bekannter Hinweis gegen die Richtung einer falschen Kaskade beendet sie, wenn er gut genug ist. Befund: bedingt auf eine falsche Kaskade nach {V.HINT_T0} Betrieben im guten Fall, Richtigkeit des 1., 5. und 30. Betriebs danach; "
               "Güte q aus der Seitenleiste, Kosten ½, Vorwissen ½, Gleichstand eigenes Signal. Die letzte Spalte ist unbedingt (beide Zustände, Hinweis vor Betrieb 11): dort sieht man, dass auch die Nullen der Spalten davor kein toter Zweig sind.")
    d4 = _e4(settings.q)
    table(V.e4_table(d4))
    v4 = V.verdict_e4(d4)
    show(v4)
    verdicts.append(v4)
    st.caption(f"Grenzen aus der Rechnung von Hand (Chance r = q/(1−q) des Signals, r_p des Hinweises): wirkungslos für r_p < r, die Betriebe sind wieder informativ für r ≤ r_p ≤ r³, eine neue Kaskade entsteht für r_p > r³; "
               f"für q = {V.de(d4['q'], 2)} heißt das qp von {V.de(d4['lo'], 2)} bis {V.de(d4['hi'], 3)}. Der Hinweis selbst liegt mit Wahrscheinlichkeit 1 − qp falsch und vertieft dann die Kaskade.")

with tabs[4]:
    st.subheader("🔬 Experiment E5: Ein Preis, der der Meinung folgt")
    st.caption("Erwartung: Folgt die Schwelle der öffentlichen Chance, verrät jede Handlung das Signal. Befund: die Handlung jedes Betriebs bleibt so gut wie ein einzelnes Signal, aber ein Beobachter aller Handlungen lernt weiter (Güte q aus der Seitenleiste, Kosten ½).")
    rows5 = _e5(settings.q)
    table(V.e5_table(rows5))
    st.plotly_chart(Z.build_lines({"Beobachter, Preis folgt": ([str(r["k"]) for r in rows5], [r["obs_follows"] for r in rows5], None),
                                   "Beobachter, fester Preis": ([str(r["k"]) for r in rows5], [r["obs_fixed"] for r in rows5], None),
                                   "Handlung, Preis folgt": ([str(r["k"]) for r in rows5], [r["act_follows"] for r in rows5], None)},
                                  "Betriebe k", "Wahrscheinlichkeit, richtig zu liegen", yrange=[0.4, 1.02], categorical=True), width="stretch", key="e5_chart")
    v5 = V.verdict_e5(rows5)
    show(v5)
    verdicts.append(v5)

with tabs[5]:
    st.subheader("🔬 Experiment E6: Dünne Netze")
    st.caption(f"Erwartung: Wer weniger sieht, hat weniger falsche Herden, aber auch weniger Richtigkeit. Befund: n = {XP.NET_N} Betriebe, exaktes Bayes-Gleichgewicht, Kosten ½, Vorwissen ½, Gleichstand eigenes Signal. "
               + (f"Vorgerechnet: {meas['blocks']} Blöcke zu je {meas['net_structs']} zufälligen Strukturen (Reihenfolge zufällig); ± ist der Standardfehler der Blöcke. Die letzten fünf Betriebe heißen „falsch“, wenn alle falsch handeln." if meas else ""))
    if meas:
        e6_q = st.selectbox("Güte q", XP.NET_QS, index=1, key="e6_q", format_func=lambda x: V.de(x, 1))
        rows6 = V.net_meas_rows(meas, e6_q)
        table(V.net_meas_table(rows6))
        st.plotly_chart(Z.build_bars([r["label"] for r in rows6], {"Richtigkeit letzter Betrieb": [r["last"]["mean"] for r in rows6], "letzte fünf alle falsch": [r["herd_wrong"]["mean"] for r in rows6]},
                                     "Anteil", errors={"Richtigkeit letzter Betrieb": [r["last"]["se"] for r in rows6], "letzte fünf alle falsch": [r["herd_wrong"]["se"] for r in rows6]}, yrange=[0, 1.02], height=380),
                        width="stretch", key="e6_chart")
        st.markdown("**Skala** (Güte 0,7): Ring gegen alle Vorgänger bei wachsender Gruppe")
        sc = V.scale_rows(meas)
        table(V.scale_table(sc))
        v6 = V.verdict_e6(V.net_meas_rows(meas, 0.7), sc)
        show(v6)
        verdicts.append(v6)
    st.markdown("**Mit den Reglern der Seitenleiste nachrechnen** (Güte q und Betriebe in der Gruppe der Seitenleiste; Fenster 1 bis 5 gegen alle Vorgänger)")
    if live_button("▶️ Fenster nachrechnen", "e6_button", "Rechnet die fünf Fenster und die Vergleichsrechnung mit allen Vorgängern; rund eine Sekunde."):
        with st.spinner("Zähle Signalfolgen …"):
            wrows = _windows(settings.q, settings.n_net)
        table(V.window_table(wrows))
        st.caption(f"Güte {V.de(settings.q, 2)}, {settings.n_net} Betriebe, Kosten ½, Vorwissen ½, Gleichstand eigenes Signal (unabhängig von den übrigen Reglern).")

with tabs[6]:
    st.subheader("🔬 Experiment E7: Wenige gute Berater")
    st.caption(f"Erwartung: Wenige gute Betriebe lösen falsche Herden auf. Befund: {XP.TYPES_N} Betriebe, jeder ist mit Wahrscheinlichkeit π „gut“ (Güte qh), sonst „schlecht“ (ql); die eigene Güte kennt nur er. "
               "Zum Vergleich gleichartige Betriebe mit derselben mittleren Güte (Kette). Vorgerechnet, exakte Aufzählung aller (Güte, Signal)-Folgen.")
    if meas:
        trows = V.types_rows(meas)
        table(V.types_table(trows))
        v7 = V.verdict_e7(trows)
        show(v7)
        verdicts.append(v7)
    st.markdown("**Mit den Reglern der Seitenleiste nachrechnen** (q als schlechte Güte, Güte und Anteil der guten Betriebe aus der Seitenleiste; 10 Betriebe)")
    if live_button("▶️ Berater nachrechnen", "e7_button", "Zählt alle 4^10 Folgen aus (Güte, Signal); rund eine Sekunde."):
        with st.spinner("Zähle über eine Million Folgen …"):
            row = _types_live(settings.q, settings.qg, settings.share)
        table(V.types_table([row]))

with tabs[7]:
    st.subheader("🔬 Experiment E8: Konformitätsprämie (Messerkante)")
    st.caption(f"Erwartung: Ein Zusatznutzen, wenn man tut, was die Gesehenen tun, sperrt das Lernen. Befund: {V.E8_N} Betriebe, alle sichtbar, Güte q aus der Seitenleiste, Gleichstand eigenes Signal, Vorwissen ½. "
               "Die Auszahlung hängt hier erstmals von den Handlungen anderer ab: das ist die Brücke zu den Koordinationsspielen. **Ehrlich als Messerkante:** bei Kosten ½ entscheidet die kleinste Prämie einen Gleichstand.")
    rows8 = _e8(settings.q)
    table(V.e8_table(rows8))
    v8 = V.verdict_e8(rows8, settings.q)
    show(v8)
    verdicts.append(v8)

# --- Verwandte Demos -----------------------------------------------------------------------------------------------------------------------
st.markdown("---")
st.subheader("🔗 Verwandte Demos")
st.markdown(T.RELATED)

# --- Grenzen -------------------------------------------------------------------------------------------------------------------------------
st.markdown("---")
st.subheader("🚧 Wo die Annahmen enden")
st.markdown(T.ASSUMPTIONS_MARKDOWN)

st.markdown("---")
with st.expander("📐 Mathematische Formulierung"):
    # erklaerseite:lesehilfe:start (erzeugt von tools/set_demo_explainer.py (Website-Repo) aus tools/content/explainers/informationskaskaden-erklaert.json, nicht von Hand ändern)
    st.markdown(
        r"""
**Lesehilfe.** Gegeben sind die Güte $q$ des privaten Signals, die Kosten $c$, das Vorwissen $p_H$ und die Gleichstandsregel. Gesucht sind die Handlung jedes Betriebs und die Wahrscheinlichkeit, dass er richtig handelt.

| Symbol | Bedeutung |
|---|---|
| $q$ | Wie oft der private Probelauf (Signal) stimmt |
| $r$ | Gewicht eines Signals, $q/(1-q)$ |
| $o$ | öffentliche Chance: Wahrscheinlichkeit für gut geteilt durch die für schlecht, nur aus beobachteten Handlungen |
| $k$ | Schwelle $c/(1-c)$: übernehmen, wenn die eigene Chance darüber liegt |
| $d$ | Signale für gut minus Signale für schlecht unter den Betrieben, deren Handlung noch etwas verrät |

[Schritt für Schritt erklärt, mit Herleitung und Literatur](https://sebastianhanisch.net/informationskaskaden-erklaert.html#fachleute)
        """
    )
    # erklaerseite:lesehilfe:end
    st.markdown(T.MATH_MARKDOWN)

st.markdown("---")
st.subheader("📄 Ergebnisse als PDF")
if st.button("PDF erstellen", key="pdf_button"):
    from ikd_pdf_export import build_pdf
    st.session_state["pdf_bytes"] = build_pdf(settings, view if not S.is_net(settings) else nview, verdicts)
if st.session_state.get("pdf_bytes"):
    st.download_button("⬇️ PDF herunterladen", st.session_state["pdf_bytes"], file_name="informationskaskaden.pdf", mime="application/pdf", key="pdf_download")

st.markdown("---")
st.caption(
    "Diese Demo ist Teil des Portfolios von [Sebastian Hanisch](https://sebastianhanisch.net) – "
    "Operations Research und Machine Learning ([Über mich](https://sebastianhanisch.net/ueber-mich.html)). "
    "Mehr zur Reihe: [Koordinationsspiele: von Gleichwahl bis Kaskade](https://sebastianhanisch.net/konzepte-koordinationsspiele.html)."
)
