# ─── Générateurs de graphiques Plotly ─────────────────────────────────────────
# Chaque fonction reçoit un DataFrame RFM et retourne un JSON prêt pour le front.

import json
import plotly.express as px
import plotly.graph_objects as go
import plotly.utils
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler

from config import COULEURS

# Style commun à tous les graphiques
_FONT      = dict(family="Inter, sans-serif", size=12, color="#6b7280")
_GRID_CFG  = dict(showgrid=True, gridcolor="#f0f0f0", zeroline=False)


def _to_json(fig) -> str:
    return json.dumps(fig, cls=plotly.utils.PlotlyJSONEncoder)


def generer_scatter(rfm) -> str:
    """Scatter Récence vs Montant, taille = Fréquence."""
    fig = px.scatter(
        rfm,
        x="Recency", y="Monetary",
        color="Nom_Segment", size="Frequency",
        size_max=30,
        hover_data={"CustomerID": True, "Frequency": True, "Monetary": ":.2f", "Recency": True},
        color_discrete_map=COULEURS,
        template="plotly_white",
    )
    fig.update_layout(
        height=340,
        margin=dict(l=50, r=16, t=16, b=60),
        paper_bgcolor="white", plot_bgcolor="#fafafa",
        showlegend=True,
        legend=dict(orientation="h", y=-0.3, font=dict(size=11)),
        xaxis_title="Récence (jours)", yaxis_title="Montant (£)",
        font=_FONT,
    )
    fig.update_xaxes(**_GRID_CFG)
    fig.update_yaxes(**_GRID_CFG)
    return _to_json(fig)


def generer_pie(rfm) -> str:
    """Donut de répartition par segment."""
    counts = rfm.groupby("Nom_Segment").size().reset_index(name="Nombre")
    fig = px.pie(
        counts,
        names="Nom_Segment", values="Nombre",
        color="Nom_Segment",
        color_discrete_map=COULEURS,
        hole=0.52,
        template="plotly_white",
    )
    fig.update_traces(
        textposition="inside", textinfo="percent",
        hovertemplate="%{label}<br>%{value} clients (%{percent})<extra></extra>",
    )
    fig.update_layout(
        showlegend=True,
        legend=dict(orientation="h", y=-0.15, font=dict(size=11)),
        height=340,
        margin=dict(l=16, r=16, t=16, b=60),
        paper_bgcolor="white",
        font=_FONT,
    )
    return _to_json(fig)


def generer_elbow(rfm) -> str:
    """Courbe du coude pour valider k=4."""
    scaler     = StandardScaler()
    rfm_scaled = scaler.fit_transform(rfm[["Recency", "Frequency", "Monetary"]])

    K_range = range(2, 10)
    inertia = []
    for k in K_range:
        km = KMeans(n_clusters=k, random_state=42, n_init=10)
        km.fit(rfm_scaled)
        inertia.append(km.inertia_)

    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=list(K_range), y=inertia,
        mode="lines+markers",
        marker=dict(size=8, color="#3b82f6", line=dict(color="white", width=2)),
        line=dict(width=2, color="#3b82f6"),
        name="Inertie",
        hovertemplate="k=%{x}<br>Inertie=%{y:.0f}<extra></extra>",
    ))
    fig.add_annotation(
        x=4, y=inertia[2], text="k = 4",
        showarrow=True, arrowhead=2,
        arrowcolor="#f59e0b",
        font=dict(color="#f59e0b", size=12, family="Inter, sans-serif"),
        ax=50, ay=-35,
    )
    fig.update_layout(
        xaxis_title="Nombre de clusters k", yaxis_title="Inertie",
        template="plotly_white",
        height=260,
        margin=dict(l=60, r=20, t=16, b=50),
        paper_bgcolor="white", plot_bgcolor="#fafafa",
        showlegend=False,
        font=_FONT,
    )
    fig.update_xaxes(**_GRID_CFG, dtick=1)
    fig.update_yaxes(**_GRID_CFG)
    return _to_json(fig)
