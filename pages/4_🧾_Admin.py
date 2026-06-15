from __future__ import annotations
import streamlit as st
from modules.restaurant import RestaurantSystem
from modules.ui_theme import inject_theme, hero
from modules.translation import get_translation, get_current_language, init_translation
import plotly.graph_objects as go
import pandas as pd
from datetime import datetime

st.set_page_config(page_title="RMS — Admin", page_icon="🧾", layout="wide")
inject_theme(hide_sidebar_nav=True, hide_app_menu=True)

# ---------- Isolated language for admin ----------
if "admin_language" not in st.session_state:
    init_translation()
    st.session_state.admin_language = get_current_language()
else:
    st.session_state["current_language"] = st.session_state["admin_language"]

def t(key: str) -> str:
    return get_translation(key, st.session_state.admin_language)

# ---------- Restaurant system ----------
if "system" not in st.session_state:
    st.session_state.system = RestaurantSystem()
system: RestaurantSystem = st.session_state.system

auth = st.session_state.get("auth")
if not auth or auth.get("role") != "admin":
    st.error(t("Please log in as Admin from the main page."))
    st.page_link("main.py", label=t("Go to Login"))
    st.stop()

# ---------- Sidebar ----------
with st.sidebar:
    st.header(t("Admin Panel"))
    from modules.translation import LANGUAGES
    lang_display = list(LANGUAGES.keys())
    current_lang_name = next((k for k, v in LANGUAGES.items() if v == st.session_state.admin_language), lang_display[0])
    selected_lang = st.selectbox(t("Language"), lang_display, index=lang_display.index(current_lang_name))
    st.session_state.admin_language = LANGUAGES[selected_lang]

    sections = [
        "Add / Delete Menu Items",
        "Sales Analytics",
        "Feedback by Customer",
        "Staff List",
        "Create / Edit Staff Account",
        "Change Password",
    ]
    translated = [t(s) for s in sections]
    selected = st.radio(t("Menu"), translated)
    section = sections[translated.index(selected)]

    if st.button(t("Sign out"), use_container_width=True):
        st.session_state.pop("auth", None)
        st.switch_page("main.py")

hero(t("Admin Dashboard"), t("Manage menu, staff, and sales analytics"))

# ---------- 1. ADD / DELETE MENU ITEMS ----------
if section == "Add / Delete Menu Items":
    st.markdown('<div class="glass">', unsafe_allow_html=True)
    st.subheader(t("Manage Menu Items"))

    tabs = st.tabs([t("Add Item"), t("Edit Items")])

    # --- Add Item ---
    with tabs[0]:
        st.markdown("### " + t("Add New Menu Item"))
        name = st.text_input(t("Dish Name"))
        price = st.number_input(t("Price"), min_value=0.0, step=0.1)
        photo = st.file_uploader(t("Upload Photo"), type=["jpg", "png", "jpeg"])
        dish_type = st.selectbox(
            t("Dish Type"),
            ["Rice", "Noodle", "Beverage", "Burger", "Dessert", "Others"],
            index=None,
            placeholder=t("Select dish type"),
        )

        if st.button(t("Add Item"), type="primary"):
            if not name.strip():
                st.warning(t("Please enter a dish name."))
            elif not dish_type:
                st.warning(t("Please select a dish type."))
            elif not photo:
                st.warning(t("Please upload a photo."))
            else:
                try:
                    # Preferred (new) signature supporting category
                    system.add_menu_item_with_photo(name.strip(), price, photo, category=dish_type)  # type: ignore[arg-type]
                except TypeError:
                    # Backward-compat: older RestaurantSystem without category kw
                    system.add_menu_item_with_photo(name.strip(), price, photo)  # type: ignore[misc]
                    # set the category manually
                    for m in system.menu:
                        if (m.get("name") or "").strip().lower() == name.strip().lower():
                            m["category"] = dish_type
                    # persist
                    try:
                        system._save()  # noqa: SLF001 (private save is fine for compatibility)
                    except Exception:
                        pass
                except Exception as e:
                    st.error(f"{t('Error')}: {e}")
                else:
                    st.success(t("Menu item added successfully!"))
                    st.rerun()

    # --- Edit Item ---
    with tabs[1]:
        st.markdown("### " + t("Edit or Delete Existing Items"))
        if not system.menu:
            st.info(t("No menu items found."))
        else:
            item_names = [m["name"] for m in system.menu]
            selected_item_name = st.selectbox(t("Select Item"), item_names)
            item = next((m for m in system.menu if m["name"] == selected_item_name), None)

            if item:
                new_name = st.text_input(t("Dish Name"), value=item["name"])
                new_price = st.number_input(t("Price"), min_value=0.0, step=0.1, value=float(item["price"]))
                new_photo = st.file_uploader(t("Replace Photo (optional)"), type=["jpg", "png", "jpeg"])
                all_types = ["Rice", "Noodle", "Beverage", "Burger", "Dessert", "Others"]
                new_type = st.selectbox(
                    t("Dish Type"),
                    all_types,
                    index=all_types.index(item.get("category", "Others")) if item.get("category", "Others") in all_types else 5,
                )

                c1, c2 = st.columns(2)
                with c1:
                    if st.button(t("Update Item"), type="primary"):
                        if not new_name.strip():
                            st.warning(t("Please enter a dish name."))
                        elif not new_type:
                            st.warning(t("Please select a dish type."))
                        else:
                            try:
                                # Preferred (new) signature supporting category
                                system.update_menu_item(item["id"], new_name.strip(), new_price, new_photo, category=new_type)  # type: ignore[arg-type]
                            except TypeError:
                                # Backward-compat: older RestaurantSystem without category kw
                                system.update_menu_item(item["id"], new_name.strip(), new_price, new_photo)  # type: ignore[misc]
                                # set the category manually
                                for m in system.menu:
                                    if m.get("id") == item["id"]:
                                        m["category"] = new_type
                                try:
                                    system._save()
                                except Exception:
                                    pass
                            except Exception as e:
                                st.error(f"{t('Error')}: {e}")
                            else:
                                st.success(t("Item updated successfully!"))
                                st.rerun()
                with c2:
                    if st.button(t("Delete Item"), type="secondary"):
                        system.delete_menu_item(item["id"])
                        st.success(t("Item deleted successfully!"))
                        st.rerun()
    st.markdown("</div>", unsafe_allow_html=True)

