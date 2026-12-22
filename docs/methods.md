# Methods and controls

## Model

~~~mermaid
erDiagram
    DimDate ||--o{ FactTransaction : date
    DimTransactionType ||--o{ FactTransaction : type
    DimCustomer ||--o{ FactTransaction : customer_id
    DimCustomer ||--o{ FactHolding : customer_id
    DimProduct ||--o{ FactHolding : product
    DimCustomer ||--|| FactCustomerSnapshot : customer_id
~~~

The transaction grain is a source row. The holding grain is a distinct customer and product pair. Joining those facts on ID alone would multiply transaction values by the number of products held. Aggregate first or use an existence test. The snapshot contains one row per customer and cannot supply historical monthly attributes.

## Verification

- 48,723 unique customer IDs. All transactions resolve to a customer. Total gross flow is COP 12,544,849,568,700 across four transaction types. Amounts are positive, including withdrawals.
- 102 repeat rows after the first are retained. Without a transaction ID, identical same-day values can represent different events. Transaction counts, totals and both date boundaries reconcile to tx_count, total_tx_volume, first_tx and last_tx for every ID. The alternative total_transaction_volume matches just one ID.
- All 18,263 missing utilization ratios belong to customers without a card. Five ownership flags produce 115,394 distinct holdings. The supplied active_products field has a separate meaning.
- Q01–05 cover quality, Q06–10 customer mix, Q11–15 transaction activity, Q16–20 value and frequency, Q21–25 digital engagement, Q26–30 products, Q31–35 retention, Q36–40 estimated value and Q41–45 service. For Q34, cohorts use first observed activity. Q20 is a separate descriptive screen.

## Three different populations

1. Monthly retention counts people active in both T and T+1 over those active in T. December has no following month.
2. The rolling comparison includes every ID seen before each evaluation month. Use April through November to allow at least three calendar months of history and avoid partial December outcomes. Compute F as prior row count and R as calendar days from the last transaction to the first day of the evaluation month. Flag customers above the 60th percentile on both measures. The frequent peer group exceeds the same frequency threshold with R at or below the cutoff. Report any activity during the evaluation month. Customers can recur across months, so the eight comparisons are dependent. No snapshot estimates enter the rule.
3. The year-end RFM table uses December 30 as reference. M is gross COP. Each score starts at one and gains one point per strictly exceeded quintile boundary. Reverse R. Assign frequent customers with scores F ≥ 4 to recent (R ≥ 4) or gap (R ≤ 2) groups first. Assign remaining customers with M ≥ 4 to high volume. Other customers form the residual. The 2,911 year-end gap customers have no January 2024 follow-up.

## Next decision

First compare customers within narrower transaction count and tenure bands. Then randomize consenting eligible customers between a reminder and usual service. Measure the 30-day active share in each arm and report the percentage-point difference with uncertainty, opt-outs and cost per incremental return. The historical analysis contains no intervention or control assignment.
