#!/usr/bin/env python3
"""
Generate a reproducible ledger dataset (approx 2,000 rows) for grounded compute demonstrations.
Columns: order_id, type, status, customer_id, currency, amount, fee, method.
"""

import json
import random
from pathlib import Path

def generate_ledger(count: int = 2000, seed: int = 42) -> list:
    random.seed(seed)
    types = ["ORDER", "PAYMENT", "REFUND"]
    type_weights = [0.65, 0.30, 0.05]
    statuses = ["COMPLETED", "PENDING", "FAILED", "CANCELLED"]
    status_weights = [0.75, 0.15, 0.06, 0.04]
    currencies = ["USD", "EUR", "GBP"]
    methods = ["credit_card", "bank_transfer", "paypal", "crypto"]

    rows = []
    for i in range(1, count + 1):
        order_type = random.choices(types, weights=type_weights)[0]
        status = random.choices(statuses, weights=status_weights)[0]
        currency = random.choice(currencies)
        method = random.choice(methods)
        customer_id = f"CUST-{(i % 250) + 1:03d}"
        
        base_amt = round(random.uniform(12.50, 1850.0), 2)
        fee = round(base_amt * random.uniform(0.015, 0.035), 2)

        rows.append({
            "order_id": f"ORD-{1000 + i}",
            "type": order_type,
            "status": status,
            "customer_id": customer_id,
            "currency": currency,
            "amount": base_amt,
            "fee": fee,
            "method": method
        })

    return rows

def main():
    root = Path(__file__).resolve().parent.parent
    out_dir = root / "examples" / "data"
    out_dir.mkdir(parents=True, exist_ok=True)
    out_file = out_dir / "ledger.json"

    ledger = generate_ledger(2000, seed=42)
    with open(out_file, "w", encoding="utf-8") as f:
        json.dump(ledger, f, indent=2)

    print(f"Generated {len(ledger)} rows to {out_file}")

if __name__ == "__main__":
    main()
