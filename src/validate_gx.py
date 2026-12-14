"""Validasi batch dengan Great Expectations (GX Core 1.x) sebagai lapisan kedua."""
import sys
from pathlib import Path

import great_expectations as gx
import great_expectations.expectations as gxe
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent


def build_suite() -> gx.ExpectationSuite:
    suite = gx.ExpectationSuite(name="order_contract_suite")
    for col in ["order_id", "customer_id", "amount", "status", "transaction_date"]:
        suite.add_expectation(gxe.ExpectColumnValuesToNotBeNull(column=col))
    suite.add_expectation(gxe.ExpectColumnValuesToBeUnique(column="order_id"))
    suite.add_expectation(gxe.ExpectColumnValuesToBeBetween(column="customer_id", min_value=1))
    suite.add_expectation(gxe.ExpectColumnValuesToBeBetween(column="amount", min_value=0))
    suite.add_expectation(gxe.ExpectColumnValuesToBeInSet(column="status",
                                                         value_set=["PAID", "PENDING", "CANCELLED"]))
    # aturan bisnis: PAID => payment_date wajib ada
    suite.add_expectation(gxe.ExpectColumnValuesToNotBeNull(
        column="payment_date", row_condition='status == "PAID"', condition_parser="pandas"))
    # kontrak skema: kolom harus persis sama
    suite.add_expectation(gxe.ExpectTableColumnsToMatchSet(
        column_set=["order_id", "customer_id", "amount", "status", "transaction_date", "payment_date"],
        exact_match=True))
    return suite


def run(path: Path) -> bool:
    df = pd.read_csv(path)
    context = gx.get_context(mode="ephemeral")
    asset = context.data_sources.add_pandas("orders_src").add_dataframe_asset("orders")
    batch_def = asset.add_batch_definition_whole_dataframe("whole")
    batch = batch_def.get_batch(batch_parameters={"dataframe": df})
    result = batch.validate(build_suite())
    print("=" * 70)
    print(f"Batch: {path.name}")
    print(f"Success: {result.success}  | {result.statistics['successful_expectations']}/"
          f"{result.statistics['evaluated_expectations']} expectation lolos")
    for r in result.results:
        cfg = r.expectation_config
        col = cfg.kwargs.get("column", "(tabel)")
        mark = "OK  " if r.success else "FAIL"
        extra = "" if r.success else f"  -> {r.result.get('unexpected_count', '')} nilai melanggar"
        cond = " [PAID only]" if cfg.kwargs.get("row_condition") else ""
        print(f"  [{mark}] {cfg.type}({col}){cond}{extra}")
    return result.success


if __name__ == "__main__":
    files = [Path(a) for a in sys.argv[1:]] or [ROOT / "data" / "orders_valid.csv",
                                               ROOT / "data" / "orders_invalid.csv",
                                               ROOT / "data" / "orders_schema_broken.csv"]
    results = [run(f) for f in files]
    sys.exit(0 if all(results) else 1)
