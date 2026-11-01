"""Plotly-Figuren (alle Achsen fest, fixedrange). Nur Darstellung: jede Zahl kommt fertig aus Kern, Auswertung oder Messreihe."""

from __future__ import annotations

import plotly.graph_objects as go
from plotly.subplots import make_subplots

import ikd_constants as C
import ikd_evaluation as V


def _base(fig: go.Figure, title: str | None = None, height: int = 340) -> go.Figure:
    fig.update_layout(title=title, height=height, margin=dict(l=55, r=15, t=45 if title else 15, b=55), legend=dict(orientation="h", y=-0.3, x=0))
    fig.update_xaxes(fixedrange=True)
    fig.update_yaxes(fixedrange=True)
    return fig


def build_world(view: V.ChainView) -> go.Figure:
    """Eine Welt: oben die öffentliche Wahrscheinlichkeit für „Format gut“ vor jedem Betrieb und seine Handlung (grün übernommen, orange abgelehnt, Kreuz = Betrieb ohne Signalnutzung);
    unten das private Signal jedes Betriebs."""
    w = view.world
    n = len(w.actions)
    xs = list(range(1, n + 1))
    fig = make_subplots(rows=2, cols=1, shared_xaxes=True, row_heights=[0.75, 0.25], vertical_spacing=0.06)
    fig.add_trace(go.Scatter(x=xs, y=list(w.chance_before), mode="lines", line=dict(color=C.COLOR_GREY, width=2, shape="hv"), name="öffentliche Wahrscheinlichkeit für „gut“", hoverinfo="skip"), row=1, col=1)
    for adopted, label, color in ((1, "übernommen", C.COLOR_ADOPT), (0, "abgelehnt", C.COLOR_REJECT)):
        for informative, symbol in ((True, "circle"), (False, "x")):
            pts = [(x, y) for x, y, a, inf in zip(xs, w.chance_before, w.actions, w.informative) if a == adopted and inf == informative]
            if not pts:
                continue
            fig.add_trace(go.Scatter(x=[p[0] for p in pts], y=[p[1] for p in pts], mode="markers", name=f"{label}{'' if informative else ' (ohne Signalnutzung)'}",
                                     marker=dict(color=color, symbol=symbol, size=9, line=dict(width=1, color="white") if informative else dict(width=2))), row=1, col=1)
    for signal, label, color in ((1, "Signal h", C.COLOR_ADOPT), (0, "Signal l", C.COLOR_REJECT)):
        sel = [x for x, s in zip(xs, w.signals) if s == signal]
        fig.add_trace(go.Scatter(x=sel, y=[signal] * len(sel), mode="markers", name=label, marker=dict(color=color, size=7, symbol="square")), row=2, col=1)
    if w.cascade_start is not None:
        fig.add_vline(x=w.cascade_start - 0.5, line=dict(color="rgba(120,120,120,0.8)", dash="dot"), row=1, col=1)
    if w.hint is not None:
        fig.add_vline(x=w.hint[0] - 0.5, line=dict(color=C.COLOR_WRONG, dash="dash"), row=1, col=1,
                      annotation_text="Hinweis " + ("+" if w.hint[1] > 0 else "−"), annotation_position="top")
    fig.update_yaxes(title="P(gut) öffentlich", range=[-0.03, 1.03], row=1, col=1)
    fig.update_yaxes(range=[-0.6, 1.6], tickvals=[0, 1], ticktext=["l", "h"], row=2, col=1)
    fig.update_xaxes(title="Betrieb Nr.", row=2, col=1, dtick=max(1, n // 10))
    return _base(fig, height=420)


def build_accuracy(view: V.ChainView, cap: float | None = None) -> go.Figure:
    """Richtigkeit des n-ten Betriebs: Kette (exakt), Simulation (Punkte), ein einzelnes Signal und die Mehrheit von n unabhängigen Signalen; optional der Deckel."""
    n = view.settings.n
    xs = list(range(1, n + 1))
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=xs, y=list(view.summary.acc), mode="lines", name="Kaskade (Kette, exakt)", line=dict(color=C.COLOR_ADOPT, width=3)))
    fig.add_trace(go.Scatter(x=xs, y=list(view.sim.acc), mode="markers", name=f"Simulation ({V.thousands(view.sim.runs)} Läufe)", marker=dict(color=C.COLOR_ADOPT, size=4, opacity=0.6)))
    fig.add_trace(go.Scatter(x=xs, y=list(view.majority_curve), mode="lines", name="Mehrheit von n unabhängigen Signalen", line=dict(color=C.COLOR_LINE, width=2, dash="dash")))
    fig.add_hline(y=view.settings.q, line=dict(color=C.COLOR_GREY, dash="dot"), annotation_text="ein Signal allein", annotation_position="bottom right")
    if cap is not None:
        fig.add_hline(y=cap, line=dict(color=C.COLOR_WRONG, dash="dot"), annotation_text="Deckel der Kaskade", annotation_position="top right")
    fig.update_xaxes(title="Betrieb Nr. n")
    fig.update_yaxes(title="Wahrscheinlichkeit, richtig zu handeln", range=[0.4, 1.02])
    return _base(fig)


