# Guided project 2: Organize the shop's data

Splunk Enterprise in Docker, index=shop, time range All time.

## Lab 2.1: The stats family

| # | Search | Result | What I learned |
|---|---|---|---|
| 1 | `stats count dc(clientip) AS unique_visitors by host` | 300, 301, 284, 292 unique visitors | dc() is distinct count, faster than dedup. |
| 2 | `stats count AS total count(eval(status>=500)) AS server_errors by host \| eval error_pct=...` | web02 9.62%, others 1 to 1.6% | count(eval(...)) counts only matching events. Rates beat raw counts. |
| 3 | `event=ORDER_CREATED \| stats count sum(amount)` | 600 orders, 72,597.49 revenue | Splunk answers business questions too. |
| 4 | `event=PAYMENT \| stats count avg(latency_ms) max(latency_ms) by result` | Declines avg 1,574 ms vs 564 ms | Declined payments take nearly 3x longer. |
| 5 | `event=PAYMENT \| stats count by payment` | VISA 285, MC 167, PayPal 107, AMEX 41 | |
| 6 | `stats stdev(bytes) by host` | web01 biggest spread (8,385) | stdev shows how spread out values are. |
| 7 | `bin _time span=1d \| stats count by _time` | Same 7 daily counts as timechart | bin rounds times into buckets. Use it to group by time and other fields. |
| 8 | `chart count over host by method \| addtotals` and `addcoltotals` | Totals column and TOTAL 4,865 row | addtotals goes across, addcoltotals adds up columns. |
| 9 | `timechart span=1d count \| trendline sma3(count)` | 683.67 on 3 Dec | Moving average of 3 days smooths out noise. |
| 10 | `timechart span=1d count \| predict count future_timespan=3` | Forecast for 8 to 10 Dec | Used for capacity planning. |
| 11 | `timechart span=1h count \| timewrap 1d` | 14:00 bump on 4 Dec stands out | Stacking days shows whether today is normal. |

### stats vs eval
- eval works on each row and adds a column. Same number of rows.
- stats squashes rows into one row per group, like a pivot table.

### My own searches
- Decline rate by card (rate pattern): PayPal highest at 9.35%, even though VISA has the most declines (25).
- Revenue by category (lookup before stats): Footwear 26,471.55 and Outerwear 26,391.42 lead. Accessories sell the most items but earn the least.

### How I turn a question into a search
1. Which data, 2. which events, 3. grouped by what, 4. what number, 5. finishing touches (eval, lookup, sort).

![Error rate by host](screenshots/lab2-1-error-pct.png)
![Revenue by category](screenshots/lab2-1-revenue-by-category.png)