# ---------- 2. SALES ANALYTICS ----------
elif section == "Sales Analytics":
    st.markdown('<div class="glass">', unsafe_allow_html=True)
    st.subheader(t("Sales Analytics"))

    stats = system.get_analytics()
    c1, c2, c3, c4 = st.columns(4)
    c1.metric(t("Total Sales"), f"${stats['total_sales']:.2f}")
    c2.metric(t("Total Orders"), stats["total_orders"])
    c3.metric(t("Paid Orders"), stats["paid_orders"])
    c4.metric(t("Completion Rate"), f"{stats['completion_rate']:.1f}%")

    st.markdown("### 🌈 " + t("Visual Sales Overview"))

    # ----- Data prep -----
    menu_data = system.get_menu_analytics()  # by dish
    df_menu = pd.DataFrame([
        {"Dish": k, "Revenue": v["total_revenue"], "Orders": v["total_ordered"]}
        for k, v in menu_data.items()
    ])

    # daily revenue from payments
    pays = getattr(system, "payments", []) or []
    df_rev = pd.DataFrame([
        {"Date": (p.get("ts","")[:10]), "Revenue": float(p.get("total", 0))}
        for p in pays if p.get("ts")
    ])
    if not df_rev.empty:
        df_rev["Date"] = pd.to_datetime(df_rev["Date"], errors="coerce")
        df_rev = df_rev.dropna(subset=["Date"]).groupby("Date", as_index=False)["Revenue"].sum()

    # orders by category (map from orders to menu categories)
    menu_lookup = {m.get("name"): (m.get("category") or "Others") for m in system.menu}
    orders = getattr(system, "orders", []) or []
    df_cat = pd.DataFrame([
        {"Category": menu_lookup.get(o.get("dish"), "Others"), "Qty": int(o.get("qty", 1))}
        for o in orders
    ])
    if not df_cat.empty:
        df_cat = df_cat.groupby("Category", as_index=False)["Qty"].sum().sort_values("Qty", ascending=False)

    # payment distribution
    pay_data = stats.get("payment_methods", {})
    df_pay = pd.DataFrame({"Method": list(pay_data.keys()), "Count": list(pay_data.values())})

    # ratings distribution
    fb = getattr(system, "feedback", []) or []
    df_rate = pd.DataFrame([{"Rating": int(f.get("rating", 0))} for f in fb if f.get("rating") is not None])

    # Palette & layout
    gradient_colors = ["#89CFF0", "#7FFFD4", "#C9A0DC", "#A1C4FD", "#C2E9FB", "#D4FC79", "#FDE68A", "#FCA5A5"]
    base_layout = dict(
        plot_bgcolor="#ffffff",
        paper_bgcolor="#ffffff",
        font=dict(family="Inter, -apple-system, BlinkMacSystemFont, Segoe UI, Roboto, Helvetica, Arial, sans-serif",
                  color="#111", size=14),
        margin=dict(l=40, r=20, t=60, b=40),
        transition={"duration": 600, "easing": "cubic-in-out"},
    )

    # ----- Bar: Revenue by Dish -----
    col1, col2 = st.columns(2)
    with col1:
        if not df_menu.empty:
            bar_fig = go.Figure()
            bar_fig.add_trace(go.Bar(
                x=df_menu["Dish"],
                y=df_menu["Revenue"],
                marker=dict(
                    color=gradient_colors[: max(1, len(df_menu))],
                    line=dict(color="rgba(0,0,0,0.06)", width=2)
                ),
                hovertemplate="%{x}<br>$%{y:.2f}<extra></extra>",
            ))
            bar_fig.update_layout(
                **base_layout,
                title=dict(text=t("Revenue by Dish"), font=dict(size=22, color="#222")),
                xaxis=dict(showgrid=False),
                yaxis=dict(showgrid=True, gridcolor="rgba(0,0,0,0.06)"),
                showlegend=False,
            )
            st.plotly_chart(bar_fig, use_container_width=True)
        else:
            st.info(t("No revenue yet."))

    # ----- Pie: Payment Distribution -----
    with col2:
        if not df_pay.empty:
            pie_fig = go.Figure(data=[
                go.Pie(
                    labels=df_pay["Method"],
                    values=df_pay["Count"],
                    textinfo="label+percent",
                    insidetextorientation="radial",
                    marker=dict(colors=gradient_colors[: max(1, len(df_pay))], line=dict(color="#fff", width=2)),
                    pull=[0.05] * len(df_pay),
                )
            ])
            pie_fig.update_layout(
                **base_layout,
                title=dict(text=t("Payment Method Distribution"), font=dict(size=22, color="#222")),
            )
            st.plotly_chart(pie_fig, use_container_width=True)
        else:
            st.info(t("No payment data yet."))

    # ----- Line: Revenue over Time -----
    st.markdown("### 📈 " + t("Revenue over Time"))
    if not df_rev.empty:
        line_fig = go.Figure()
        line_fig.add_trace(go.Scatter(
            x=df_rev["Date"], y=df_rev["Revenue"],
            mode="lines+markers",
            line=dict(width=3, shape="spline"),
            marker=dict(size=7),
            hovertemplate="%{x|%Y-%m-%d}<br>$%{y:.2f}<extra></extra>",
        ))
        line_fig.update_layout(
            **base_layout,
            title=dict(text=t("Daily Revenue"), font=dict(size=22, color="#222")),
            xaxis=dict(showgrid=True, gridcolor="rgba(0,0,0,0.05)"),
            yaxis=dict(showgrid=True, gridcolor="rgba(0,0,0,0.05)"),
        )
        st.plotly_chart(line_fig, use_container_width=True)
        # Export
        csv_bytes = df_rev.to_csv(index=False).encode("utf-8")
        st.download_button(label="⬇️ " + t("Download Revenue CSV"), data=csv_bytes, file_name="revenue_daily.csv", mime="text/csv")
    else:
        st.info(t("No payment records for time trend."))

    # ----- Bar: Orders by Category -----
    cA, cB = st.columns(2)
    with cA:
        st.markdown("### 🍱 " + t("Orders by Category"))
        if not df_cat.empty:
            cat_fig = go.Figure()
            cat_fig.add_trace(go.Bar(
                x=df_cat["Category"], y=df_cat["Qty"],
                marker=dict(color=gradient_colors[: max(1, len(df_cat))]),
                hovertemplate="%{x}<br>%{y} "+t("orders")+"<extra></extra>",
            ))
            cat_fig.update_layout(
                **base_layout,
                title=dict(text=t("Orders by Category"), font=dict(size=20, color="#222")),
                xaxis=dict(showgrid=False),
                yaxis=dict(showgrid=True, gridcolor="rgba(0,0,0,0.06)"),
                showlegend=False,
            )
            st.plotly_chart(cat_fig, use_container_width=True)
        else:
            st.info(t("No orders yet."))

    # ----- Histogram: Rating Distribution -----
    with cB:
        st.markdown("### ⭐ " + t("Rating Distribution"))
        if not df_rate.empty:
            hist = go.Figure()
            hist.add_trace(go.Histogram(
                x=df_rate["Rating"], xbins=dict(start=0.5, end=5.5, size=1),
                marker=dict(color="#A1C4FD", line=dict(color="rgba(0,0,0,0.05)", width=2)),
                hovertemplate=t("Rating")+": %{x} — %{y} "+t("reviews")+"<extra></extra>",
            ))
            hist.update_layout(
                **base_layout,
                title=dict(text=t("Customer Ratings (All Feedback)"), font=dict(size=20, color="#222")),
                xaxis=dict(dtick=1, showgrid=False),
                yaxis=dict(showgrid=True, gridcolor="rgba(0,0,0,0.06)"),
                showlegend=False,
            )
            st.plotly_chart(hist, use_container_width=True)
        else:
            st.info(t("No feedback ratings yet."))

    st.markdown("</div>", unsafe_allow_html=True)

