# modules/receipt.py
import streamlit as st
from datetime import datetime
from streamlit.components.v1 import html as st_html

def create_receipt_pdf_bytes(restaurant_name, orders, customer_name, table_number, payment_info, tax_rate: float = 0.10, business_info: dict | None = None) -> bytes:
  try:
    from fpdf import FPDF
  except Exception as e:
    raise ImportError("fpdf2 is required to create PDF receipts. Install with: python -m pip install fpdf2") from e

  pdf = FPDF()
  pdf.add_page()
  pdf.set_auto_page_break(auto=True, margin=15)
  pdf.set_font('Helvetica', size=12)

  # Header
  title = (business_info or {}).get('name', restaurant_name)
  pdf.set_font('Helvetica', 'B', 16)
  pdf.cell(0, 8, title, ln=True)
  pdf.set_font('Helvetica', size=10)
  if business_info:
    addr = (business_info or {}).get('address', '')
    phone = (business_info or {}).get('phone', '')
    if addr:
      pdf.cell(0, 6, addr, ln=True)
    if phone:
      pdf.cell(0, 6, f"Phone: {phone}", ln=True)
  pdf.ln(4)
  pdf.cell(0, 6, f"Date: {payment_info.get('timestamp', '')}", ln=True)
  pdf.cell(0, 6, f"Customer: {customer_name}    Table: {table_number}", ln=True)
  pdf.cell(0, 6, f"Receipt #: {payment_info.get('id', '')}", ln=True)
  pdf.ln(4)

  # Items header
  pdf.set_font('Helvetica', 'B', 11)
  pdf.cell(80, 7, 'Item')
  pdf.cell(20, 7, 'Qty', align='C')
  pdf.cell(30, 7, 'Price', align='R')
  pdf.cell(30, 7, 'Total', align='R', ln=True)
  pdf.set_font('Helvetica', size=10)

  # Aggregate items same as preview
  agg = {}
  for order in orders:
    qty = int(float(order.get('qty', 0)))
    price = float(order.get('price_each', 0.0))
    dish = order.get('dish', 'Item')
    prefs = order.get('preferences') or {}
    pref_key = ''
    if isinstance(prefs, dict):
      parts = []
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
      agg[key] = {'dish': dish, 'price': price, 'qty': qty, 'pref_parts': parts if isinstance(prefs, dict) else []}
    else:
      agg[key]['qty'] += qty

  subtotal = 0.0
  for entry in agg.values():
    qty = entry['qty']
    price = float(entry['price'])
    total_line = qty * price
    subtotal += total_line
    pdf.cell(80, 6, entry['dish'])
    pdf.cell(20, 6, str(int(qty)), align='C')
    pdf.cell(30, 6, f"${price:.2f}", align='R')
    pdf.cell(30, 6, f"${total_line:.2f}", align='R', ln=True)
    if entry.get('pref_parts'):
      pdf.set_font('Helvetica', 'I', 9)
      pdf.multi_cell(0, 5, '-> ' + ' | '.join(entry['pref_parts']))
      pdf.set_font('Helvetica', size=10)

  # Totals
  tax = subtotal * float(tax_rate)
  grand_total = subtotal + tax
  pdf.ln(4)
  pdf.cell(0, 6, f"Subtotal: ${subtotal:.2f}", ln=True, align='R')
  pdf.cell(0, 6, f"Tax ({int(tax_rate*100)}%): ${tax:.2f}", ln=True, align='R')
  pdf.set_font('Helvetica', 'B', 12)
  pdf.cell(0, 8, f"Total: ${grand_total:.2f}", ln=True, align='R')

  pdf.ln(6)
  pdf.set_font('Helvetica', size=10)
  pdf.cell(0, 6, f"Payment Method: {payment_info.get('method', 'N/A')}    Status: {payment_info.get('status', 'N/A')}", ln=True)

  # Footer
  pdf.ln(8)
  pdf.set_font('Helvetica', size=9)
  pdf.cell(0, 6, "Thank you for dining with us!", ln=True, align='C')

  # Return bytes
  pdf_bytes = pdf.output(dest='S')
  # ensure bytes
  if isinstance(pdf_bytes, str):
    pdf_bytes = pdf_bytes.encode('latin-1')
  elif isinstance(pdf_bytes, (bytearray, memoryview)):
    pdf_bytes = bytes(pdf_bytes)
  return pdf_bytes


