# Management findings and action plan

## Verified findings

The revised pipeline identified **6,534 late orders** among **96,470 eligible delivered orders**. The on-time delivery rate was **93.2%**, median lead time was **10.2 days**, and sales associated with late orders totalled **R$985,924** (7.46% of eligible item sales). These figures supersede the original filtered-segment estimate. They describe historical Olist orders, not measured losses or Harrods operations.

Among **95,082 orders with complete, valid fulfilment timestamps**, carrier-to-customer transit averaged **27.9 days for late orders** and **8.0 days for on-time orders**. This is a starting point for investigating carrier and route performance, not evidence that a particular carrier or route caused the delay.

## Decision framework

| Evidence to examine | Potential management action | Success measure |
|---|---|---|
| High volume and delayed sales exposure | Prioritise high-impact seller and route investigations | Delayed sales exposure and on-time rate |
| Longer approval-to-carrier handover among late orders | Review dispatch planning and seller handover processes | Processing time and dispatch proxy |
| Longer carrier-to-customer transit | Investigate route coverage and carrier capacity | Transit time and P90 lead time |
| Peak demand coincides with declining SLA | Plan peak fulfilment capacity and monitor cohorts | Peak-period on-time rate |
| Low review scores associated with lateness | Test proactive customer communication | Review scores and on-time rate |

Rank interventions by evidence strength, volume affected, expected benefit and implementation effort. These are investigation hypotheses, not confirmed causal findings.

## Limitations

- Olist is a historical Brazilian marketplace, not Harrods or a luxury inventory dataset.
- Delivered-only SLA excludes cancelled/unavailable/undelivered orders. Report order statuses separately.
- Order-level delivery timestamps do not isolate responsibility among individual sellers or carriers.
- Item sales value is not profit, compensation, refund value or realised financial loss.
- Missing or negative fulfilment stage durations are excluded from complete-case comparisons; report sample coverage.
- Reviews can be selectively missing; associations do not prove causation.
- Boundary months and incomplete delivery cohorts require care. The data has limited seasonal history.
- No actual stock levels, complete-quantity fulfilment data or replenishment records: do not claim measured OTIF, safety stock or inventory optimisation.
