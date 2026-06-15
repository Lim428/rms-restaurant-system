# modules/ui_theme.py
from __future__ import annotations
import streamlit as st

def inject_theme(hide_sidebar_nav: bool = True, hide_app_menu: bool = True, hide_sidebar_entirely: bool = False):
    """
    Light, elegant theme using Sage-Green & Sand-Beige palette.
    All logic untouched — only visuals updated.
    """
    parts = []

    if hide_sidebar_entirely:
        parts.append("section[data-testid='stSidebar']{display:none!important;}")

    if hide_sidebar_nav:
        parts.append("[data-testid='stSidebarNav']{display:none!important;}")

    if hide_app_menu:
        parts.append("header [data-testid='baseButton-headerNoPadding']{display:none!important;}")

    # Light aesthetic palette
    parts.append("""
    :root {
      --bg-color: #f7f6f2;
      --card-color: #ffffff;
      --accent: #8ba888;         /* sage green */
      --accent-hover: #6e8e6a;
      --beige: #e8e2d9;          /* sand beige */
      --border: #d6d3cd;
      --text-main: #2b2b2b;
      --muted: #666;
      --shadow: 0 4px 14px rgba(0,0,0,0.08);
      --radius: 14px;
      --font-head: 'Playfair Display', Georgia, serif;
      --font-body: 'Georgia', 'Times New Roman', serif;
    }

    html, body, [data-testid="stAppViewContainer"] > .main {
      background: var(--bg-color);
      color: var(--text-main);
      font-family: var(--font-body);
    }

    /* Global elements */
    h1,h2,h3,h4,h5,h6 {
      font-family: var(--font-head);
      color: var(--text-main);
      letter-spacing: 0.2px;
    }

    /* Card containers */
    .glass, .glass-lite {
      background: var(--card-color);
      border: 1px solid var(--border);
      border-radius: var(--radius);
      box-shadow: var(--shadow);
      padding: 20px 22px;
      color: var(--text-main);
    }

    .glass-lite {
      background: var(--beige);
    }

    /* Buttons */
    button[kind="primary"] {
      background: var(--accent)!important;
      color: #fff!important;
      border: none!important;
      border-radius: 8px!important;
      font-weight: 600!important;
      transition: background 0.2s ease-in-out!important;
      box-shadow: var(--shadow);
    }
    button[kind="primary"]:hover {
      background: var(--accent-hover)!important;
    }

    /* Radio / select / input */
    input, select, textarea, div[role="radiogroup"] label {
      color: var(--text-main)!important;
    }

    section[data-testid="stSidebar"] {
      background: var(--beige)!important;
      border-right: 1px solid var(--border);
    }

    /* Hero header */
    .page-hero {
      background: var(--card-color);
      border: 1px solid var(--border);
      border-radius: var(--radius);
      box-shadow: var(--shadow);
      padding: 22px 24px;
      margin-bottom: 16px;
    }
    .page-hero h1 {
      margin: 0;
      font-family: var(--font-head);
      font-size: 30px;
      color: var(--text-main);
    }
    .page-hero p {
      margin: 6px 0 0 0;
      color: var(--muted);
    }

    /* Light badges */
    .badge {
      display:inline-block;
      padding:4px 12px;
      border-radius:999px;
      font-weight:600;
      font-size:12px;
      background:var(--beige);
      color:var(--text-main);
    }

    /* Product card image hover */
    .menu-card {
      transition:transform 0.2s ease, box-shadow 0.2s ease;
    }
    .menu-card:hover {
      transform:translateY(-4px);
      box-shadow:0 8px 20px rgba(0,0,0,0.12);
    }
    """)

    st.markdown("<style>" + "\n".join(parts) + "</style>", unsafe_allow_html=True)


def hero(title: str, subtitle: str = "", icon: str = ""):
    st.markdown(
        f"""
        <div class="page-hero">
          <h1>{title}</h1>
          <p>{subtitle}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

def card_start():
    st.markdown('<div class="glass">', unsafe_allow_html=True)

def card_end():
    st.markdown('</div>', unsafe_allow_html=True)
