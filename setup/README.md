# Lab setup: Splunk Enterprise in Docker

## Environment
- Splunk Enterprise running in Docker Desktop on macOS (Apple Silicon, via Rosetta)
- Official image: `splunk/splunk:latest` from Docker Hub
- Ports: 8000 (Splunk Web), 8088 (HEC), 8089 (management), 9997 (forwarder receiver)
- Indexed data kept in a named Docker volume, `splunk-data`, so it survives container rebuilds

## Start command
    docker run -d --name splunk --platform linux/amd64 \
      -p 8000:8000 -p 8088:8088 -p 8089:8089 -p 9997:9997 \
      -e SPLUNK_START_ARGS=--accept-license \
      -e SPLUNK_GENERAL_TERMS=--accept-sgt-current-at-splunk-com \
      -e SPLUNK_PASSWORD='<your-password>' \
      -v splunk-data:/opt/splunk/var \
      splunk/splunk:latest

## Data onboarding
Dataset: "Trailhead Outfitters", a made-up online shop, 1 to 7 December 2026 (in `data/shop_lab_data`).

| File | Host | Sourcetype | Index |
|---|---|---|---|
| web01_access.log to web04_access.log | web01 to web04 | access_combined | shop |
| orders.log | shopapp01 | shop:orders (custom) | shop |
| http_status.csv, products.csv | n/a | lookup tables | n/a |

The user time zone is set to Eastern, because the container runs on UTC.

## Verification
`index=shop | stats count by host sourcetype` returned 6,568 events, matching the expected counts exactly.

![Data loaded](data-loaded.png)
