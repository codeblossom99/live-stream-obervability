# live-stream-obervability

Live stream observability playground.

## Stream inventory

The monitored FLV endpoints live in `streams.yaml`. Keep stream targets there and
let `docker-compose.yml` mount the file into the observer service.

Current inventory:

- Speed Roulette: HD, HI, ME, LO
- VIP Roulette: HD, HI, ME, LO
- Sic-Bo: HD, HI, ME, LO
