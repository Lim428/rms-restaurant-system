from __future__ import annotations
from pathlib import Path
import streamlit as st
from typing import Callable, Dict, List

# ---------- Public API (call these from the page) ----------
def inject_customer_light_theme() -> None:
    """Inject Apple-like light theme and components. Visuals match your current design."""
    st.markdown("""
    <style>
    :root{
      --bg1:#f8fcff; --bg2:#eaf6ff;
      --text:#1a2b44; --muted:#506072;
      --accent1:#70c1ff; --accent2:#a8e3ff; --accent3:#2dd4bf;
      --glass:rgba(255,255,255,.6); --glass2:rgba(255,255,255,.8);
    }
    [data-testid="stHeader"],[data-testid="stToolbar"],header,[data-testid="stAppHeader"]{display:none!important;}
    .block-container{padding-top:12px!important;}
    [data-testid="stAppViewContainer"]{background:linear-gradient(160deg,var(--bg1),var(--bg2))!important;color:var(--text)!important;}
    section[data-testid="stSidebar"]{background:rgba(255,255,255,.65)!important;color:var(--text)!important;backdrop-filter:blur(18px);}
    section[data-testid="stSidebar"] *{color:var(--text)!important;}
    section[data-testid="stSidebar"] [data-testid="stSidebarNav"]{display:none!important;}
    header [data-testid="stSidebarNav"],[data-testid="stAppHeader"] [data-testid="stSidebarNav"]{display:none!important;}
    [data-testid="collapsedControl"]{display:none!important;}

    .hero{position:relative;padding:22px 28px;border-radius:20px;background:linear-gradient(135deg,#ffffff80,#f4fbff);
          border:1px solid rgba(0,0,0,.05);box-shadow:0 12px 30px rgba(0,0,0,.08);overflow:hidden;}
    .hero:before{content:"";position:absolute;inset:-2px;border-radius:22px;background:conic-gradient(from 90deg,#70c1ff,#2dd4bf,#a8e3ff,#70c1ff);
                 filter:blur(14px);opacity:.25;animation:spin 14s linear infinite;z-index:0;}
    @keyframes spin{from{transform:rotate(0)}to{transform:rotate(360deg)}}
    .hero>*{position:relative;z-index:1;}
    .hero .t1{font-size:34px;font-weight:900;letter-spacing:.3px;color:var(--text);}
    .hero .t2{color:#44556a;opacity:.9;}
    .ribbon{height:6px;background:linear-gradient(270deg,#70c1ff,#2dd4bf,#a8e3ff,#70c1ff);background-size:800% 800%;
            border-radius:999px;opacity:.9;margin:10px 0 2px 0;animation:gm 12s ease infinite;}
    @keyframes gm{0%{background-position:0% 50%}50%{background-position:100% 50%}100%{background-position:0% 50%}}

    .glass{background:var(--glass);backdrop-filter:blur(25px);border:1px solid rgba(255,255,255,.9);border-radius:18px;
           box-shadow:0 12px 32px rgba(0,0,0,.08);padding:24px;margin-top:18px;animation:fadeIn .6s ease;}
    @keyframes fadeIn{from{opacity:0;transform:translateY(20px)}to{opacity:1;transform:translateY(0)}}

    .menu-card{background:rgba(255,255,255,.7);backdrop-filter:blur(12px);border:1px solid rgba(0,0,0,.05);border-radius:16px;
               padding:14px;transition:all .25s ease;box-shadow:0 4px 16px rgba(0,0,0,.06);}
    .menu-card:hover{transform:translateY(-5px) scale(1.02);box-shadow:0 10px 24px rgba(112,193,255,.3);}
    .menu-card img{border-radius:14px;box-shadow:0 6px 14px rgba(0,0,0,.08);}

    div.stButton>button{background:linear-gradient(90deg,var(--accent1),var(--accent3));color:#fff;border:none;border-radius:10px;font-weight:700;
                        padding:.55em 1.3em;box-shadow:0 4px 12px rgba(112,193,255,.25);transition:all .2s ease;}
    div.stButton>button:hover{transform:translateY(-2px);box-shadow:0 8px 18px rgba(112,193,255,.4);}
    section[data-testid="stSidebar"] button{background:linear-gradient(90deg,var(--accent1),var(--accent3));color:#fff!important;border:none;border-radius:10px;font-weight:700;}
    section[data-testid="stSidebar"] button:hover{box-shadow:0 0 10px rgba(112,193,255,.4);}

    h1,h2,h3,h4,h5,strong,b{color:var(--text);} small,span,div,em,p{color:var(--text);}
    </style>
    """, unsafe_allow_html=True)

