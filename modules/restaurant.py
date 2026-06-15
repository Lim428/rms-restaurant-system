# modules/restaurant.py
from __future__ import annotations

from pathlib import Path
from typing import List, Dict, Optional, Tuple
from .storage import jread, jwrite, DATA_DIR, UPLOAD_DIR
from .models import Customer, Chef, Waiter, Order, Feedback, Payment, User
from .auth import hash_password, verify_password
import os, datetime


class RestaurantSystem:
    # ---------- init ----------
    def __init__(self):
        # paths (kept as attributes for backward-compat)
        self.menu_path       = DATA_DIR / "menu.json"
        self.orders_path     = DATA_DIR / "orders.json"
        self.customers_path  = DATA_DIR / "customers.json"
        self.chefs_path      = DATA_DIR / "chefs.json"
        self.waiters_path    = DATA_DIR / "waiters.json"
        self.feedback_path   = DATA_DIR / "feedback.json"
        self.payments_path   = DATA_DIR / "payments.json"
        self.seating_path    = DATA_DIR / "seating.json"
        self.users_path      = DATA_DIR / "users.json"
        self.assistance_path = DATA_DIR / "assistance.json"

        # tags & customization (public accessors also provided)
        self.MENU_TAGS = {
            "spicy": "🌶️ Spicy", "nuts": "🥜 Contains Nuts", "dairy": "🥛 Contains Dairy",
            "vegetarian": "🥬 Vegetarian", "vegan": "🌱 Vegan", "gluten_free": "🌾 Gluten Free",
        }
        self.CUSTOMIZATION_OPTIONS = {
            "spice_level": ["Regular", "Less Spicy", "Not Spicy"],
            "sugar_level": ["Regular", "Less Sugar", "No Sugar"],
            "allergies": ["No Nuts", "No Dairy", "No Gluten"],
            "cooking_preference": ["Regular", "Well Done", "Medium", "Medium Rare"],
        }

        # load data
        self.menu      : List[Dict] = jread(self.menu_path, [])
        self.orders    : List[Dict] = jread(self.orders_path, [])
        self.customers : List[Dict] = jread(self.customers_path, [])
        self.chefs     : List[Dict] = jread(self.chefs_path, [])
        self.waiters   : List[Dict] = jread(self.waiters_path, [])
        self.feedback  : List[Dict] = jread(self.feedback_path, [])
        self.payments  : List[Dict] = jread(self.payments_path, [])
        self.seating   : List[Dict] = jread(self.seating_path, [])
        self.users     : List[Dict] = jread(self.users_path, [])
        self.assistance: List[Dict] = jread(self.assistance_path, [])

        # normalize & bootstrap
        self._normalize_menu()
        self._normalize_orders()
        if not self.seating:
            self.seating = [{"table": str(i), "state": "empty", "occupied_by": ""} for i in range(1, 31)]
            jwrite(self.seating_path, self.seating)

    # ---------- small utils ----------
    def _now_iso(self) -> str:
        return datetime.datetime.now().isoformat(timespec="seconds")

    def _next_id(self, coll: List[Dict]) -> int:
        return max((int(row.get("id", 0)) for row in coll), default=0) + 1

    def _price_for_name(self, name: str) -> float:
        name_l = (name or "").lower().strip()
        for m in self.menu:
            if (m.get("name", "").lower().strip()) == name_l:
                return float(m.get("price", 0.0))
        return 0.0

    # ---------- normalization ----------
    def _normalize_menu(self) -> None:
        changed = False
        next_id = max([int(m.get("id", 0)) for m in self.menu], default=0) + 1

        for item in self.menu:
            # id
            if "id" not in item:
                item["id"] = next_id; next_id += 1; changed = True
            # photo path
            raw = (item.get("photo") or "").strip()
            if not raw:
                item["photo"] = ""; changed = True
            else:
                p = Path(raw)
                if not p.is_absolute():
                    p = (Path.cwd() / p).resolve()
                if p.exists():
                    abs_s = str(p)
                    if abs_s != item["photo"]:
                        item["photo"] = abs_s; changed = True
                # if file doesn't exist we keep original string
            # price
            try:
                item["price"] = float(item.get("price", 0.0))
            except Exception:
                item["price"] = 0.0; changed = True
            # category
            if not item.get("category"):
                item["category"] = "Others"; changed = True

        if changed:
            jwrite(self.menu_path, self.menu)

    def _normalize_orders(self) -> None:
        changed = False
        for o in self.orders:
            if "qty"          not in o: o["qty"]          = 1;                         changed = True
            if "price_each"   not in o: o["price_each"]   = self._price_for_name(o.get("dish","")); changed = True
            if "status"       not in o: o["status"]       = "pending";                 changed = True
            if "chef"         not in o: o["chef"]         = "";                        changed = True
            if "waiter"       not in o: o["waiter"]       = "";                        changed = True
            if "table"        not in o: o["table"]        = "";                        changed = True
            if "paid"         not in o: o["paid"]         = False;                     changed = True
        if changed:
            jwrite(self.orders_path, self.orders)

    # ---------- users / auth ----------
    def _find_user(self, email: str, role: str) -> Optional[Dict]:
        email_l = (email or "").strip().lower()
        for u in self.users:
            if u.get("role") == role and (u.get("email","").lower() == email_l):
                return u
        return None

    def register_user(self, role: str, email: str, name: str, password: str) -> Dict:
        assert role in ("admin", "chef", "waiter")
        if self._find_user(email, role):
            raise ValueError("Account already exists for this role+email.")
        salt, pw_hash = hash_password(password)
        u = User(
            id=self._next_id(self.users), role=role, email=email.strip(),
            name=(name or email).strip(), salt=salt, pw_hash=pw_hash, active=True,
        ).to_dict()
        self.users.append(u); self._save(); return u

    def authenticate(self, role: str, email: str, password: str) -> Optional[Dict]:
        u = self._find_user(email, role)
        if not u or not u.get("active", True): return None
        return u if verify_password(u["salt"], u["pw_hash"], password) else None

    def change_password(self, email: str, role: str, old_password: str, new_password: str) -> bool:
        u = self._find_user(email, role)
        if not u or not verify_password(u["salt"], u["pw_hash"], old_password): return False
        new_salt, new_hash = hash_password(new_password)
        u["salt"], u["pw_hash"] = new_salt, new_hash; self._save(); return True

    def admin_set_password(self, role: str, email: str, new_password: str) -> bool:
        u = self._find_user(email, role)
        if not u: return False
        salt, pw_hash = hash_password(new_password)
        u["salt"], u["pw_hash"] = salt, pw_hash; self._save(); return True

    def list_users_by_role(self, role: str) -> List[Dict]:
        return [u for u in self.users if u.get("role") == role]

    # public accessors
    def get_menu_tags(self) -> Dict:               return self.MENU_TAGS
    def get_customization_options(self) -> Dict:   return self.CUSTOMIZATION_OPTIONS

    def update_menu_item_tags(self, item_name: str, tags: List[str]) -> bool:
        for item in self.menu:
            if item.get("name") == item_name:
                item["tags"] = tags; self._save(); return True
        return False

    def get_item_tags(self, item_name: str) -> List[str]:
        for item in self.menu:
            if item.get("name") == item_name:
                return item.get("tags", [])
        return []

    # ---------- seating ----------
    # states: empty | occupied | ordered | paid
    def _seating_entry(self, table: str) -> Dict:
        table = str(table)
        for e in self.seating:
            if str(e.get("table")) == table:
                e.setdefault("state", "empty")
                e.setdefault("occupied_by", "")
                return e
        e = {"table": table, "state": "empty", "occupied_by": ""}
        self.seating.append(e); self._save(); return e

    def table_state(self, table: str) -> str:
        table = str(table)
        if any(o.get("table") == table and not o.get("paid", False) for o in self.orders):
            e = self._seating_entry(table)
            if e.get("state") != "ordered": e["state"] = "ordered"; self._save()
            return "ordered"
        return self._seating_entry(table).get("state", "empty")

    def try_occupy_table(self, table: str, customer_name: str) -> Tuple[bool, str]:
        if not table:  # allow kiosk/no-table flows
            return True, "No table specified."
        e = self._seating_entry(str(table))
        occ_raw  = (e.get("occupied_by") or "").strip()
        occ_norm = occ_raw.lower()
        cust_norm = (customer_name or "").strip().lower()
        state = (e.get("state") or "empty").strip().lower()

        if occ_norm and occ_norm == cust_norm:
            return True, "Already seated."
        if state in ("empty", "paid") or not occ_norm:
            e["state"] = "occupied"; e["occupied_by"] = customer_name.strip(); self._save()
            return True, "Seated."
        return False, f"Table {table} is already taken by {occ_raw or 'another customer'}."

    def mark_table_ordered(self, table: str) -> None:
        if table: self._seating_entry(table)["state"] = "ordered"; self._save()

    def mark_table_paid(self, table: str) -> None:
        if table: self._seating_entry(table)["state"] = "paid"; self._save()

    def clear_table(self, table: str) -> None:
        if table:
            e = self._seating_entry(table); e["state"] = "empty"; e["occupied_by"] = ""; self._save()

    # ---------- menu CRUD ----------
    def add_menu_item_with_photo(self, name: str, price: float, uploaded_file):
        filename = uploaded_file.name
        base, ext = os.path.splitext(filename)
        dest = UPLOAD_DIR / filename
        i = 1
        while dest.exists():
            dest = UPLOAD_DIR / f"{base}_{i}{ext}"; i += 1
        with open(dest, "wb") as f:
            f.write(uploaded_file.read())
        self.menu.append({
            "id": self._next_id(self.menu), "name": name, "price": float(price), "photo": str(dest.resolve())
        })
        self._save()

    def update_menu_item(self, item_id: int, name: str, price: float, uploaded_file=None, category: str | None = None):
        item = next((m for m in self.menu if m.get("id") == item_id), None)
        if not item: raise ValueError("Menu item not found")

        # duplicate guard
        lname = name.lower().strip()
        if any(m.get("id") != item_id and (m.get("name","").lower().strip()) == lname for m in self.menu):
            raise ValueError("A dish with that name already exists (case-insensitive).")

        item["name"] = name; item["price"] = float(price)
        if category: item["category"] = category

        if uploaded_file is not None:
            filename = uploaded_file.name
            base, ext = os.path.splitext(filename)
            dest = UPLOAD_DIR / filename
            i = 1
            while dest.exists():
                dest = UPLOAD_DIR / f"{base}_{i}{ext}"; i += 1
            with open(dest, "wb") as f:
                f.write(uploaded_file.read())
            item["photo"] = str(dest.resolve())
        self._save()

    def delete_menu_item(self, item_id: int):
        self.menu = [m for m in self.menu if m.get("id") != item_id]; self._save()

    # ---------- customers / staff ----------
    def get_or_create_customer(self, name: str) -> Customer:
        for c in self.customers:
            if c.get("name","").lower() == name.lower():
                return Customer(**c)
        new_c = Customer(name=name, orders=[])
        self.customers.append(new_c.to_dict()); self._save(); return new_c

    def get_or_create_chef(self, name: str) -> Chef:
        for c in self.chefs:
            if c.get("name","").lower() == name.lower():
                return Chef(**c)
        new_c = Chef(name=name, completed_orders=0)
        self.chefs.append(new_c.to_dict()); self._save(); return new_c

    def get_or_create_waiter(self, name: str) -> Waiter:
        for w in self.waiters:
            if w.get("name","").lower() == name.lower():
                return Waiter(**w)
        new_w = Waiter(name=name, served_orders=0)
        self.waiters.append(new_w.to_dict()); self._save(); return new_w

    def list_chefs(self) -> List[Dict]:   return self.chefs
    def list_waiters(self) -> List[Dict]: return self.waiters

    # ---------- orders ----------
    def place_order(self, customer_name: str, dish_name: str, qty: int = 1, table: str = "", preferences: dict = None):
        # inherit tags from menu
        menu_item = next((it for it in self.menu if it.get("name") == dish_name), None)
        tags = (menu_item or {}).get("tags", [])
        order = Order(
            id=self._next_id(self.orders),
            customer=customer_name, dish=dish_name, qty=int(qty),
            price_each=float(self._price_for_name(dish_name)),
            ts=self._now_iso(), status="pending", chef="", waiter="",
            table=str(table or ""), paid=False, preferences=preferences or {}, tags=tags
        ).to_dict()
        self.orders.append(order)

        # link to customer record
        for c in self.customers:
            if c.get("name") == customer_name:
                c.setdefault("orders", []).append(order["id"])
                break

        if table: self.mark_table_ordered(table)
        self._save()

    def list_orders_by_customer(self, name: str) -> List[Dict]:
        return [o for o in self.orders if o.get("customer") == name]

    def list_unpaid_orders_by_customer(self, name: str) -> List[Dict]:
        return [o for o in self.orders if o.get("customer") == name and not o.get("paid", False)]

    def list_unpaid_orders(self) -> List[Dict]:
        return [o for o in self.orders if not o.get("paid", False)]

    def list_orders_by_status(self, status: str) -> List[Dict]:
        return [o for o in self.orders if o.get("status") == status and not o.get("paid", False)]

    def mark_cooking(self, order_id: int, chef_name: str):
        for o in self.orders:
            if o.get("id") == order_id:
                o["status"] = "cooking"; o["chef"] = chef_name
        self._save()

    def mark_ready(self, order_id: int, chef_name: str):
        for o in self.orders:
            if o.get("id") == order_id:
                o["status"] = "ready"; o["chef"] = chef_name
        self._save()

    def mark_served(self, order_id: int, served_by: str):
        for o in self.orders:
            if o.get("id") == order_id:
                o["status"] = "served"; o["waiter"] = served_by
        for w in self.waiters:
            if w.get("name") == served_by:
                w["served_orders"] = int(w.get("served_orders", 0)) + 1
        self._save()

    # ---------- payments ----------
    def compute_total_for_orders(self, orders: List[Dict]) -> float:
        return sum(float(o.get("price_each", 0.0)) * int(o.get("qty", 1)) for o in orders)

    def pay_orders(self, customer_name: str, orders: List[Dict], method: str = "cash"):
        total = self.compute_total_for_orders(orders)
        pay = Payment(
            id=self._next_id(self.payments), customer=customer_name,
            order_ids=[int(o.get("id")) for o in orders], total=float(total),
            method=method, ts=self._now_iso(),
        ).to_dict()
        self.payments.append(pay)
        paid_ids = {int(o.get("id")) for o in orders}
        for o in self.orders:
            if int(o.get("id", -1)) in paid_ids:
                o["paid"] = True
        # seating kept as-is; callers may call mark_table_paid separately
        self._save()

    def list_payments(self, customer: str | None = None) -> List[Dict]:
        rows = self.payments
        if customer: rows = [p for p in rows if p.get("customer") == customer]
        return sorted(rows, key=lambda x: x.get("ts",""), reverse=True)

    def get_payment_details(self, payment_id: int) -> Dict:
        for p in self.payments:
            if int(p.get("id", -1)) == int(payment_id):
                ids = set(int(i) for i in p.get("order_ids", []))
                orders = [o for o in self.orders if int(o.get("id", -1)) in ids]
                return {**p, "orders": orders}
        return {}

    # ---------- feedback ----------
    def add_feedback(self, customer: str, text: str, rating: int = 0,
                     env_rating: int = 0, food_rating: int = 0, service_rating: int = 0):
        fb = Feedback(
            id=self._next_id(self.feedback), customer=customer, text=text,
            rating=int(rating or 0), ts=self._now_iso(),
            env_rating=int(env_rating), food_rating=int(food_rating), service_rating=int(service_rating),
        ).to_dict()
        self.feedback.append(fb); self._save()

    # ---------- analytics ----------
    def get_analytics(self) -> Dict:
        total_sales   = sum(float(p.get("total", 0.0)) for p in self.payments)
        total_orders  = len(self.orders)
        paid_orders   = sum(1 for o in self.orders if o.get("paid", False))

        # dish counts
        dish_counts: Dict[str, int] = {}
        for o in self.orders:
            dish = o.get("dish", ""); dish_counts[dish] = dish_counts.get(dish, 0) + int(o.get("qty", 1))
        popular_dishes = sorted(dish_counts.items(), key=lambda x: x[1], reverse=True)[:5]

        chef_stats: Dict[str, int] = {}
        waiter_stats: Dict[str, int] = {}
        for o in self.orders:
            if o.get("chef"):   chef_stats[o["chef"]]   = chef_stats.get(o["chef"], 0) + 1
            if o.get("waiter"): waiter_stats[o["waiter"]] = waiter_stats.get(o["waiter"], 0) + 1

        table_usage: Dict[str, int] = {}
        for o in self.orders:
            t = o.get("table",""); 
            if t: table_usage[t] = table_usage.get(t, 0) + 1

        payment_methods: Dict[str, int] = {}
        for p in self.payments:
            m = p.get("method",""); payment_methods[m] = payment_methods.get(m, 0) + 1

        return {
            "total_sales": total_sales,
            "total_orders": total_orders,
            "paid_orders": paid_orders,
            "completion_rate": (paid_orders / total_orders * 100) if total_orders else 0,
            "popular_dishes": popular_dishes,
            "chef_performance": chef_stats,
            "waiter_performance": waiter_stats,
            "table_usage": table_usage,
            "payment_methods": payment_methods,
        }

    def get_customer_profile(self, customer_name: str) -> Dict:
        orders   = [o for o in self.orders   if o.get("customer") == customer_name]
        payments = [p for p in self.payments if p.get("customer") == customer_name]
        feedback = [f for f in self.feedback if f.get("customer") == customer_name]

        dish_counts: Dict[str, int] = {}
        for o in orders:
            dish = o.get("dish", "")
            dish_counts[dish] = dish_counts.get(dish, 0) + int(o.get("qty", 1))
        favorite_dishes = sorted(dish_counts.items(), key=lambda x: x[1], reverse=True)[:3]

        total_spent = sum(float(p.get("total", 0.0)) for p in payments)
        avg_order_value = (total_spent / len(payments)) if payments else 0.0
        avg_rating = (sum(int(f.get("rating", 0)) for f in feedback) / len(feedback)) if feedback else 0.0

        return {
            "total_orders": len(orders),
            "total_spent": total_spent,
            "avg_order_value": avg_order_value,
            "favorite_dishes": favorite_dishes,
            "feedback_count": len(feedback),
            "avg_rating": avg_rating,
            "recent_orders": sorted(orders,  key=lambda x: int(x.get("id", 0)),  reverse=True)[:5],
            "recent_feedback": sorted(feedback, key=lambda x: x.get("ts",""),   reverse=True)[:3],
        }

    def get_menu_analytics(self) -> Dict:
        stats: Dict[str, Dict] = {}
        for item in self.menu:
            name = item.get("name",""); price = float(item.get("price", 0.0))
            item_orders = [o for o in self.orders if o.get("dish") == name]
            total_ordered = sum(int(o.get("qty", 1)) for o in item_orders)
            total_revenue = sum(int(o.get("qty", 1)) * float(o.get("price_each", 0.0)) for o in item_orders)
            item_feedback = [f for f in self.feedback if name.lower() in (f.get("text","").lower())]
            avg_rating = (sum(int(f.get("rating", 0)) for f in item_feedback) / len(item_feedback)) if item_feedback else 0.0
            stats[name] = {
                "price": price, "total_ordered": total_ordered, "total_revenue": total_revenue,
                "feedback_count": len(item_feedback), "avg_rating": avg_rating
            }
        return stats

    # ---------- assistance ----------
    def request_assistance(self, customer: str, table: str, request_type: str) -> Dict:
        a = {
            "id": len(self.assistance) + 1, "customer": customer, "table": table,
            "request_type": request_type, "status": "pending",
            "ts": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        }
        self.assistance.append(a); self._save(); return a

    def get_pending_assistance(self) -> List[Dict]:
        return [a for a in self.assistance if a.get("status") == "pending"]

    def resolve_assistance(self, assistance_id: int) -> bool:
        for a in self.assistance:
            if int(a.get("id", -1)) == int(assistance_id) and a.get("status") == "pending":
                a["status"] = "resolved"; self._save(); return True
        return False

    # ---------- persistence ----------
    def _save(self) -> None:
        jwrite(self.menu_path,      self.menu)
        jwrite(self.orders_path,    self.orders)
        jwrite(self.customers_path, self.customers)
        jwrite(self.chefs_path,     self.chefs)
        jwrite(self.waiters_path,   self.waiters)
        jwrite(self.feedback_path,  self.feedback)
        jwrite(self.payments_path,  self.payments)
        jwrite(self.seating_path,   self.seating)
        jwrite(self.assistance_path,self.assistance)
        jwrite(self.users_path,     self.users)
