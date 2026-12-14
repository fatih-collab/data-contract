"""Percobaan: validasi satu record (valid vs invalid) dengan Pydantic."""
from pydantic import ValidationError

from contract import OrderContract

CASES = {
    "VALID - PAID lengkap": dict(order_id=1, customer_id=10, amount=100000.0, status="PAID",
                                 transaction_date="2026-11-01", payment_date="2026-11-01"),
    "VALID - PENDING tanpa payment_date": dict(order_id=2, customer_id=11, amount=5000.0, status="PENDING",
                                               transaction_date="2026-11-01", payment_date=None),
    "INVALID - customer_id negatif": dict(order_id=3, customer_id=-1, amount=5000.0, status="PENDING",
                                          transaction_date="2026-11-01", payment_date=None),
    "INVALID - amount negatif": dict(order_id=4, customer_id=12, amount=-1.0, status="PENDING",
                                     transaction_date="2026-11-01", payment_date=None),
    "INVALID - status tidak dikenal": dict(order_id=5, customer_id=13, amount=1.0, status="REFUNDED",
                                           transaction_date="2026-11-01", payment_date=None),
    "INVALID - PAID tanpa payment_date": dict(order_id=6, customer_id=14, amount=1.0, status="PAID",
                                              transaction_date="2026-11-01", payment_date=None),
    "INVALID - field ekstra (coupon_code)": dict(order_id=7, customer_id=15, amount=1.0, status="PENDING",
                                                 transaction_date="2026-11-01", payment_date=None,
                                                 coupon_code="X"),
    "INVALID - tipe salah (amount string)": dict(order_id=8, customer_id=16, amount="seratus", status="PENDING",
                                                 transaction_date="2026-11-01", payment_date=None),
}

if __name__ == "__main__":
    for name, rec in CASES.items():
        try:
            OrderContract(**rec)
            print(f"[PASS] {name}")
        except ValidationError as e:
            print(f"[FAIL] {name}")
            for err in e.errors():
                loc = ".".join(str(x) for x in err["loc"]) or "(record)"
                print(f"       - {loc}: {err['msg']}")
