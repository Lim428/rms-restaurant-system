from __future__ import annotations
import streamlit as st
from modules.restaurant import RestaurantSystem
from modules.ui_theme import inject_theme, hero
from modules.waiter_sections import (
    render_assistance_queue,
    render_floor_map,
    render_ready_to_serve,
    render_all_active_orders,
    render_payment_history,
)

st.set_page_config(page_title="RMS — Waiter", page_icon="🧑‍🍳", layout="wide")
inject_theme(hide_sidebar_nav=True, hide_app_menu=True)

if "system" not in st.session_state:
    st.session_state.system = RestaurantSystem()
system: RestaurantSystem = st.session_state.system

auth = st.session_state.get("auth")
if not auth or auth.get("role") != "waiter":
    st.error("Please log in as Waiter from the main page.")
    st.page_link("main.py", label="Go to Login", icon="🔐")
    st.stop()

with st.sidebar:
    st.header("Waiter")
    st.success(f"{auth.get('name')} ({auth.get('email')})")
    if st.button("Sign out", use_container_width=True):
        st.session_state.pop("auth", None)
        try: st.switch_page("main.py")
        except Exception: st.rerun()

hero("Waiter Dashboard", "Track tables and serve ready orders", "🧑‍🍳")

# === Sections (unchanged logic, just organized) ===
render_assistance_queue(system)
render_floor_map(system)
render_ready_to_serve(system, served_by_name=auth.get("name","Waiter"))
render_all_active_orders(system)
render_payment_history(system)
