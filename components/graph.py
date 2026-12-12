from html import escape

import streamlit as st
from pyvis.network import Network

from components.charts import ACCENT

MOVIE_COLOR = ACCENT
USER_COLOR = "#6478B4"
GENRE_COLOR = "#C99535"


def graph_html(graph: dict) -> str:
    network = Network(
        height="500px",
        width="100%",
        directed=True,
        bgcolor="#FAFAF8",
        font_color="#202C30",
        cdn_resources="in_line",
    )
    movie_id = f"movie:{graph['movie_id']}"
    network.add_node(
        movie_id,
        label=graph["title"],
        title=escape(graph["title"]),
        color=MOVIE_COLOR,
        shape="dot",
        size=26,
    )
    for genre in graph["genres"]:
        genre_id = f"genre:{genre}"
        network.add_node(
            genre_id,
            label=genre,
            title=escape(genre),
            color=GENRE_COLOR,
            shape="dot",
            size=17,
        )
        network.add_edge(movie_id, genre_id, label="HAS_GENRE", title="HAS_GENRE")
    for user in graph["users"]:
        user_id = f"user:{user['user_id']}"
        network.add_node(
            user_id,
            label=f"Utilisateur {user['user_id']}",
            color=USER_COLOR,
            shape="dot",
            size=13,
        )
        network.add_edge(
            user_id,
            movie_id,
            label=f"{user['rating']:g}/5",
            title=f"RATED · Note : {user['rating']:g}/5",
        )
    network.set_options('''{
        "interaction": {"hover": true, "zoomView": true, "dragNodes": true},
        "edges": {"color": "#A4AEAB", "font": {"size": 11}, "smooth": false},
        "physics": {"stabilization": {"iterations": 100}}
    }''')
    return network.generate_html()


def render_graph(graph: dict) -> None:
    st.iframe(graph_html(graph), height=520)
