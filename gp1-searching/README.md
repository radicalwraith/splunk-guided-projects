# Guided project 1: Search the shop

Investigating a week of logs from "Trailhead Outfitters", a made-up online shop (4 web servers and an order app, 6,568 events), using Splunk searching, reporting and dashboards.

## What I built
- **Dashboard:** "Trailhead overview", a Simple XML dashboard with 4 panels, a shared time picker, and a server dropdown driven by a token. Source: [`dashboards/trailhead_overview.xml`](dashboards/trailhead_overview.xml)
- **Report:** "Server errors by host", shared with the app
- **Alert:** "High server errors", runs every 15 minutes, fires on more than 10 server errors, throttled for 1 hour
- **Lookups:** status code descriptions and product names, plus a summary lookup created with `outputlookup`
- Report and alert config exported from Splunk: [`config/`](config/)

## What I found
- **One server causes most errors:** web02 had 150 of the 193 server errors (78%).
- **A payment outage on 4 December, 14:00 to 15:00:** 60 of 60 payment requests failed with 503, so payments were 100% down for an hour. Traffic nearly doubled that hour from customers retrying.
- **web02 has an ongoing problem too:** 11 to 15 server errors every day, even outside the incident.
- **Two bots:** 203.0.113.50 and 198.51.100.23 made 190 automated requests (python-requests), over 3x any real visitor.
- **Broken links:** /promo-2025 (76 hits) and /old-page (69) return 404, likely old marketing links. /wp-login.php hits are bots scanning for WordPress.

## Skills used
Search filters, wildcards, `OR`/`IN`/`NOT`, time ranges with `earliest`/`latest`, `table`, `sort`, `rename`, `dedup`, `head`/`tail`, `stats`, `top`, `rare`, `chart`, `timechart`, `eval` with `round`, `substr` and `strftime`, `lookup`, `inputlookup`, `outputlookup`, reports, Simple XML dashboards with tokens, and scheduled alerts with throttling.

## Files
- [`searches.md`](searches.md): every search, its result, and what I learned
- [`screenshots/`](screenshots/): results and the dashboard

![Dashboard](screenshots/lab1-6-dashboard-all.png)