def hero_block(title: str, subtitle: str) -> None:
    st.markdown(f"""
    <div class="hero">
      <div class="t1">{title}</div>
      <div class="t2">{subtitle}</div>
      <div class="ribbon"></div>
    </div>
    """, unsafe_allow_html=True)

def sidebar_customer(
    *, t: Callable[[str], str],
    cust_name: str, cust_table: str,
    LANGUAGES: Dict[str, str], get_current_language: Callable[[], str],
    system,  # RestaurantSystem
) -> str:
    """Render sidebar and return selected page key."""
    with st.sidebar:
        st.header(f"👤 {cust_name}")
        st.caption(f"{t('Table')} {cust_table}")

        lang_display = list(LANGUAGES.keys())
        curr_name = next((k for k, v in LANGUAGES.items() if v == get_current_language()), lang_display[0])
        selected_lang = st.selectbox(t("Language"), lang_display, index=lang_display.index(curr_name))
        st.session_state.language = LANGUAGES[selected_lang]

        st.markdown("---")
        if st.button(t("Call Waiter")):
            system.request_assistance(cust_name, cust_table, "waiter")
            st.success(t("Waiter has been called!"))
        if st.button(t("Request Water")):
            system.request_assistance(cust_name, cust_table, "water")
            st.success(t("Water has been requested!"))
        st.markdown("---")

        pages = ["Order Menu", "Payment", "Current Orders", "Feedback"]
        translated = [t(p) for p in pages]
        selected = st.radio(t("Menu"), translated)
        page = pages[translated.index(selected)]

        if st.button(t("Sign out"), use_container_width=True):
            st.session_state.pop("auth", None)
            st.switch_page("main.py")

    return page

def render_menu_grid(
    *, t: Callable[[str], str], system, cust_name: str, cust_table: str,
    cats: List[str]
) -> None:
    """Menu grid + detail view state."""
    if "selected_dish" in st.session_state:
        _render_dish_detail(t=t, system=system, cust_name=cust_name, cust_table=cust_table)
        return

    _glass_open()
    st.subheader("🍽️ " + t("Menu"))

    grouped = {c: [] for c in cats}
    for m in system.menu:
        cat = (m.get("category") or "Others").strip() or "Others"
        cat = cat if cat in cats else "Others"
        grouped[cat].append(m)

    for cat in cats:
        items = grouped.get(cat, [])
        if not items:
            continue
        st.markdown(f"<h3 style='color:#1883b1;margin-top:22px;'>{t(cat)}</h3>", unsafe_allow_html=True)

        for i in range(0, len(items), 3):
            cols = st.columns(3)
            for col, item in zip(cols, items[i:i+3]):
                with col:
                    st.markdown('<div class="menu-card">', unsafe_allow_html=True)
                    _photo_or_placeholder(item.get("photo") or "")
                    st.markdown(f"<h5>{t(item['name'])}</h5>", unsafe_allow_html=True)
                    st.caption(f"${float(item['price']):.2f}")

                    if st.button(t("View Dish Details"), key=f"view_{item['id']}", use_container_width=True):
                        st.session_state["selected_dish"] = item["name"]
                        st.rerun()

                    qty = st.number_input(t("Qty"), min_value=1, max_value=20, value=1, key=f"qty_{item['id']}")
                    prefs = _customize_block(item_id=item["id"], tags=item.get("tags", []), t=t, system=system)
                    if st.button(t("Add to Order"), key=f"ord_{item['id']}", type="primary"):
                        system.place_order(cust_name, item["name"], qty=qty, table=cust_table, preferences=prefs)
                        if cust_table:
                            system.mark_table_ordered(cust_table)
                        st.success(f"{qty}× {t(item['name'])} {t('ordered.')}")
                        st.rerun()

                    st.markdown("</div>", unsafe_allow_html=True)
    _glass_close()