def build_cascade_share(view: V.ChainView) -> go.Figure:
    """Anteil der Welten, in denen der n-te Betrieb sein Signal nicht mehr nutzt: exakt (Linie) und simuliert (Punkte)."""
    n = view.settings.n
    xs = list(range(1, n + 1))
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=xs, y=[1 - x for x in view.summary.informative], mode="lines", name="exakt", line=dict(color=C.COLOR_WRONG, width=3)))
    fig.add_trace(go.Scatter(x=xs, y=[1 - x for x in view.sim.informative], mode="markers", name="Simulation", marker=dict(color=C.COLOR_WRONG, size=4, opacity=0.6)))
    fig.update_xaxes(title="Betrieb Nr. n")
    fig.update_yaxes(title="Anteil ohne Signalnutzung", range=[-0.02, 1.02])
    return _base(fig, height=300)


def build_net_accuracy(view: V.NetView) -> go.Figure:
    """Richtigkeit je Betrieb in der kleinen Gruppe: gewählte Beobachtung, alle Vorgänger sichtbar, keine Beobachtung."""
    xs = list(range(1, view.n + 1))
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=xs, y=list(view.acc), mode="lines+markers", name=f"gewählt: {V.kind_label(view.settings.obs, view.settings.k_obs)}", line=dict(color=C.COLOR_ADOPT, width=3)))
    fig.add_trace(go.Scatter(x=xs, y=list(view.acc_all), mode="lines", name="alle Vorgänger", line=dict(color=C.COLOR_LINE, width=2, dash="dash")))
    fig.add_trace(go.Scatter(x=xs, y=list(view.acc_none), mode="lines", name="keine Beobachtung", line=dict(color=C.COLOR_GREY, width=2, dash="dot")))
    fig.update_xaxes(title="Betrieb Nr.", dtick=1)
    fig.update_yaxes(title="Wahrscheinlichkeit, richtig zu handeln", range=[0.4, 1.02])
    return _base(fig)


def build_lines(series: dict[str, tuple[list, list, list | None]], xtitle: str, ytitle: str, yrange=None, categorical: bool = False) -> go.Figure:
    """Linien mit optionalen Fehlerbalken: series[name] = (x, y, Standardfehler oder None)."""
    fig = go.Figure()
    palette = [C.COLOR_ADOPT, C.COLOR_REJECT, C.COLOR_LINE, C.COLOR_WRONG, C.COLOR_GREY]
    for i, (name, (x, y, se)) in enumerate(series.items()):
        err = dict(type="data", array=se, visible=True) if se else None
        fig.add_trace(go.Scatter(x=x, y=y, mode="lines+markers", name=name, line=dict(color=palette[i % len(palette)], width=2.5), error_y=err))
    fig.update_xaxes(title=xtitle, type="category" if categorical else None)
    fig.update_yaxes(title=ytitle, range=yrange)
    return _base(fig)


def build_bars(categories: list[str], series: dict[str, list[float]], ytitle: str, errors: dict[str, list[float]] | None = None, yrange=None, height: int = 340) -> go.Figure:
    """Gruppierte Balken: je Serie eine Farbe, optional Fehlerbalken (Standardfehler)."""
    fig = go.Figure()
    palette = [C.COLOR_ADOPT, C.COLOR_REJECT, C.COLOR_LINE, C.COLOR_WRONG, C.COLOR_GREY]
    for i, (name, ys) in enumerate(series.items()):
        err = dict(type="data", array=errors[name], visible=True) if errors and name in errors else None
        fig.add_trace(go.Bar(x=categories, y=ys, name=name, marker_color=palette[i % len(palette)], error_y=err))
    fig.update_layout(barmode="group")
    fig.update_yaxes(title=ytitle, range=yrange)
    return _base(fig, height=height)
