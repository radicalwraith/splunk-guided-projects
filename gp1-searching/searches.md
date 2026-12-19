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
