from html import escape

import streamlit as st


def render_metrics(totals: dict) -> None:
    fields = [
        ("Films", "movies"),
        ("Utilisateurs", "users"),
        ("Évaluations", "ratings"),
        ("Genres", "genres"),
    ]
    items = [(label, f"{totals[key]:,}".replace(",", " ")) for label, key in fields]
    average = totals.get("average_rating")
    items.append(
        (
            "Note moyenne / 5",
            f"{average:.2f}".replace(".", ",") if average is not None else "—",
        )
    )
    st.html(
        '<div class="mg-kpis">'
        + "".join(
            f'<div class="mg-kpi"><small>{escape(label)}</small><strong>{escape(value)}</strong></div>'
            for label, value in items
        )
        + "</div>"
    )