def show_receipt_preview(restaurant_name, orders, customer_name, table_number, payment_info, tax_rate: float = 0.10, business_info: dict | None = None):
    """Display a simple HTML receipt preview in Streamlit.

    This module intentionally does not generate PDFs. It provides an HTML
    preview suitable for in-app viewing. If you need PDF generation later,
    reintroduce a dedicated, version-tested PDF helper that handles fonts
    and encoding.

    Args:
        restaurant_name: Display name of the restaurant
        orders: List of order dicts (each must include 'dish', 'qty', 'price_each')
        customer_name: Customer display name
        table_number: Table identifier (optional)
        payment_info: Dict with id/method/status/timestamp
        tax_rate: Fractional tax rate (e.g., 0.10 for 10%)
        business_info: Optional dict with keys 'address' and 'phone' and 'name'
    """
    st.markdown("### Receipt Preview")

    biz_name = (business_info or {}).get('name', restaurant_name)
    biz_addr = (business_info or {}).get('address', '')
    biz_phone = (business_info or {}).get('phone', '')

    header_html = f"""
    <div style="border:1px solid #ddd; padding:20px; border-radius:10px;">
      <h2>{biz_name}</h2>
      <p>{biz_addr}{('<br>Phone: ' + biz_phone) if biz_phone else ''}</p>
      <p>{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
      <p>Customer: {customer_name}{('<br>Table: ' + str(table_number)) if table_number else ''}<br>Receipt #: {payment_info.get('id', '')}</p>
      <hr>
      <table style="width:100%; border-collapse:collapse;">
        <tr style="background-color:#f0f0f0;">
          <th style="text-align:left;padding:8px">Item</th>
          <th style="text-align:center;padding:8px">Qty</th>
          <th style="text-align:right;padding:8px">Price</th>
          <th style="text-align:right;padding:8px">Total</th>
        </tr>
    """
    # Aggregate identical items by (dish, price, preferences) so duplicates
    # produced by repeated place_order calls collapse into a single line.
    agg: dict = {}
    for order in orders:
        # normalize quantity and price
        try:
            qty = int(float(order.get('qty', 0)))
        except Exception:
            qty = int(order.get('qty', 0) or 0)
        try:
            price = float(order.get('price_each', 0.0))
        except Exception:
            price = float(order.get('price_each', 0.0) or 0.0)

        dish = order.get('dish', 'Item')
        preferences = order.get('preferences') or {}
        # Build a stable preferences key (string) to consider preferences part
        pref_parts = []
        if isinstance(preferences, dict):
            if preferences.get('spice_level'):
                pref_parts.append(f"Spice:{preferences['spice_level']}")
            if preferences.get('allergies'):
                # ensure deterministic ordering for list
                try:
                    allergy_list = list(preferences.get('allergies') or [])
                except Exception:
                    allergy_list = [preferences.get('allergies')]
                pref_parts.append("Allergies:" + ",".join(allergy_list))
            if preferences.get('notes'):
                pref_parts.append(f"Notes:{preferences['notes']}")
        pref_key = " | ".join(pref_parts)

        key = (dish, round(price, 4), pref_key)
        if key not in agg:
            agg[key] = {"dish": dish, "price": price, "qty": qty, "pref_parts": pref_parts}
        else:
            agg[key]["qty"] += qty

    # build rows from aggregation
    items_rows = []
    total = 0.0
    for entry in agg.values():
        qty = entry["qty"]
        price = float(entry["price"])
        subtotal = qty * price
        total += subtotal
        dish = entry["dish"]
        items_rows.append(f"""
          <tr>
            <td style="text-align:left;padding:8px">{dish}</td>
            <td style="text-align:center;padding:8px">{int(qty)}</td>
            <td style="text-align:right;padding:8px">${price:.2f}</td>
            <td style="text-align:right;padding:8px">${subtotal:.2f}</td>
          </tr>
        """)
        if entry.get("pref_parts"):
            items_rows.append(f"""
              <tr>
                <td colspan="4" style="text-align:left;padding:4px;color:#666;font-size:0.9em">-> {' | '.join(entry['pref_parts'])}</td>
              </tr>
            """)

    # totals
    tax = total * float(tax_rate)
    grand_total = total + tax

    totals_html = f"""
      </table>
      <hr>
      <div style="text-align:right;">
        <p>Subtotal: ${total:.2f}</p>
        <p>Tax ({int(tax_rate*100)}%): ${tax:.2f}</p>
        <p style="font-weight:bold; font-size:1.1em">Total: ${grand_total:.2f}</p>
        <p style="color:#666">Payment Method: {payment_info.get('method', 'N/A')} | Status: {payment_info.get('status', 'N/A')}</p>
      </div>
      <hr>
      <p style="text-align:center; color:#333">Thank you for dining with us!<br>Please come again!</p>
    </div>
    """

    body = header_html + "\n".join(items_rows) + totals_html

    # Render the built HTML using the Streamlit HTML component to avoid
    # accidental Markdown/code rendering and to give better control over
    # the rendered height.
    try:
        # estimate height: base + rows * per-row
        estimated_height = 220 + max(0, len(items_rows)) * 36
        # cap the height to a reasonable value
        estimated_height = min(1200, estimated_height)
        st_html(body, height=estimated_height)
    except Exception:
        # fallback to markdown if components isn't available
        st.markdown(body, unsafe_allow_html=True)
