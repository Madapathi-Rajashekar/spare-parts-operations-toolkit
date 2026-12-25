# Spare-parts availability is a data problem first

A spare part that exists in the system but not on the shelf is not inventory.
It is a broken promise — to the mechanic waiting on it, to the customer whose
repair just slipped, and to the planner who trusted the number.

When availability is bad, the instinct is to buy more. That usually makes it
worse: more stock of the wrong parts, more dead stock, same stock-outs. In
practice, availability breaks in a predictable order:

## 1. Master data breaks first

Wrong part numbers, duplicate SKUs, missing supersessions, units of measure
that differ between supplier and warehouse. Every downstream calculation —
forecast, reorder point, ABC class — inherits these errors. Fix identity
before quantity: one part, one record, correct fitment.

## 2. The shelf disagrees with the system

If cycle counting is rare, system stock is fiction. A planner cannot promise
what the shelf cannot prove. Small, frequent counts of A-parts beat an annual
wall-to-wall count that nobody trusts by February.

## 3. Reorder rules are set once and forgotten

Demand moves, lead times move, suppliers change. A reorder point calculated
last year is a historical document. Review rules on a cadence tied to ABC
class: A-parts monthly, B quarterly, C by exception.

## 4. Dead stock eats the availability budget

Every euro parked in parts that have not moved in 180 days is a euro not
available for the parts that stop repairs today. Dead-stock review is not
housekeeping; it is funding for availability. Ask of every dead part: why
did we buy it, and what rule stops the next one?

## 5. Supplier coverage decides where effort pays

With 150+ supplier portals, nobody can manage every supplier equally.
Coverage analysis shows which suppliers can actually supply the catalogue —
those get integrations, framework agreements and attention. The long tail
gets simple, standard rules.

## The order of operations

1. Fix part identity and master data.
2. Make shelf and system agree (cycle counting by ABC class).
3. Set reorder rules from real demand and lead time, at an explicit
   service level.
4. Fund availability by releasing dead stock.
5. Spend supplier-management effort where coverage justifies it.

Purchasing comes last. By then, it is mostly arithmetic — which is what the
[toolkit](../src/spare_parts_toolkit.py) in this repository implements.
