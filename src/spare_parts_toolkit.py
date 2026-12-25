"""Spare-parts operations toolkit.

Small, dependency-free calculations that come up again and again in
after-sales and spare-parts operations:

- ABC classification by annual consumption value
- Safety stock and reorder point from demand variability and lead time
- Dead-stock detection from last-movement dates
- Supplier coverage analysis (how much of the catalogue each supplier covers)

All examples use synthetic data. No employer or customer data is included.
"""

from __future__ import annotations

import csv
import math
from dataclasses import dataclass
from datetime import date
from pathlib import Path
from statistics import NormalDist


@dataclass
class Part:
    sku: str
    description: str
    unit_cost_eur: float
    annual_demand: float
    stock_on_hand: int
    last_movement: date
    suppliers: tuple[str, ...] = ()

    @property
    def annual_consumption_value(self) -> float:
        return self.unit_cost_eur * self.annual_demand


def abc_classification(parts: list[Part], a_share: float = 0.80, b_share: float = 0.95) -> dict[str, str]:
    """Classify parts A/B/C by cumulative annual consumption value.

    A parts drive roughly the first ``a_share`` of total value, B the next
    slice up to ``b_share``, C the long tail. A parts deserve tight control
    (frequent review, accurate master data); C parts deserve simple rules.
    """
    if not 0 < a_share < b_share < 1:
        raise ValueError("expected 0 < a_share < b_share < 1")
    ranked = sorted(parts, key=lambda p: p.annual_consumption_value, reverse=True)
    total = sum(p.annual_consumption_value for p in ranked)
    if total <= 0:
        return {p.sku: "C" for p in ranked}
    classes: dict[str, str] = {}
    cumulative = 0.0
    for part in ranked:
        # Class by the cumulative share before this part, so a single part
        # worth more than the A threshold is still an A part.
        share_before = cumulative / total
        classes[part.sku] = "A" if share_before < a_share else "B" if share_before < b_share else "C"
        cumulative += part.annual_consumption_value
    return classes


def safety_stock(daily_demand_std: float, lead_time_days: float, service_level: float = 0.95) -> float:
    """Safety stock for a target cycle service level.

    safety_stock = z(service_level) * sigma_daily_demand * sqrt(lead_time)
    """
    if daily_demand_std < 0 or lead_time_days < 0:
        raise ValueError("demand std and lead time must be non-negative")
    if not 0 < service_level < 1:
        raise ValueError("service_level must be between 0 and 1")
    z = NormalDist().inv_cdf(service_level)
    return z * daily_demand_std * math.sqrt(lead_time_days)


def reorder_point(avg_daily_demand: float, lead_time_days: float, safety: float) -> float:
    """Stock level at which a replenishment order should be placed."""
    if avg_daily_demand < 0 or lead_time_days < 0 or safety < 0:
        raise ValueError("inputs must be non-negative")
    return avg_daily_demand * lead_time_days + safety


def dead_stock(parts: list[Part], as_of: date, idle_days: int = 180) -> list[Part]:
    """Parts with stock on hand but no movement for at least ``idle_days``.

    Dead stock is cash sitting on a shelf. The operational question is not
    only "what is dead?" but "why did we buy it, and what rule stops the
    next one?" - see docs/availability-framework.md.
    """
    return [
        p for p in parts
        if p.stock_on_hand > 0 and (as_of - p.last_movement).days >= idle_days
    ]


def supplier_coverage(parts: list[Part]) -> dict[str, float]:
    """Share of SKUs each supplier can supply (0-1).

    Coverage analysis decides where integrations and framework agreements
    pay off: a supplier covering 60% of the catalogue is worth an EDI/API
    connection; one covering 2% is a manual portal login.
    """
    if not parts:
        return {}
    counts: dict[str, int] = {}
    for part in parts:
        for supplier in set(part.suppliers):
            counts[supplier] = counts.get(supplier, 0) + 1
    return {s: round(c / len(parts), 4) for s, c in sorted(counts.items(), key=lambda kv: -kv[1])}


def load_parts(csv_path: str | Path) -> list[Part]:
    """Load parts from CSV with columns:
    sku,description,unit_cost_eur,annual_demand,stock_on_hand,last_movement,suppliers
    Suppliers are separated by ';'.
    """
    parts: list[Part] = []
    with open(csv_path, newline="", encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            parts.append(Part(
                sku=row["sku"].strip(),
                description=row["description"].strip(),
                unit_cost_eur=float(row["unit_cost_eur"]),
                annual_demand=float(row["annual_demand"]),
                stock_on_hand=int(row["stock_on_hand"]),
                last_movement=date.fromisoformat(row["last_movement"].strip()),
                suppliers=tuple(s.strip() for s in row.get("suppliers", "").split(";") if s.strip()),
            ))
    return parts


def demo(csv_path: str | Path, as_of: date | None = None) -> str:
    parts = load_parts(csv_path)
    as_of = as_of or date.today()
    classes = abc_classification(parts)
    lines = [f"Catalogue: {len(parts)} SKUs (synthetic demo data)", "", "ABC classification:"]
    for cls in "ABC":
        skus = [s for s, c in classes.items() if c == cls]
        lines.append(f"  {cls}: {len(skus)} SKUs")
    dead = dead_stock(parts, as_of)
    tied = sum(p.unit_cost_eur * p.stock_on_hand for p in dead)
    lines += ["", f"Dead stock (no movement 180+ days): {len(dead)} SKUs, EUR {tied:,.2f} tied up"]
    lines += [f"  - {p.sku} {p.description} (last movement {p.last_movement})" for p in dead]
    lines += ["", "Supplier coverage:"]
    lines += [f"  {s}: {share:.0%} of SKUs" for s, share in supplier_coverage(parts).items()]
    ss = safety_stock(daily_demand_std=2.0, lead_time_days=10, service_level=0.95)
    rop = reorder_point(avg_daily_demand=5.0, lead_time_days=10, safety=ss)
    lines += ["", "Example replenishment (avg 5/day, sigma 2/day, 10-day lead time, 95% service):",
              f"  safety stock = {ss:.1f} units, reorder point = {rop:.1f} units"]
    return "\n".join(lines)


if __name__ == "__main__":
    import sys
    print(demo(sys.argv[1] if len(sys.argv) > 1 else Path(__file__).parent.parent / "data" / "sample_parts.csv"))
