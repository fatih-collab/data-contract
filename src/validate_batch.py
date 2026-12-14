"""Validasi batch CSV + quality gate fail-fast + simulasi load ke warehouse."""
from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd
from pydantic import ValidationError

from contract import OrderContract

ROOT = Path(__file__).resolve().parent.parent
WAREHOUSE = ROOT / "data" / "warehouse_orders.csv"


def read_batch(path: Path) -> list[dict]:
    df = pd.read_csv(path)
    # NaN -> None, nilai numpy -> tipe Python asli (agar strict mode relevan)
    df = df.astype(object).where(df.notna(), None)
    return df.to_dict(orient="records")


def validate_batch(path: Path) -> list[tuple[int, list[str]]]:
    """Kembalikan daftar (nomor_baris, [pesan error]) untuk semua record yang gagal."""
    failures = []
    for i, rec in enumerate(read_batch(path), start=1):
        try:
            OrderContract(**rec)
        except ValidationError as e:
            msgs = [f"{'.'.join(map(str, err['loc'])) or '(record)'}: {err['msg']}" for err in e.errors()]
            failures.append((i, msgs))
    return failures


def quality_gate(path: Path) -> bool:
    """Fail-fast: satu record gagal => seluruh batch ditolak."""
    n = len(read_batch(path))
    failures = validate_batch(path)
    print(f"Batch      : {path.name}  ({n} record)")
    if failures:
        print(f"Hasil      : FAIL  ({len(failures)} dari {n} record melanggar kontrak)")
        for row, msgs in failures:
            print(f"  baris {row}:")
            for m in msgs:
                print(f"     - {m}")
        return False
    print(f"Hasil      : PASS  (semua {n} record sesuai kontrak)")
    return True


def load_to_warehouse(path: Path) -> bool:
    if not quality_gate(path):
        print("Keputusan  : BATCH DITOLAK - tidak ada data ditulis ke warehouse.\n")
        return False
    df = pd.read_csv(path)
    header = not WAREHOUSE.exists()
    df.to_csv(WAREHOUSE, mode="a", header=header, index=False)
    print(f"Keputusan  : BATCH DITERIMA - {len(df)} baris ditulis ke {WAREHOUSE.name}.\n")
    return True


def warehouse_rows() -> int:
    return len(pd.read_csv(WAREHOUSE)) if WAREHOUSE.exists() else 0


if __name__ == "__main__":
    files = [Path(a) for a in sys.argv[1:]] or [ROOT / "data" / "orders_valid.csv",
                                               ROOT / "data" / "orders_invalid.csv",
                                               ROOT / "data" / "orders_schema_broken.csv"]
    ok_all = True
    for f in files:
        print("=" * 70)
        ok_all &= load_to_warehouse(f)
        print(f"Isi warehouse sekarang: {warehouse_rows()} baris")
    sys.exit(0 if ok_all else 1)
