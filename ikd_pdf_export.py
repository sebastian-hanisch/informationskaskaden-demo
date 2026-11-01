"""PDF-Export (fpdf2, Kernschriften): Einstellungen, Kennzahlen und die Verdikte. Erst nach Klick erzeugt (DEMO-PLAYBOOK §1c)."""

from __future__ import annotations

from fpdf import FPDF

import ikd_constants as C
import ikd_evaluation as V
import ikd_scenario as S

_REPLACE = {"–": "-", "—": "-", "≤": "<=", "≥": ">=", "≠": "!=", "√": "Wurzel", "²": "2", "³": "3", "Σ": "Summe", "°": " Grad", "·": "*", "−": "-", "„": '"', "“": '"', "∞": "unendlich",
            "→": "->", "ε": "eps", "β": "beta", "α": "alpha", "θ": "theta", "λ": "lambda", "σ": "sigma", "π": "pi", "δ": "delta", "η": "eta", "Δ": "Delta", "×": "x", "κ": "kappa",
            "≈": "~", "½": "1/2", "…": "...", "‚": ",", "‘": "'", "’": "'", "”": '"', "µ": "mu", "∈": "in", "ä": "ae", "ö": "oe", "ü": "ue", "Ä": "Ae", "Ö": "Oe", "Ü": "Ue", "ß": "ss",
            "⁻": "^-", "⁰": "0", "¹": "1", "⁴": "4", "⁵": "5", "⁶": "6", "⁷": "7", "⁸": "8", "⁹": "9", "₀": "0", "₁": "1", "₂": "2", "ₘ": "m", "ₛ": "s", "ⁿ": "n", "⌈": "", "⌉": ""}


def _latin(text: str) -> str:
    """Kernschriften kennen nur Latin-1: Sonderzeichen und Umlaute ersetzen, Markdown-Sterne entfernen."""
    for a, b in _REPLACE.items():
        text = text.replace(a, b)
    return text.replace("**", "").replace("`", "").encode("latin-1", "replace").decode("latin-1")


def build_pdf(settings: S.Settings, view, verdicts: list[tuple[str, str]]) -> bytes:
    """`view`: V.ChainView (Kette) oder V.NetView (kleine Gruppe)."""
    pdf = FPDF()
    pdf.set_auto_page_break(auto=True, margin=15)
    pdf.add_page()
    pdf.set_font("Helvetica", "B", 15)
    pdf.cell(0, 9, _latin("Informationskaskaden: folgen, was die Vorgänger getan haben"), new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Helvetica", "", 10)
    s = settings
    common = f"Güte q = {V.de(s.q, 2)}; Kosten c = {V.de(s.c, 2)}; Vorwissen P(H) = {V.de(s.pH, 2)}; Gleichstandsregel: {s.tie}; Zufalls-Seed {s.seed}."
    if s.part == C.PART_NET:
        pdf.multi_cell(0, 5, _latin(f"Kleine Gruppe, exakt aufgezählt: {view.n} Betriebe, Beobachtung: {V.kind_label(s.obs, s.k_obs)}, {view.structures} Struktur(en); Anteil guter Betriebe {V.de(s.share, 2)} "
                                    f"(Güte {V.de(s.qg, 2)}); Konformitätsprämie kappa = {V.de(s.kappa, 2)}. {common}"), new_x="LMARGIN", new_y="NEXT")
        pdf.ln(2)
        pdf.set_font("Helvetica", "B", 11)
        pdf.cell(0, 7, "Kennzahlen", new_x="LMARGIN", new_y="NEXT")
        pdf.set_font("Helvetica", "", 10)
        m = view.measures
        pdf.multi_cell(0, 5, _latin(f"Richtigkeit des letzten Betriebs: {V.pct(m['last'], 2)}; Mittel der zweiten Hälfte: {V.pct(m['late'], 2)}; letzte fünf alle falsch: {V.pct(m['herd_wrong'], 1)}; "
                                    f"alle Vorgänger sichtbar: {V.pct(view.measures_all['last'], 2)}; keine Beobachtung: {V.pct(view.measures_none['last'], 2)}."), new_x="LMARGIN", new_y="NEXT")
    else:
        sm = view.summary
        hint = "kein Hinweis" if S.hint_of(s) is None else f"Hinweis der Güte {V.de(s.qp, 2)} vor Betrieb {s.hint}"
        pdf.multi_cell(0, 5, _latin(f"Kette: {s.n} Betriebe, Preis: {s.price}, {hint}. {common} {V.thousands(s.runs)} Simulationsläufe."), new_x="LMARGIN", new_y="NEXT")
        pdf.ln(2)
        pdf.set_font("Helvetica", "B", 11)
        pdf.cell(0, 7, "Kennzahlen", new_x="LMARGIN", new_y="NEXT")
        pdf.set_font("Helvetica", "", 10)
        pdf.multi_cell(0, 5, _latin(f"Falsche Kaskade bei gutem Format: {V.pct(sm.false_H, 2)}; bei schlechtem Format: {V.pct(sm.false_L, 2)}; Betriebe mit Signalnutzung: {V.de(sm.informative_agents, 2)}; "
                                    f"Richtigkeit des letzten Betriebs: {V.pct(sm.acc[-1], 2)}; Mehrheit von {s.n} unabhängigen Signalen: {V.pct(view.majority_n, 2)}."), new_x="LMARGIN", new_y="NEXT")
    pdf.ln(2)
    pdf.set_font("Helvetica", "B", 11)
    pdf.cell(0, 7, "Verdikte", new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Helvetica", "", 10)
    for _, text in verdicts:
        pdf.multi_cell(0, 5, _latin(text), new_x="LMARGIN", new_y="NEXT")
        pdf.ln(1)
    pdf.set_font("Helvetica", "I", 8)
    pdf.multi_cell(0, 4, _latin("Bayes-Akteure, Signale und Güte sind Modellannahmen, keine Aussagen über echte Betriebe. Das Modell ist kein Koordinationsspiel im Auszahlungssinn. "
                                "Alle Zahlen sind eigene Rechnung, durch Handrechnung, drei Rechenwege und Simulation gestützt."), new_x="LMARGIN", new_y="NEXT")
    return bytes(pdf.output())
