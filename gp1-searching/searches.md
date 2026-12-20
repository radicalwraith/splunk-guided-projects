## Lab 1.1
1. index=shop sourcetype=access_combined -> 4,865. Only the web logs.
2. index=shop error -> 15, all from shopapp01. Not case-sensitive.
## Lab 1.2: Comparing values

| # | Search | Result | What I learned |
|---|---|---|---|
| 1 | `status=500 OR status=503` | 193 | OR must be capitals. |
| 2 | `status IN (500, 503)` | 193 | IN is a shorter way to write a list of ORs. |
| 3 | `status>=500 host=web02` | 150 | A space means AND. web02 has 150 of the 193 server errors. |
| 4 | `bytes>20000` | 750 | Comparisons work on any number field. Most alerts use thresholds like this. |
| 5 | `index=shop status!=200` | 883 | != only checks events that have the field. |
| 6 | `index=shop NOT status=200` | 2,586 | NOT also includes events with no status field (the 1,703 orders). |

## Lab 1.3: Time

| # | Search | Result | What I learned |
|---|---|---|---|
| 1 | `earliest="12/04/2026:00:00:00" latest="12/05/2026:00:00:00"` | 756 | Time in the search overrides the picker. latest is not included. |
| 2 | `status>=500`, 14:00 to 15:00 on 4 Dec | 64 | The incident hour. Normally 1 or 2 errors an hour. |
| 3 | `timechart span=1d count` | 672, 714, 665, 756, 660, 688, 710 | 4 December is the busiest day, partly from failed payment retries. |

### My own searches
- 404s on web02: 89
- Payment server errors, 14:00 to 15:00 on 4 Dec: 60

### Key findings
- web02 causes most server errors (150 of 193).
- The incident: 4 December, 14:00 to 15:00, almost entirely payment failures.

## Practice: real-life questions

| Question | My search | Answer |
|---|---|---|
| Which IPs are bots (python scripts)? | `useragent=*python* \| stats count by clientip \| sort - count` | 203.0.113.50 (97), 198.51.100.23 (93) |
| Which broken links are hit most? | `status=404 \| stats count by uri \| sort - count` | /promo-2025 (76), /old-page (69) |
| Is web02 always bad? | `status>=500 host=web02 \| stats count by date_mday` | 77 on the 4th, but 11 to 15 every day |
| Busiest hour on 4 Dec? | `earliest/latest for 4 Dec \| timechart span=1h count \| sort - count` | 14:00 with 104 (payment retries) |
| Is checkout working? | `uri=/checkout \| stats count by status` | 5 of 199 failed (about 2.5%) |

Lesson: use earliest/latest instead of date_mday. It's faster and won't mix months.

## Lab 1.4: Working with fields

| # | Search | Result | What I learned |
|---|---|---|---|
| 1 | `sort - bytes \| head 5 \| table _time host clientip uri bytes` | 5 rows, all web01 /products, 54,321 to 98,213 bytes | Order matters: sort first, then head. |
| 2 | `\| rename clientip AS "Visitor IP"` | Column renamed | Rename fields into plain English before sharing. Quotes for names with spaces. |
| 3 | `dedup clientip \| stats count` | 302 | dedup keeps one event per value. Counts unique visitors. |
| 4 | `fields host status uri` | Sidebar shows only those fields | fields is for speed, table is for display. |
| 5 | `tail 3 \| table _time host uri status` | First request: 00:15:30 on 1 Dec | tail gives the oldest, head the newest. |

![Biggest responses](screenshots/lab1-4-biggest-responses.png)

### My own searches
- Different pages: 23
- Different visitors on web02: 301

## Practice: Lab 1.4 skills

| Question | My search | Answer |
|---|---|---|
| 5 most recent payment failures | `status=503 uri=/api/payment \| head 5 \| table _time host clientip status` | All on web02, latest 2026-12-07 13:22:10 |
| How many customers tried to pay? | `uri=/api/payment \| dedup clientip \| stats count` | 163 |
| When did each bot last visit? | `useragent=*python* \| dedup clientip \| table _time clientip host uri` | 203.0.113.50 at 21:46:06, 198.51.100.23 at 19:59:54 on 7 Dec |
| 5 biggest checkouts, readable columns | `uri=/checkout \| sort - bytes \| head 5 \| eval Time=strftime(_time, "%Y-%m-%d %H:%M:%S") \| rename ... \| table ...` | Biggest 23,788 bytes on web04 |
| First 5 requests on 4 Dec | `earliest/latest for 4 Dec \| sort _time \| head 5 \| table _time host uri status` | First at 00:13:02 on web02 |

