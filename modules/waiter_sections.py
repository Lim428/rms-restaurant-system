from __future__ import annotations
import streamlit as st
from modules.restaurant import RestaurantSystem

def _inject_badge_css_once() -> None:
    """Inject lightweight badge styles (called inside floor map)."""
    if st.session_state.get("_waiter_badge_css_injected"):
        return
    st.session_state["_waiter_badge_css_injected"] = True
    st.markdown(
        """
        <style>
          .badge{
            display:inline-block; padding:4px 10px; font-size:12px; font-weight:800;
            border-radius:999px; letter-spacing:.2px; box-shadow:0 6px 16px rgba(0,0,0,.12);
            border:1px solid rgba(255,255,255,.25); color:#0b1020;
            background:rgba(255,255,255,.75); backdrop-filter:saturate(160%) blur(8px);
          }
          .badge-sky   { background:#e2e8f0; color:#0b1020; }   /* Empty  */
          .badge-amber { background:#f59e0b; color:#0b1020; }   /* Occupied */
          .badge-red   { background:#ef4444; color:#ffffff; }   /* Ordered */
          .badge-green { background:#22c55e; color:#0b1020; }   /* Paid    */
        </style>
        """,
        unsafe_allow_html=True,
    )

def render_assistance_queue(system: RestaurantSystem) -> None:
    st.markdown('<div class="glass">', unsafe_allow_html=True)
    st.subheader("🛎️ Assistance Requests")

    pending_assistance = system.get_pending_assistance()
    if not pending_assistance:
        st.info("No pending assistance requests.")
    else:
        for request in pending_assistance:
            col1, col2, col3 = st.columns([2, 2, 1])
            with col1:
                icon = "🛎️" if request["request_type"] == "waiter" else "💧"
                st.write(f"{icon} **Table {request['table']}** - {request['customer']}")
            with col2:
                request_type = "Water" if request["request_type"] == "water" else "Waiter Assistance"
                st.write(f"Needs: **{request_type}**")
                st.caption(f"Requested at: {request['ts']}")
            with col3:
                if st.button("✅ Done", key=f"resolve_{request['id']}"):
                    system.resolve_assistance(request['id'])
                    st.rerun()
    st.markdown('</div>', unsafe_allow_html=True)


def render_floor_map(system: RestaurantSystem) -> None:
    # ensure our legend badges have styles
    _inject_badge_css_once()

    st.markdown('<div class="glass">', unsafe_allow_html=True)
    st.subheader("🗺️ Restaurant Floor (30 Tables)")
    st.markdown(
        """
        <div style="display:flex;gap:16px;align-items:center;margin-bottom:6px;">
          <span class="badge badge-sky">Empty</span>
          <span class="badge badge-amber">Occupied</span>
          <span class="badge badge-red">Ordered</span>
          <span class="badge badge-green">Paid</span>
        </div>
        """,
        unsafe_allow_html=True
    )

    cols = st.columns(6)
    for i, t in enumerate(system.seating):
        table_id = t.get("table")
        state = system.table_state(table_id)
        color = "#e2e8f0"  # empty
        if state == "occupied":
            color = "#f59e0b"  # amber
        elif state == "ordered":
            color = "#ef4444"  # red
        elif state == "paid":
            color = "#22c55e"  # green
        box = f"""
        <div style="width:110px;height:80px;border:1px solid rgba(255,255,255,0.35);border-radius:12px;
                    background:{color};display:flex;flex-direction:column;align-items:center;justify-content:center;margin-bottom:10px;box-shadow:0 6px 18px rgba(0,0,0,0.25);">
            <div style="font-weight:700;color:#0b1020">Table {table_id}</div>
            <div style="font-size:12px;color:#0b1020">{state.capitalize()}</div>
        </div>
        """
        with cols[i % 6]:
            st.markdown(box, unsafe_allow_html=True)
            cA, cB = st.columns(2)
            with cA:
                if st.button("Ordered", key=f"ordered_{table_id}"):
                    system.mark_table_ordered(table_id); st.rerun()
            with cB:
                if st.button("Clear", key=f"clear_{table_id}"):
                    system.clear_table(table_id); st.rerun()
    st.markdown('</div>', unsafe_allow_html=True)


def render_ready_to_serve(system: RestaurantSystem, served_by_name: str) -> None:
    st.markdown('<div class="glass" style="margin-top:12px">', unsafe_allow_html=True)
    st.subheader("🧾 Orders Ready to Serve")
    ready_orders = system.list_orders_by_status("ready")

    allergy_orders = [o for o in ready_orders if o.get("preferences", {}).get("allergies")]
    if allergy_orders:
        st.warning("⚠️ Some orders have allergy requirements - please verify before serving!")
    if not ready_orders:
        st.info("No orders are ready to serve.")
    else:
        for o in ready_orders:
            colx, coly = st.columns([4, 1])
            with colx:
                tbl = f" (Table {o['table']})" if o.get("table") else ""
                st.write(f"**#{o['id']}** — {o['qty']}× {o['dish']} for {o['customer']}{tbl} — **READY**")
            with coly:
                if st.button(f"✅ Serve #{o['id']}", type="primary", key=f"served_{o['id']}"):
                    system.mark_served(o["id"], served_by=served_by_name)
                    st.success(f"Order #{o['id']} served.")
                    st.rerun()
    st.markdown('</div>', unsafe_allow_html=True)


