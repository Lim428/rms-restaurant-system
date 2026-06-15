# pages/3_👨‍🍳_Chef.py
from __future__ import annotations
import streamlit as st
from modules.restaurant import RestaurantSystem
from modules.ui_theme import inject_theme, hero

st.set_page_config(page_title="RMS — Chef", page_icon="👨‍🍳", layout="wide")
inject_theme(hide_sidebar_nav=True, hide_app_menu=True)

if "system" not in st.session_state:
    st.session_state.system = RestaurantSystem()
system: RestaurantSystem = st.session_state.system

auth = st.session_state.get("auth")
if not auth or auth.get("role") != "chef":
    st.error("Please log in as Chef from the main page.")
    st.page_link("main.py", label="Go to Login", icon="🔐")
    st.stop()

with st.sidebar:
    st.header("Chef")
    st.success(f"{auth.get('name')} ({auth.get('email')})")
    if st.button("Sign out", use_container_width=True):
        st.session_state.pop("auth", None)
        try: st.switch_page("main.py")
        except Exception: st.rerun()

hero("Chef Dashboard", "Accept orders, cook, and mark ready", "👨‍🍳")

st.markdown('<div class="glass">', unsafe_allow_html=True)
st.subheader("🟡 Pending Orders (accept to start cooking)")
pending = system.list_orders_by_status("pending")
if not pending:
    st.info("No pending orders.")
else:
    for o in pending:
        c1, c2 = st.columns([4, 1])
        with c1:
            tbl = f" (Table {o['table']})" if o.get("table") else ""
            st.write(f"**#{o['id']}** — {o['qty']}× {o['dish']} for {o['customer']}{tbl}")
            
            # Show tags and preferences
            menu_item = next((item for item in system.menu if item["name"] == o["dish"]), None)
            if menu_item and menu_item.get("tags"):
                tag_labels = [system.MENU_TAGS.get(tag, tag) for tag in menu_item.get("tags", [])]
                st.caption("Tags: " + " ".join(tag_labels))
            
            # Show customization preferences
            if preferences := o.get("preferences"):
                st.markdown("**Customization:**")
                if "spice_level" in preferences:
                    st.caption(f"🌶️ Spice Level: {preferences['spice_level']}")
                if "sugar_level" in preferences:
                    st.caption(f"🍯 Sugar Level: {preferences['sugar_level']}")
                if "allergies" in preferences:
                    st.warning(f"⚠️ Allergy Alert: {', '.join(preferences['allergies'])}")
                if "notes" in preferences:
                    st.info(f"📝 Notes: {preferences['notes']}")
        with c2:
            if st.button(f"Accept #{o['id']}", type="primary", key=f"accept_{o['id']}"):
                system.mark_cooking(o["id"], chef_name=auth.get("name", "Chef"))
                st.success(f"Order #{o['id']} accepted (cooking).")
                st.rerun()
st.markdown('</div>', unsafe_allow_html=True)

st.markdown('<div class="glass" style="margin-top:12px">', unsafe_allow_html=True)
st.subheader("🟠 Cooking Orders (mark ready when done)")
cooking = system.list_orders_by_status("cooking")
if not cooking:
    st.info("No cooking orders.")
else:
    for o in cooking:
        c1, c2 = st.columns([4, 1])
        with c1:
            tbl = f" (Table {o['table']})" if o.get("table") else ""
            st.write(f"**#{o['id']}** — {o['qty']}× {o['dish']} for {o['customer']}{tbl}")
            st.caption(f"Chef: {o.get('chef','') or '-'}")
        with c2:
            if st.button(f"Mark Ready #{o['id']}", type="secondary", key=f"ready_{o['id']}"):
                system.mark_ready(o["id"], chef_name=auth.get("name", "Chef"))
                st.success(f"Order #{o['id']} marked ready.")
                st.rerun()
st.markdown('</div>', unsafe_allow_html=True)

st.markdown('<div class="glass" style="margin-top:12px">', unsafe_allow_html=True)
st.subheader("🟢 Ready Orders (waiter will serve)")
ready = system.list_orders_by_status("ready")
if not ready:
    st.info("No ready orders.")
else:
    for o in ready:
        tbl = f" (Table {o['table']})" if o.get("table") else ""
        st.write(f"**#{o['id']}** — {o['qty']}× {o['dish']} for {o['customer']}{tbl} — **READY**")
st.markdown('</div>', unsafe_allow_html=True)