Lessons:
- dedup keeps the first event it sees per value, which is the newest by default.
- Renaming _time turns it into a raw epoch number. Use eval with strftime to make a readable time column.

![Latest payment failures](screenshots/practice1-latest-payment-failures.png)
![Unique payers](screenshots/practice2-unique-payers.png)
![Bot last seen](screenshots/practice3-bot-last-seen.png)
![Biggest checkouts](screenshots/practice4-biggest-checkouts.png)
![First requests on 4 Dec](screenshots/practice5-first-requests-dec4.png)

## Lab 1.5: Turning events into tables

| # | Search | Result | What I learned |
|---|---|---|---|
| 1 | `top limit=5 uri` | / 833, /products 601, /search 399 | top counts, sorts and adds a percent. |
| 2 | `rare limit=3 uri` | /favicon.png, /wp-login.php, /old-page | rare finds the least common values, often the interesting ones. |
| 3 | `stats count by status` | 200: 3982, 404: 279, 500: 86, 503: 107 | The most used command. Website health at a glance. |
| 4 | `stats count avg(bytes) AS avg_bytes by host` | web02 lowest avg (10,333) | stats can calculate several things at once. AS names columns. |
| 5 | `chart count over host by status` | web02: 57 x 500, 93 x 503 | over = rows, by = columns. A column chart makes web02 obvious. |
| 6 | `timechart span=1d count by host` | web02 jumps to 275 on 4 Dec | One line per server over time. The classic monitoring chart. |
| 7 | `top limit=3 clientip` | 203.0.113.50 (97), 198.51.100.23 (93) | The two python bots make 3x more requests than anyone else. |
| 8 | `stats sum(bytes) min(bytes) max(bytes)` | 54,043,654 total, 0 smallest, 98,213 biggest | 304 responses send 0 bytes. |
| 9 | `stats values(method) AS methods count by host` | GET and POST on every host | values() lists distinct values, count counts them. |
| 10 | Picking charts | | One number: single value. Parts: pie. Groups: bar. Time: line. |

![Status by host](screenshots/lab1-5-status-by-host-chart.png)
![Requests by host over time](screenshots/lab1-5-requests-by-host-timechart.png)

### My own searches
- Top failing pages on web02: /api/payment 71 (47%), / 20, /cart 11
- Average size by status: errors are small (about 570 bytes), normal pages about 12,900
- Server errors per hour on 4 Dec: peak of 64 at 14:00

![Errors per hour on 4 Dec](screenshots/lab1-5-errors-per-hour-dec4.png)

## Lab 1.6: Reports, dashboards and alerts

- **Report:** "Server errors by host" (web01 18, web02 150, web03 14, web04 11), shared with the app.
- **Dashboard:** "Trailhead overview", a Classic (Simple XML) dashboard with 4 panels: total requests (single value), server errors by host (column), requests per day (line), top pages (bar).
- **Time picker:** one shared time picker controls every panel.
- **Dropdown with a token:** `host_tok` filters every panel by server. Picking web02 shows 1,560 requests.
- **XML:** edited a panel title directly in the dashboard source.
- **Alert:** "High server errors", runs every 15 minutes over the last 15 minutes, triggers when there are more than 10 server errors, throttled for 1 hour. Tested on 4 Dec 14:00 to 14:15: 23 errors (it would have fired), and 0 on 3 Dec.

Lessons:
- Tokens like `$host_tok$` turn one dashboard into many.
- Throttling stops one incident from sending many alerts.
- "I can't see your report" usually means its permissions are still private.

![Dashboard, all servers](screenshots/lab1-6-dashboard-all.png)
![Dashboard, web02](screenshots/lab1-6-dashboard-web02.png)
![Alert settings](screenshots/lab1-6-alert.png)

## Lab 1.7: Lookups

| # | Search | Result | What I learned |
|---|---|---|---|
| 1 | `\| inputlookup http_status` and `\| inputlookup products` | 6 rows and 12 rows | Always look at a lookup before relying on it. |
| 2 | `stats count by status \| lookup http_status status OUTPUT status_description` | 503 = Service Unavailable (107) | Put the lookup after stats, so it runs on 6 rows instead of 4,865. |
| 3 | `timechart span=1d count AS server_errors \| outputlookup daily_errors.csv` | 7 rows, 85 on 4 Dec | outputlookup saves results as a lookup to reuse later. |

### My own searches
- Top 3 products by name: Trail Runner Shoes 160, Insulated Vest 153, Hiking Boots 153
- web02 status codes with descriptions: 503 Service Unavailable 93, 500 Internal Server Error 57

![Status descriptions](screenshots/lab1-7-status-descriptions.png)
