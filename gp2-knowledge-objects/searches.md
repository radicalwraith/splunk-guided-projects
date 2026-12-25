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

## Lab 2.2: eval

| # | Search | Result | What I learned |
|---|---|---|---|
| 1 | `eval status_class=case(status<300,"success", status<400,"redirect", status<500,"client error", true(),"server error")` | success 3,982, redirect 411, client error 279, server error 193 | case() checks conditions in order. true() is the catch-all. |
| 2 | `eval kb=round(bytes/1024,1) \| stats max(kb)` | 95.9 KB | Convert units so people can read them. |
| 3 | `eval day=strftime(_time,"%A") \| stats count by day` | Friday busiest (756) | %A is the weekday, %H the hour. |
| 4 | `eval visitor=if(like(useragent,"python%"),"bot","human")` | 190 bots, 4,675 humans | if() is case() with two outcomes. In like(), % means anything. |
| 5 | `eval label=coalesce(event,"ERROR_LINE")` | 15 error lines that have no event field | coalesce() returns the first non-empty value. Without it, stats drops events with no value. |
| 6 | `eval network=if(cidrmatch("10.0.0.0/8",clientip),"internal","external")` | 190 external, all bots | cidrmatch() checks if an IP is in a range. |
| 7 | `where match(uri,"^/product/\d+$") \| eval product_id="P".substr(uri,10) \| ... \| lookup products` | P101 Trail Runner Shoes (160) | match() uses a regex, stricter than a wildcard. |
| 8 | `stats sum(bytes) AS total \| eval total=tostring(total,"commas")` | 54,043,654 | tostring with commas makes numbers readable. Do it last. |

### My own searches
- Response sizes with case(): medium 3,405, large 750, small 710
- Business hours vs after hours: 2,563 vs 2,302

Lessons:
- Watch boundaries: >= includes the value, > doesn't. Using >9 instead of >=9 silently dropped the 9 o'clock hour.
- strftime returns text. Use tonumber() before comparing it to a number.

![Status classes](screenshots/lab2-2-status-class.png)

## Lab 2.3: Filtering results

| # | Search | Result | What I learned |
|---|---|---|---|
| 1 | `stats count by clientip \| where count > 50` | 2 bots (97 and 93) | where can filter on fields stats creates. Most alerts end like this. |
| 2 | `event IN (PAYMENT, SHIPPED) \| fillnull value="none" carrier \| stats count by carrier` | none: 600 | stats by a field silently drops events with no value. fillnull makes them visible. |
| 3 | `regex useragent="iPhone\|Android" \| stats count` | 2,352 mobile requests | regex filters with a regular expression. The \| inside quotes means OR. |
| 4 | `eventstats avg(bytes) AS avg_bytes \| where bytes > avg_bytes \| stats count` | 2,433 | eventstats adds a result to every event without squashing. Only where can compare two fields. |

### search vs where
- search: simple matches and wildcards, fastest, use it as early as possible.
- where: comparisons, maths, comparing two fields. Text values need quotes.

### My own searches
- Pages with more than 50 not-found errors: `status=404 | stats count by uri | where count > 50` gave 4 pages (/promo-2025 76, /old-page 69, /wp-login.php 67, /favicon.png 67)
- Orders worth more than the average: `event=ORDER_CREATED | eventstats avg(amount) AS avg_amount | where amount > avg_amount | stats count` gave 221 of 600 (average 121.00)
