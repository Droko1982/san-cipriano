"""
What the community sells, the deposit and where it is paid. Single source for the deposit
table, the assistant, the WhatsApp form and the inquiry form.

Confirmed by the owner 2026-12-24: per person, each night is $140.000 (deposit $20.000) and the
guided tour is charged once, $75.000 (deposit $5.000). 2 nights + guide = $355.000, deposit $45.000.
"""

from django.utils.translation import gettext_lazy as _

# Nequi account for deposits. NOT the WhatsApp number.
NEQUI_NUMBER = "311 311 1669"
# PayPal costs $3.500 more per booking (not per person); it does not reduce the balance.
PAYPAL_EMAIL = "morisee@hotmail.com"
PAYPAL_FEE = 3500

NIGHT = {"price": 140000, "deposit": 20000}
GUIDE = {"price": 75000, "deposit": 5000}
MAX_NIGHTS = 15
# Independent services, per person: entrance $10.000 + brujita both ways $25.000. Never part of the deposit.
LOCAL_COSTS = 35000

# id -> (name, sleeps there, has guide)
PACKAGES = {
    "stay": (_("Paquete Estadía"), True, False),
    "stay_guide": (_("Paquete Estadía + Guía"), True, True),
    "guide": (_("Salida con guía, sin dormir"), False, True),
}


def cop(amount):
    return "$" + f"{amount:,}".replace(",", ".")


def quote(package, nights, people=1):
    """Total, deposit and balance in COP."""
    _name, sleeps, guide = PACKAGES[package]
    nights = nights if sleeps else 0
    total = (nights * NIGHT["price"] + guide * GUIDE["price"]) * people
    deposit = (nights * NIGHT["deposit"] + guide * GUIDE["deposit"]) * people
    return {"total": total, "deposit": deposit, "balance": total - deposit}


def trip(people, nights, guide):
    """Whole trip for the calculator, in COP. Same rules as trip() in static/js/calculator.js."""
    stay, tour = nights * NIGHT["price"] * people, guide * GUIDE["price"] * people
    deposit = (nights * NIGHT["deposit"] + guide * GUIDE["deposit"]) * people
    local = LOCAL_COSTS * people
    total = stay + tour + local
    return {"stay": stay, "guide": tour, "local": local, "trip": total, "each": total // people,
            "deposit": deposit, "paypal": deposit + PAYPAL_FEE, "balance": stay + tour - deposit}


def package_for(services, nights):
    """Package that matches the services of an inquiry, or None."""
    guide = bool({"guia", "tours"} & set(services or []))
    if "hospedaje" in (services or []) and nights:
        return "stay_guide" if guide else "stay"
    return "guide" if guide and not nights else None


def deposit_rows(max_nights=3):
    """Rows of the public table, per person."""
    plans = [("guide", 0)]
    for nights in range(1, max_nights + 1):
        plans += [("stay", nights), ("stay_guide", nights)]
    return [
        {"nights": n, "guide": PACKAGES[p][2], **{k: cop(v) for k, v in quote(p, n).items()}}
        for p, n in plans
    ]
