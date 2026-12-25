# Spare Parts Operations Toolkit

Practical calculations for after-sales and spare-parts operations, built by an
operations practitioner who has run spare-parts procurement across 150+ EU
supplier portals and product-owned an internal spare-parts platform used at
four sites.

Most spare-parts problems are not purchasing problems. They are data and
rules problems: the part exists in the system but not on the shelf, the
reorder rule was set once and never revisited, dead stock quietly eats the
budget that availability needed. This toolkit implements the small set of
calculations that keep that under control.

## What's inside

| Function | Operational question it answers |
| --- | --- |
| `abc_classification` | Which parts deserve tight control, and which deserve simple rules? |
| `safety_stock` / `reorder_point` | How much buffer does a 95% service level actually require at this lead time? |
| `dead_stock` | What is sitting on shelves with no movement, and how much cash is tied up in it? |
| `supplier_coverage` | Which suppliers cover enough of the catalogue to justify integration or a framework agreement? |

## Run the demo

No dependencies. Python 3.10+.

```bash
python3 src/spare_parts_toolkit.py data/sample_parts.csv
python3 -m unittest discover tests
```

The sample catalogue is synthetic demo data (20 SKUs). No employer or
customer data is used anywhere in this repository.

## The thinking behind it

- [Spare-parts availability framework](docs/availability-framework.md) —
  why availability is a data problem before it is a purchasing problem.

## About the author

**Rajashekar Madapathi** — Operations & Product, spare parts and supply chain,
based in Germany (Stuttgart / Hannover).

- Portfolio: https://madapathi-rajashekar.vercel.app
- LinkedIn: https://www.linkedin.com/in/rajashekar-madapathi

Internal tools I product-own and build for live operations are described in
the portfolio. This repository is the public, reusable part of that work:
the calculations and frameworks, with synthetic data.
