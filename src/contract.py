"""Data contract untuk Order Service (Pydantic v2)."""
from __future__ import annotations

from datetime import date
from typing import Literal, Optional

from pydantic import BaseModel, ConfigDict, Field, model_validator

# ---------------------------------------------------------------------------
# Kontrak dalam bentuk tabel (dokumentasi, dipakai juga untuk laporan)
# ---------------------------------------------------------------------------
CONTRACT_TABLE = [
    # field,            tipe,   wajib?,                 aturan
    ("order_id",         "int",  "Ya (identifier)",      "> 0, unik"),
    ("customer_id",      "int",  "Ya (identifier)",      "> 0"),
    ("amount",           "float", "Ya",                  ">= 0"),
    ("status",           "str",  "Ya",                   "PAID | PENDING | CANCELLED"),
    ("transaction_date", "date", "Ya",                   "format YYYY-MM-DD"),
    ("payment_date",     "date", "Hanya jika PAID",      "wajib terisi bila status = PAID"),
]


class OrderContract(BaseModel):
    """Kontrak data transaksi. Field di luar kontrak DITOLAK (extra=forbid)."""

    model_config = ConfigDict(extra="forbid", strict=True)

    order_id: int = Field(gt=0)
    customer_id: int = Field(gt=0)
    amount: float = Field(ge=0)
    status: Literal["PAID", "PENDING", "CANCELLED"]
    # date dibiarkan lax agar string ISO 'YYYY-MM-DD' dari CSV dapat diparse
    transaction_date: date = Field(strict=False)
    payment_date: Optional[date] = Field(default=None, strict=False)

    @model_validator(mode="after")
    def paid_requires_payment_date(self) -> "OrderContract":
        if self.status == "PAID" and self.payment_date is None:
            raise ValueError("payment_date wajib diisi jika status = PAID")
        return self
