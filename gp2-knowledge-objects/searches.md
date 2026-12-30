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

## Lab 2.4: Correlating events

| # | Search | Result | What I learned |
|---|---|---|---|
| 1 | `order_id=* \| transaction order_id \| stats count avg(duration)` | 600 orders, 257.0 min average | transaction groups events by a shared ID and adds duration and eventcount. |
| 2 | `transaction order_id \| stats count by eventcount` | 488 complete, 112 never shipped | Finding what didn't finish is often the most useful result. |
| 3 | `stats min(_time) AS start max(_time) AS end by order_id \| eval duration=end-start \| stats ...` | Same answer, 600 and 257.0 | stats does the same job much faster than transaction. |
| 4 | Same, then `sort - duration \| head 1` | ORD-10071, 35,945 seconds | Slowest order, just under 10 hours. |
| 5 | `transaction order_id maxspan=1h` and `startswith/endswith` | About 1,063 and 488 | Use transaction only when you need maxspan, maxpause, startswith or endswith. |

### My own searches
- Orders that took more than 8 hours: 119
  `order_id=* | stats min(_time) AS start max(_time) AS end by order_id | eval duration_hrs=(end-start)/3600 | where duration_hrs > 8 | stats count`
- Fastest carrier: UPS (298.6 min), then Purolator (321.0), then CanadaPost (325.6)
  `stats min(_time) max(_time) values(carrier) AS carrier by order_id | where isnotnull(carrier) | eval duration_min=... | stats count avg(duration_min) by carrier`

### The two-stats pattern
1. The first stats, by the ID, turns scattered events into one row per order.
2. The second stats, by a group, summarises those rows (per carrier, per team, per desk).
values(field) pulls a field from whichever event has it onto the combined row.

![Events per order](screenshots/lab2-4-events-per-order.png)
![Carrier speed](screenshots/lab2-4-carrier-speed.png)

## Lab 2.5: Knowledge objects

Knowledge objects are saved into Splunk, so they work in every search, for everyone.

| Object | What I built | Check | Result |
|---|---|---|---|
| Field extraction | `failed_order` from gateway error lines (regex `order (?<failed_order>ORD-\d+)`) | `failed_order=*` | 15 events, no rex needed |
| Field alias | `clientip` = `src` on access_combined | `stats dc(src)` | 302 |
| Calculated field | `kb = round(bytes/1024,1)` | `stats max(kb)` | 95.9 |
| Event types | `web_server_error`, `order_declined`, `gateway_error` | `eventtype=...` | 193, 49, 15 |
| Tag | `error` on all three event types | `tag=error \| stats count by eventtype` | 257 across web and order data |
| Macros | `shop_web` and `error_rate_by(1)` | `` `shop_web` \| `error_rate_by(uri)` `` | /api/payment 30.54% |
| Workflow action | "All orders for $customer$" | Click C1064 | 8 orders |

### My own searches
- POST vs GET error rate with the macro: POST 12.45%, GET 2.56%
- Tagged errors per day with the tag: 110 on 4 Dec, 19 to 29 on other days

Lesson: build it once, use it everywhere. Change a definition in one place and every search, dashboard and alert using it updates.

![Errors by tag](screenshots/lab2-5-tag-error.png)
![Error rate by page](screenshots/lab2-5-macro-uri.png)

## Lab 2.6: Automatic lookups

An automatic lookup is a saved rule: for every shop:orders event, match product_id against products.csv and add product_name, category and price. It runs at search time, so the raw events never change, and an edit to the CSV shows up in every search straight away.

Setup: Settings, Lookups, Automatic lookups, New. Name products_auto, table products, sourcetype shop:orders, input product_id = product_id, outputs product_name, category, price. Permissions: All apps.

| Search | Result |
|---|---|
| Revenue by category, no lookup command | Footwear 26471.55, Outerwear 26391.42, Bags 12183.00, Accessories 7551.52 |
| `top limit=3 product_name` | Rain Jacket 60, Insulated Vest 57, Water Bottle 53 |
| Top 3 products by revenue | Rain Jacket 12814.00 (60 orders), Hiking Boots 12663.00 (49), Trail Runner Shoes 9489.27 (52) |
| Least ordered (`rare product_name`) | Tie: Fleece Hoodie and Daypack 20L, 42 each |

Top revenue search:
    index=shop sourcetype=shop:orders event=ORDER_CREATED
    | stats count AS orders sum(amount) AS revenue by product_name
    | eval revenue=round(revenue,2) | sort - revenue | head 3

Lessons: group by the readable field (product_name), not the ID. Counts and revenue tell different stories. With rare or top, check for ties, since limit=1 would hide one of them.

![Revenue by category](screenshots/lab2-6-revenue-by-category.png)
![Top revenue products](screenshots/lab2-6-top-revenue-products.png)

## Lab 2.7: Data models and Pivot

A data model is a saved filter with folders inside it. Build it once, then anyone can use Pivot (no SPL), and acceleration pre-builds counts so tstats returns fast even on huge data.

Structure of Shop_Web:
    Requests        index=shop sourcetype=access_combined (fields: clientip, method, status, uri, bytes)
     ├─ Server_Errors  status>=500
     └─ Not_Found      status=404

| Check | Result |
|---|---|
| Pivot, Server_Errors split by host | web01 18, web02 150, web03 14, web04 11 (193) |
| Pivot, Not_Found | 279 |
| tstats, 404s by host | web01 78, web02 89, web03 48, web04 64 |

    | tstats count from datamodel=Shop_Web where nodename=Requests.Server_Errors by host
    | tstats count from datamodel=Shop_Web where nodename=Requests.Not_Found by host

Lessons:
- Normal search reads every raw event. tstats reads pre-built summaries from an accelerated data model, so it is much faster.
- tstats starts with a pipe because it generates results itself.
- Fields I added need the dataset prefix (Requests.status). Built-in fields do not (host, source, sourcetype, _time).
- An accelerated data model is locked. Build first, accelerate last. To change it, turn acceleration off, edit, turn it back on.

![Pivot server errors by host](screenshots/lab2-7-pivot-server-errors.png)
![tstats by host](screenshots/lab2-7-tstats.png)

## Lab 2.8: KV Store

A CSV lookup is like a printed list: change one line and you replace the whole file. The KV Store is a small database inside Splunk where rows can be added or updated one at a time, and searches can write to it with outputlookup. Use CSV for static reference data, KV Store for data that changes or that searches update (watchlists, open incident tracking, maintenance suppression lists).

Setup:
1. collections.conf in the search app: [customer_flags] with field.customer = string, field.declines = number
2. Restart Splunk (config files are only read at startup)
3. Lookup definition customer_flags, type KV Store, destination app search, permissions All apps

Fill the watchlist:
    index=shop sourcetype=shop:orders event IN (ORDER_CREATED, PAYMENT)
    | stats values(customer) AS customer values(result) AS result by order_id
    | where result="DECLINED"
    | stats count AS declines by customer
    | outputlookup customer_flags

| Check | Result |
|---|---|
| inputlookup customer_flags | 41 customers, C1061 top with 3 declines |
| Orders placed by flagged customers | 231 |
| Customers with 2+ declines | 7 |
| Total order value from flagged customers | 27,339.26 |

Problem I hit: the lookup definition was saved in the launcher app, but the collection was in the search app, so outputlookup failed with "collection does not exist". Fix: move the definition to the search app. Lesson: when a lookup works in one place but not another, check the object's app and permissions first.

![KV Store table](screenshots/lab2-8-kvstore-table.png)
![Flagged orders](screenshots/lab2-8-flagged-orders.png)
