from __future__ import annotations
import streamlit as st
from modules.restaurant import RestaurantSystem
from modules.translation import LANGUAGES, get_translation, get_current_language, init_translation
from modules.customer_ui import (
    inject_customer_light_theme, hero_block,
    sidebar_customer, render_menu_grid, render_payment,
    render_current_orders, render_feedback
)

st.set_page_config(page_title="RMS — Customer", page_icon="🍽️", layout="wide")
inject_customer_light_theme()

# ----- Language -----
if "language" not in st.session_state:
    init_translation()
else:
    st.session_state["current_language"] = st.session_state["language"]

def t(k: str) -> str:
    return get_translation(k, get_current_language())

# ----- System / Auth -----
if "system" not in st.session_state:
    st.session_state.system = RestaurantSystem()
system: RestaurantSystem = st.session_state.system

auth = st.session_state.get("auth")
if not auth or auth.get("role") != "customer":
    st.error(t("Please log in as Customer from the main page."))
    st.page_link("main.py", label=t("Go to Login"))
    st.stop()

cust_name = auth.get("name", "")
cust_table = auth.get("table", "")

# ----- Sidebar + Header -----
page = sidebar_customer(
    t=t, cust_name=cust_name, cust_table=cust_table,
    LANGUAGES=LANGUAGES, get_current_language=get_current_language, system=system
)
hero_block(t("Customer Portal"), t("Order, Pay, Track, and Review"))

# ----- Pages -----
CATS = ["Rice", "Noodle", "Beverage", "Burger", "Dessert", "Others"]

if page == "Order Menu":
    render_menu_grid(t=t, system=system, cust_name=cust_name, cust_table=cust_table, cats=CATS)

elif page == "Payment":
    render_payment(t=t, system=system, cust_name=cust_name, cust_table=cust_table)

elif page == "Current Orders":
    render_current_orders(t=t, system=system, cust_name=cust_name)

elif page == "Feedback":
    render_feedback(t=t, system=system, cust_name=cust_name)