def render_payment(*, t, system, cust_name: str, cust_table: str) -> None:
    _glass_open()
    st.subheader("💳 " + t("Payment"))

    orders = system.list_unpaid_orders_by_customer(cust_name)
    if orders:
        for o in orders:
            st.markdown(
                f"<div style='background:rgba(255,255,255,.65);border-radius:10px;padding:10px;margin-bottom:6px;'>"
                f"<b>{t(o['dish'])}</b> × {o['qty']} "
                f"<span style='float:right;'>${o['price_each']*o['qty']:.2f}</span></div>",
                unsafe_allow_html=True,
            )
        total = system.compute_total_for_orders(orders)
        st.metric(t("Total To Pay"), f"${total:.2f}")

        methods = [t("Cash"), t("Bank Transfer"), t("Touch 'n Go eWallet")]
        choice = st.radio(t("Payment Method"), methods, horizontal=True)
        map_back = {t("Cash"): "cash", t("Bank Transfer"): "bank", t("Touch 'n Go eWallet"): "touchngo"}

        if st.button(t("Pay Now"), type="primary"):
            system.pay_orders(cust_name, orders, map_back[choice])
            if cust_table:
                system.mark_table_paid(cust_table)
            st.success(t("Payment successful. Thank you!"))
            st.rerun()
    else:
        st.info(t("No unpaid orders."))

    _glass_close()

def render_current_orders(*, t, system, cust_name: str) -> None:
    _glass_open()
    st.subheader("🧾 " + t("Your Current Orders"))
    status_colors = {"pending":"#a78bfa","cooking":"#70c1ff","ready":"#2dd4bf","served":"#facc15"}

    mine = system.list_unpaid_orders_by_customer(cust_name)
    if mine:
        for o in mine:
            col = status_colors.get(o.get("status", "pending"), "#ccc")
            st.markdown(
                f"<div style='background:rgba(255,255,255,.65);border-radius:10px;padding:12px;margin-bottom:8px;"
                f"border-left:6px solid {col};'><b>{t(o['dish'])}</b> × {o['qty']} "
                f"<span style='float:right;'>${o['price_each']*o['qty']:.2f}</span><br>"
                f"<small>{t('Status')}: {t(o.get('status','pending').capitalize())}</small></div>",
                unsafe_allow_html=True,
            )
        st.metric(t("Total"), f"${system.compute_total_for_orders(mine):.2f}")
    else:
        st.info(t("No current orders."))
    _glass_close()

def render_feedback(*, t, system, cust_name: str) -> None:
    _glass_open()
    st.subheader("⭐ " + t("Feedback"))

    fb = st.text_area(t("Your feedback"), height=120)
    c1, c2, c3 = st.columns(3)
    with c1: env = st.slider(t("Environment"), 1, 5, 5)
    with c2: food = st.slider(t("Food"), 1, 5, 5)
    with c3: serv = st.slider(t("Service"), 1, 5, 5)

    if st.button(t("Submit Feedback"), type="primary"):
        if not fb.strip():
            st.warning(t("Please enter some feedback."))
        else:
            avg = int(round((env + food + serv) / 3))
            system.add_feedback(cust_name, fb.strip(), rating=avg, env_rating=env, food_rating=food, service_rating=serv)
            st.success(t("Thanks for your feedback!"))
            st.rerun()
    _glass_close()

# ---------- Internal helpers ----------
def _glass_open():  st.markdown('<div class="glass">', unsafe_allow_html=True)
def _glass_close(): st.markdown('</div>', unsafe_allow_html=True)