# ---------- 3. FEEDBACK BY CUSTOMER ----------
elif section == "Feedback by Customer":
    st.markdown('<div class="glass">', unsafe_allow_html=True)
    st.subheader(t("Feedback by Customer"))

    fb = system.feedback or []
    if not fb:
        st.info(t("No feedback records found."))
    else:
        # Filters
        colf1, colf2 = st.columns(2)
        with colf1:
            q = st.text_input(t("Search by customer or dish (optional)"))
        with colf2:
            min_star = st.slider(t("Minimum stars"), 0, 5, 0)

        # List
        count = 0
        for f in sorted(fb, key=lambda x: x.get("ts", ""), reverse=True):
            txt = f.get("text", "") or ""
            cust = f.get("customer", "") or ""
            rating = int(f.get("rating", 0))
            if rating < min_star:
                continue
            if q:
                if q.lower() not in cust.lower() and q.lower() not in txt.lower():
                    continue
            count += 1
            st.markdown(
                f"<div style='background:#fff;padding:15px;border-radius:14px;margin-bottom:10px;"
                f"box-shadow:0 4px 12px rgba(0,0,0,0.08);'>"
                f"<b>{cust}</b> — ⭐ {rating}/5<br>"
                f"<small>{txt}</small><br>"
                f"<small style='color:gray;'>{f.get('ts')}</small></div>",
                unsafe_allow_html=True)

        if count == 0:
            st.info(t("No feedback matched your filter."))

    st.markdown("</div>", unsafe_allow_html=True)

