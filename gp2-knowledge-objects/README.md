# Guided project 2: Organize the shop's data

Splunk Power User skills, on the same shop dataset as Guided project 1.

## What I built
- Reports using the full stats family, eval, where, fillnull and transaction
- Knowledge objects: field extraction, field alias, calculated field, event types, tags, macros with arguments, a workflow action
- An automatic lookup that adds product name, category and price to every order
- A data model (Shop_Web) with Pivot, acceleration and tstats
- A KV Store watchlist of customers with declined payments, filled by a search

## Key findings
- Payments page error rate 30.54%, POST error rate 12.45% vs GET 2.56%
- Footwear and Outerwear bring in the most revenue, Accessories sell the most units but earn the least
- 41 customers had a declined payment, and they placed 231 orders worth 27,339.26

## Files
- searches.md: every search with results and lessons, lab by lab
- screenshots/: proof of each result
- config/: the .conf files Splunk wrote for everything I built (props, transforms, eventtypes, tags, macros, collections, data model JSON)

## Lessons
- Build it once, use it everywhere: knowledge objects keep searches short and consistent across a team
- tstats on an accelerated data model is far faster than a raw search
- When something works for one user or app but not another, check the object's app and permissions