def render_all_active_orders(system: RestaurantSystem) -> None:
    st.markdown('<div class="glass" style="margin-top:12px">', unsafe_allow_html=True)
    st.subheader("📦 All Active Orders (not paid)")
    st.dataframe(system.list_unpaid_orders(), use_container_width=True)
    st.markdown('</div>', unsafe_allow_html=True)


def render_payment_history(system: RestaurantSystem) -> None:
    st.markdown('<div class="glass" style="margin-top:12px">', unsafe_allow_html=True)
    st.subheader("💳 Payment History")

    col1, col2 = st.columns(2)
    with col1:
        customer_name = st.text_input("Customer Name", key="payment_customer")
    with col2:
        _ = st.number_input("Days to Show", min_value=1, value=7)

    payments = system.list_payments(customer=customer_name if customer_name else None)

    if payments:
        display_payments = []
        for p in payments:
            display_payments.append({
                "ID": p["id"],
                "Customer": p["customer"],
                "Total": f"${p['total']:.2f}",
                "Method": p["method"].upper(),
                "Time": p["ts"]
            })
        st.dataframe(display_payments, use_container_width=True)

        payment_id = st.selectbox(
            "Select Payment to Print Receipt",
            options=[p["id"] for p in payments],
            format_func=lambda x: f"Payment #{x}"
        )

        if st.button("🧾 Print Receipt", type="primary"):
            payment = system.get_payment_details(payment_id)
            if payment:
                st.markdown('---')
                st.markdown(f"""
                ### 🧾 Receipt #{payment['id']}
                **Customer:** {payment['customer']}  
                **Date:** {payment['ts']}  
                **Payment Method:** {payment['method'].upper()}
                
                #### Order Details:
                """)

                agg = {}
                for order in payment['orders']:
                    qty = int(float(order.get('qty', 0)))
                    price = float(order.get('price_each', 0.0))
                    dish = order.get('dish', 'Item')
                    prefs = order.get('preferences') or {}
                    pref_key = ''
                    parts = []
                    if isinstance(prefs, dict):
                        if prefs.get('spice_level'):
                            parts.append(f"Spice:{prefs['spice_level']}")
                        if prefs.get('allergies'):
                            try:
                                al = list(prefs.get('allergies') or [])
                            except Exception:
                                al = [prefs.get('allergies')]
                            parts.append('Allergies:' + ','.join(al))
                        if prefs.get('notes'):
                            parts.append('Notes:' + prefs['notes'])
                        pref_key = ' | '.join(parts)
                    key = (dish, round(price, 4), pref_key)
                    if key not in agg:
                        agg[key] = {'dish': dish, 'price': price, 'qty': qty, 'pref_parts': parts}
                    else:
                        agg[key]['qty'] += qty

                orders_display = []
                subtotal_check = 0.0
                for entry in agg.values():
                    qty = entry['qty']
                    price = float(entry['price'])
                    line_total = qty * price
                    subtotal_check += line_total
                    orders_display.append({
                        "Item": entry['dish'],
                        "Qty": qty,
                        "Price": f"${price:.2f}",
                        "Total": f"${line_total:.2f}"
                    })
                st.table(orders_display)

                st.markdown(f"**Total Amount: ${payment['total']:.2f}**")
                if abs(subtotal_check - float(payment['total'])) > 0.01:
                    st.caption(f"(Calculated subtotal ${subtotal_check:.2f} differs from recorded payment total ${payment['total']:.2f})")
                st.markdown("---")

                from modules.receipt import show_receipt_preview
                business_info = {"name": "RMS Restaurant", "address": "", "phone": ""}
                show_receipt_preview(
                    restaurant_name=business_info.get('name', 'RMS Restaurant'),
                    orders=payment['orders'],
                    customer_name=payment.get('customer', ''),
                    table_number=payment['orders'][0].get('table', '') if payment['orders'] else '',
                    payment_info={"id": payment['id'], "method": payment.get('method',''), "status": "Paid", "timestamp": payment.get('ts','')},
                    tax_rate=0.10,
                    business_info=business_info
                )

                try:
                    from modules.receipt import create_receipt_pdf_bytes
                    pdf_bytes = create_receipt_pdf_bytes(
                        restaurant_name=business_info.get('name', 'RMS Restaurant'),
                        orders=payment['orders'],
                        customer_name=payment.get('customer', ''),
                        table_number=payment['orders'][0].get('table', '') if payment['orders'] else '',
                        payment_info={"id": payment['id'], "method": payment.get('method',''), "status": "Paid", "timestamp": payment.get('ts','')},
                        tax_rate=0.10,
                        business_info=business_info
                    )
                    if isinstance(pdf_bytes, (bytearray, memoryview)):
                        pdf_bytes = bytes(pdf_bytes)
                    st.download_button(
                        label="⬇️ Download Receipt (PDF)",
                        data=pdf_bytes,
                        file_name=f"receipt_{payment['id']}.pdf",
                        mime="application/pdf"
                    )
                except ImportError:
                    try:
                        import sys as _sys
                        installer = f"{_sys.executable} -m pip install fpdf2"
                    except Exception:
                        installer = "python -m pip install fpdf2"
                    st.warning(f"PDF generation unavailable. Install fpdf2:\n{installer}")
                except Exception as e:
                    st.error(f"Failed to prepare PDF: {e}")
                st.success("Receipt prepared for printing/download.")
    else:
        st.info("No payment records found.")
    st.markdown('</div>', unsafe_allow_html=True)
