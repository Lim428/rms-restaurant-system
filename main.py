# main.py
from __future__ import annotations
from datetime import datetime, timedelta
import streamlit as st
from modules.restaurant import RestaurantSystem
from modules.ui_theme import inject_theme

st.set_page_config(
    page_title="🍽️ RMS — Login",
    page_icon="🍽️",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# Hide sidebar/app menu on login (no sidebar until after auth)
inject_theme(hide_sidebar_nav=True, hide_app_menu=True, hide_sidebar_entirely=True)

# ---------- Apple-style Light / Frosted UI (match Customer page) ----------
st.markdown("""
<style>
:root{
  --bg1:#f8fcff; --bg2:#eaf6ff;
  --text:#1a2b44; --muted:#506072;
  --accent1:#70c1ff; --accent3:#2dd4bf;
  --inactive: rgba(255,255,255,.7);
}

/* Remove Streamlit header/toolbars + multipage nav */
[data-testid="stHeader"], [data-testid="stToolbar"], header,
[data-testid="stAppHeader"] { display:none !important; }
section[data-testid="stSidebar"] [data-testid="stSidebarNav"] { display:none !important; }
header [data-testid="stSidebarNav"], [data-testid="stAppHeader"] [data-testid="stSidebarNav"] { display:none !important; }
[data-testid="collapsedControl"]{ display:none !important; }

/* Page background + top spacing */
[data-testid="stAppViewContainer"]{
  background:linear-gradient(160deg,var(--bg1),var(--bg2)) !important;
  color:var(--text) !important;
}
.block-container{ padding-top:16px !important; }

/* Hero */
.hero{
  position:relative; padding:26px 30px; border-radius:22px;
  background:linear-gradient(135deg,#ffffffb0,#f4fbff);
  border:1px solid rgba(0,0,0,.05);
  box-shadow:0 12px 30px rgba(0,0,0,.08); overflow:hidden;
}
.hero:before{
  content:""; position:absolute; inset:-2px; border-radius:24px;
  background:conic-gradient(from 90deg,#70c1ff,#2dd4bf,#a8e3ff,#70c1ff);
  filter:blur(14px); opacity:.22; animation:spin 14s linear infinite; z-index:0;
}
@keyframes spin{from{transform:rotate(0deg);}to{transform:rotate(360deg);}}
.hero>*{ position:relative; z-index:1; }
.hero .t1{ font-size:36px; font-weight:900; letter-spacing:.3px; color:var(--text); }
.hero .t2{ color:#44556a; opacity:.9; }
.ribbon{
  height:6px; margin:12px 0 2px 0;
  background:linear-gradient(270deg,#70c1ff,#2dd4bf,#a8e3ff,#70c1ff);
  background-size:800% 800%; border-radius:999px; opacity:.95;
  animation:gmv 12s ease infinite;
}
@keyframes gmv{0%{background-position:0% 50%;}50%{background-position:100% 50%;}100%{background-position:0% 50%;}}

/* Frosted cards */
.panel{
  background:rgba(255,255,255,.65);
  backdrop-filter:blur(25px);
  border:1px solid rgba(255,255,255,.9);
  border-radius:18px; padding:22px;
  box-shadow:0 12px 32px rgba(0,0,0,.08);
  animation:fadeIn .5s ease;
}
.panel-lite{
  background:rgba(255,255,255,.5);
  backdrop-filter:blur(18px);
  border:1px solid rgba(0,0,0,.06);
  border-radius:16px; padding:16px;
  box-shadow:0 8px 24px rgba(0,0,0,.06);
}
@keyframes fadeIn{from{opacity:0;transform:translateY(12px);}to{opacity:1;transform:translateY(0);}}

/* Inputs & buttons */
.stTextInput > div > div > input,
.stNumberInput input,
.stSelectbox div[data-baseweb="select"] input{
  background:rgba(255,255,255,.88)!important;
  border-radius:10px!important;
}

/* Global button style (applies to Sign in / Enter buttons) */
div.stButton>button{
  background:linear-gradient(90deg,var(--accent1),var(--accent3));
  color:#fff; border:none; border-radius:10px; font-weight:800;
  padding:.6em 1.3em; box-shadow:0 6px 18px rgba(112,193,255,.35);
  transition:all .2s ease;
}
div.stButton>button:hover{ transform:translateY(-2px); box-shadow:0 10px 22px rgba(112,193,255,.45); }

/* Role segmented control: we style the container and then 4 per-role buttons separately */
.role-wrap{
  display:flex; gap:10px; padding:6px; border-radius:999px;
  background:var(--inactive); backdrop-filter:blur(12px);
  border:1px solid rgba(0,0,0,.06);
  width:max-content;
}
/* Make the four role buttons pill-shaped and compact */
.role-wrap button[kind="secondary"]{
  background:transparent !important;
  color:#255 !important;
  border-radius:999px !important;
  border:1px solid rgba(0,0,0,.04) !important;
  padding:8px 12px !important;
  font-weight:800 !important;
  box-shadow:none !important;
}
/* Active role pill — we toggle via separate container below */
.active-pill{
  background:linear-gradient(90deg,var(--accent1),var(--accent3));
  color:#fff; border-radius:999px; padding:8px 12px; font-weight:800;
  box-shadow:0 8px 20px rgba(112,193,255,.30);
}
</style>
""", unsafe_allow_html=True)

# ---------- System ----------
if "system" not in st.session_state:
    st.session_state.system = RestaurantSystem()
system: RestaurantSystem = st.session_state.system

# ---------- Lockout helpers (3 fails → lock 1 min) ----------
def _lock_state() -> dict:
    st.session_state.setdefault("_lockouts", {})
    return st.session_state["_lockouts"]

def _login_key(role: str, email: str) -> str:
    return f"{role}:{(email or '').strip().lower()}"

def _is_locked(role: str, email: str) -> tuple[bool, str]:
    rec = _lock_state().get(_login_key(role, email), {})
    lu = rec.get("locked_until")
    if isinstance(lu, str):
        try:
            lu = datetime.fromisoformat(lu)
        except Exception:
            lu = None
    if lu and datetime.now() < lu:
        left = int((lu - datetime.now()).total_seconds())
        return True, f"Locked. Try again in {left}s."
    return False, ""

def _record_fail(role: str, email: str):
    key = _login_key(role, email)
    state = _lock_state()
    rec = state.get(key, {"attempts": 0, "locked_until": None})
    rec["attempts"] = rec.get("attempts", 0) + 1
    if rec["attempts"] >= 3:
        rec["locked_until"] = (datetime.now() + timedelta(minutes=1)).isoformat()
        rec["attempts"] = 0
    state[key] = rec

def _record_success(role: str, email: str):
    key = _login_key(role, email)
    _lock_state().pop(key, None)

# ---------- Router ----------
def _go(role: str):
    if role == "customer":
        st.switch_page("pages/1_👩‍🍳_Customer.py")
    elif role == "waiter":
        st.switch_page("pages/2_🧑‍🍳_Waiter.py")
    elif role == "chef":
        st.switch_page("pages/3_👨‍🍳_Chef.py")
    else:
        st.switch_page("pages/4_🧾_Admin.py")

# If already authenticated → jump to role page
auth = st.session_state.get("auth")
if auth and auth.get("role") in ("admin", "chef", "waiter", "customer"):
    _go(auth["role"])

# ---------- HERO ----------
st.markdown("""
<div class="hero">
  <div class="t1">Welcome to RMS</div>
  <div class="t2">Sign in to manage orders, kitchen, service, and payments.</div>
  <div class="ribbon"></div>
</div>
""", unsafe_allow_html=True)
st.write("")

# ---------- Role segmented control (BUTTONS that actually switch state) ----------
if "login_role" not in st.session_state:
    st.session_state.login_role = "customer"

roles = [
    ("customer", "👩‍🍳 Customer"),
    ("admin",    "🧾 Admin"),
    ("waiter",   "🧑‍🍳 Waiter"),
    ("chef",     "👨‍🍳 Chef"),
]

seg = st.container()
with seg:
    # Visual active indicator row (pure HTML for the selected pill look)
    pills = []
    for value, label in roles:
        if st.session_state.login_role == value:
            pills.append(f"<span class='active-pill'>{label}</span>")
        else:
            pills.append(f"<span style='opacity:.65;font-weight:800;color:#255'>{label}</span>")
    st.markdown(" ".join(pills), unsafe_allow_html=True)

    # Actual clickable buttons (no JS) to change role state
    st.markdown("<div class='role-wrap'>", unsafe_allow_html=True)
    c1,c2,c3,c4 = st.columns(4)
    for (col, (value, label)) in zip([c1,c2,c3,c4], roles):
        with col:
            if st.button(label, key=f"rolebtn_{value}", type="secondary", use_container_width=True):
                st.session_state.login_role = value
                st.rerun()
    st.markdown("</div>", unsafe_allow_html=True)

role = st.session_state.login_role

# ---------- Panels Row ----------
left, right = st.columns([1.2, 1], gap="large")

with left:
    st.markdown("<div class='panel'>", unsafe_allow_html=True)
    st.subheader("Login")

    if role in ("admin", "chef", "waiter"):
        email = st.text_input("Email", key=f"email_{role}")
        password = st.text_input("Password", type="password", key=f"pw_{role}")

        locked, msg = _is_locked(role, email)
        if locked:
            st.warning(msg)
        else:
            if st.button("Sign in", type="primary", use_container_width=True):
                user = system.authenticate(role, email, password)
                if user:
                    _record_success(role, email)
                    st.session_state["auth"] = {
                        "role": role,
                        "email": user["email"],
                        "name": user.get("name", user["email"]),
                        "table": "",
                        "login_ts": datetime.now().isoformat(timespec="seconds"),
                    }
                    st.success(f"Welcome, {st.session_state['auth']['name']}! Opening your dashboard…")
                    _go(role)
                    st.rerun()
                else:
                    _record_fail(role, email)
                    attempts = _lock_state().get(_login_key(role, email), {}).get("attempts", 0)
                    left_attempts = 3 - attempts if attempts else 3
                    st.error(f"Invalid credentials. Attempts remaining: {left_attempts}")

    else:
        # Customer
        name = st.text_input("Your Name", key="cust_name")
        table = st.text_input("Table Number (optional)", key="cust_table")

        if st.button("Enter as Customer", type="primary", use_container_width=True):
            nm = (name or "").strip()
            tb = (table or "").strip()
            if not nm:
                st.warning("Please enter your name.")
            else:
                system.get_or_create_customer(nm)
                ok, msg = system.try_occupy_table(tb, nm) if tb else (True, "No table specified.")
                if not ok:
                    st.error(msg)
                else:
                    st.session_state["auth"] = {"role": "customer", "email": "", "name": nm, "table": tb}
                    st.success(f"Welcome, {nm}! {f'• Table {tb}' if tb else ''}")
                    _go("customer")
                    st.rerun()
    st.markdown("</div>", unsafe_allow_html=True)

with right:
    st.markdown("<div class='panel-lite'>", unsafe_allow_html=True)
    st.markdown("### About RMS")
    st.write(
        "- **Admin** manages menu, sales analytics, staff, passwords.\n"
        "- **Chef** sees cooking queue and marks dishes ready.\n"
        "- **Waiter** sees table layout, serves orders, resolves assistance.\n"
        "- **Customer** orders, pays, tracks, and gives feedback.\n"
    )
    st.markdown("---")
    st.caption("Tip: 3 failed staff logins lock that account for 1 minute (per role + email).")
    st.markdown("</div>", unsafe_allow_html=True)