def _photo_or_placeholder(photo_path: str, h: int = 160):
    if photo_path and Path(photo_path).exists():
        st.image(photo_path, use_container_width=True)
    else:
        st.markdown(
            f"<div style='width:100%;height:{h}px;background:rgba(255,255,255,.5);border-radius:14px;"
            f"display:flex;align-items:center;justify-content:center;color:#888;'>No Image</div>",
            unsafe_allow_html=True,
        )

def _customize_block(*, item_id: int, tags: List[str], t: Callable[[str], str], system) -> dict:
    prefs: dict = {}
    with st.expander(t("Customize Order")):
        if "spicy" in tags:
            sp = st.select_slider(t("Spice Level"), system.CUSTOMIZATION_OPTIONS["spice_level"], value="Regular", key=f"sp_{item_id}")
            if sp != "Regular": prefs["spice_level"] = sp
        su = st.select_slider(t("Sugar Level"), system.CUSTOMIZATION_OPTIONS["sugar_level"], value="Regular", key=f"su_{item_id}")
        if su != "Regular": prefs["sugar_level"] = su
        al = st.multiselect(t("Allergy Preferences"), system.CUSTOMIZATION_OPTIONS["allergies"], key=f"al_{item_id}")
        if al: prefs["allergies"] = al
        note = st.text_area(t("Special Instructions"), key=f"no_{item_id}")
        if note: prefs["notes"] = note
    return prefs

def _show_feedback_list_for_dish(*, t, system, dish_name: str):
    dish_feedback = [f for f in system.feedback if f.get("text") and dish_name.lower() in f.get("text","").lower()]
    if dish_feedback:
        for fb in sorted(dish_feedback, key=lambda x: x.get("ts",""), reverse=True):
            st.markdown(
                f"<div style='background:rgba(255,255,255,.65);border-radius:12px;padding:10px 14px;margin-bottom:8px;'>"
                f"<b>{fb.get('customer','')}</b> ⭐ {fb.get('rating',0)}/5<br>"
                f"<small>{fb.get('text','')}</small><br>"
                f"<span style='color:#607080;font-size:12px;'>{fb.get('ts','')}</span></div>",
                unsafe_allow_html=True,
            )
    else:
        st.info(t("No feedback yet for this dish."))

def _render_dish_detail(*, t, system, cust_name: str, cust_table: str):
    dish_name = st.session_state["selected_dish"]
    item = next((m for m in system.menu if m["name"] == dish_name), None)
    if not item:
        st.error(t("Dish not found."))
        st.session_state.pop("selected_dish", None)
        st.rerun()

    _glass_open()
    st.subheader(t(dish_name))

    c1, c2 = st.columns([1, 1.3])
    with c1:
        _photo_or_placeholder(item.get("photo") or "", h=220)
    with c2:
        st.markdown(f"<h4 style='color:#1883b1;'>${float(item['price']):.2f}</h4>", unsafe_allow_html=True)
        st.caption(f"{t('Category')}: {t(item.get('category','Others'))}")

    st.divider()
    st.markdown(f"### 💬 {t('Customer Feedback')}")
    _show_feedback_list_for_dish(t=t, system=system, dish_name=dish_name)

    st.divider()
    st.markdown(f"### {t('Give Your Feedback')}")
    fb_text = st.text_area(t("Your feedback"), height=120)
    c1, c2, c3 = st.columns(3)
    with c1: env = st.slider(t("Environment"), 1, 5, 5)
    with c2: food = st.slider(t("Food"), 1, 5, 5)
    with c3: serv = st.slider(t("Service"), 1, 5, 5)

    if st.button(t("Submit Feedback"), type="primary"):
        if fb_text.strip():
            avg = int(round((env + food + serv) / 3))
            fb_full = f"[{dish_name}] {fb_text.strip()}"
            system.add_feedback(cust_name, fb_full, rating=avg, env_rating=env, food_rating=food, service_rating=serv)
            st.success(t("Thanks for your feedback!"))
            st.rerun()
        else:
            st.warning(t("Please enter feedback."))

    if st.button("🔙 " + t("Back to Menu"), type="secondary"):
        st.session_state.pop("selected_dish", None)
        st.rerun()

    _glass_close()