# ---------- 4. STAFF LIST ----------
elif section == "Staff List":
    st.markdown('<div class="glass">', unsafe_allow_html=True)
    st.subheader(t("Staff List"))
    st.write("### 👨‍🍳 " + t("Chefs"))
    st.table(system.list_chefs())
    st.write("### 🧑‍🍳 " + t("Waiters"))
    st.table(system.list_waiters())
    st.markdown("</div>", unsafe_allow_html=True)

# ---------- 5. CREATE / EDIT STAFF ACCOUNT ----------
elif section == "Create / Edit Staff Account":
    st.markdown('<div class="glass">', unsafe_allow_html=True)
    st.subheader(t("Staff Account Management"))
    role = st.selectbox(t("Select Role"), ["chef", "waiter"])
    email = st.text_input(t("Email"))
    name = st.text_input(t("Full Name"))
    password = st.text_input(t("Password"), type="password")

    if st.button(t("Create Account"), type="primary"):
        try:
            system.register_user(role, email, name, password)
            st.success(t("Account created successfully!"))
            st.rerun()
        except Exception as e:
            st.error(f"{t('Error')}: {e}")
    st.markdown("</div>", unsafe_allow_html=True)

# ---------- 6. CHANGE PASSWORD ----------
elif section == "Change Password":
    st.markdown('<div class="glass">', unsafe_allow_html=True)
    st.subheader(t("Change Password"))
    email = st.text_input(t("Email"))
    old_pw = st.text_input(t("Old Password"), type="password")
    new_pw = st.text_input(t("New Password"), type="password")

    if st.button(t("Update Password"), type="primary"):
        if system.change_password(email, "admin", old_pw, new_pw):
            st.success(t("Password updated successfully!"))
        else:
            st.error(t("Incorrect email or password."))
    st.markdown("</div>", unsafe_allow_html=True)
