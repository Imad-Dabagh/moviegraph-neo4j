import plotly.graph_objects as go
import streamlit as st

ACCENT = "#D53023"
SECONDARY_ACCENT = "#B76B63"


def render_chart(figure: go.Figure, key: str, height: int = 380) -> None:
    figure.update_layout(
        template="plotly_white",
        paper_bgcolor="#FAFAF8",
        plot_bgcolor="#FAFAF8",
        font=dict(family="Arial, sans-serif", color="#202C30", size=12),
        margin=dict(l=8, r=12, t=12, b=8),
        height=height,
        showlegend=False,
        separators=", ",
    )
    figure.update_xaxes(gridcolor="#E6EBE7", zeroline=False)
    figure.update_yaxes(gridcolor="#E6EBE7", zeroline=False)
    st.plotly_chart(figure, width="stretch", key=key, config={"displaylogo": False})


def bar_chart(
    rows: list[dict],
    category: str,
    value: str,
    labels: dict,
    key: str,
    horizontal: bool = False,
    color: str = ACCENT,
) -> None:
    if not rows:
        st.info("Aucune donnée disponible.")
        return
    categories = [row[category] for row in rows]
    values = [row[value] for row in rows]
    figure = go.Figure(
        go.Bar(
            x=values if horizontal else categories,
            y=categories if horizontal else values,
            orientation="h" if horizontal else "v",
            marker_color=color,
            hovertemplate=(
                f"%{{y}}<br>{labels[value]} : %{{x:,.2f}}<extra></extra>"
                if horizontal
                else f"%{{x}}<br>{labels[value]} : %{{y:,}}<extra></extra>"
            ),
        )
    )
    figure.update_layout(
        xaxis_title=labels[value if horizontal else category],
        yaxis_title=labels[category if horizontal else value],
    )
    if horizontal:
        figure.update_yaxes(autorange="reversed")
    render_chart(figure, key, height=450 if horizontal else 280)


def line_chart(
    rows: list[dict], key: str, value_label: str, color: str = ACCENT
) -> None:
    if not rows:
        st.info("Aucune donnée disponible.")
        return
    figure = go.Figure(
        go.Scatter(
            x=[row["year"] for row in rows],
            y=[row["count"] for row in rows],
            mode="lines+markers",
            line=dict(color=color, width=2),
            marker=dict(size=4),
            hovertemplate="Année : %{x}<br>" + value_label + " : %{y:,}<extra></extra>",
        )
    )
    figure.update_layout(xaxis_title="Année", yaxis_title=value_label)
    figure.update_xaxes(tickformat="d")
    render_chart(figure, key)
