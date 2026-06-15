# modules/models.py
from __future__ import annotations
from dataclasses import dataclass, asdict
from typing import List

@dataclass
class Person:
    name: str

@dataclass
class Customer(Person):
    orders: List[int] = None
    def to_dict(self):
        return {"name": self.name, "orders": self.orders or []}

@dataclass
class Chef(Person):
    completed_orders: int = 0
    def to_dict(self):
        return {"name": self.name, "completed_orders": self.completed_orders}

@dataclass
class Waiter(Person):
    served_orders: int = 0
    def to_dict(self):
        return {"name": self.name, "served_orders": self.served_orders}

@dataclass
class Order:
    id: int
    customer: str
    dish: str
    qty: int = 1
    price_each: float = 0.0
    status: str = "pending"  # pending -> cooking -> ready -> served
    chef: str = ""
    waiter: str = ""
    table: str = ""
    paid: bool = False
    ts: str = ""
    preferences: dict = None
    tags: List[str] = None
    def to_dict(self):
        d = asdict(self)
        d["preferences"] = self.preferences or {}
        d["tags"] = self.tags or []
        return d

@dataclass
@dataclass
class Feedback:
    id: int
    customer: str
    text: str
    rating: int
    ts: str
    env_rating: int = 0
    food_rating: int = 0
    service_rating: int = 0
    def to_dict(self):
        return asdict(self)

@dataclass
class Assistance:
    id: int
    customer: str
    table: str
    request_type: str  # "waiter" or "water"
    status: str = "pending"  # pending -> resolved
    ts: str = ""
    def to_dict(self):
        return asdict(self)
    env_rating: int = 0
    food_rating: int = 0
    service_rating: int = 0
    def to_dict(self):
        return asdict(self)

@dataclass
class Payment:
    id: int
    customer: str
    order_ids: List[int]
    total: float
    method: str  # "cash" | "bank" | "touchngo"
    ts: str
    def to_dict(self):
        return asdict(self)

# NEW: simple user record (admin/chef/waiter)
@dataclass
class User:
    id: int
    role: str         # "admin" | "chef" | "waiter"
    email: str
    name: str
    salt: str
    pw_hash: str
    active: bool = True
    def to_dict(self):
        return asdict(self)
