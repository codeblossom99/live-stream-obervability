import os
import time

import requests
import yaml
from prometheus_client import Gauge, start_http_server


STREAMS_CONFIG = os.getenv("STREAMS_CONFIG", "/app/config/streams.yaml")
PORT = int(os.getenv("METRICS_PORT", "9100"))

stream_up = Gauge(
    "stream_up",
    "Whether the stream endpoint is reachable.",
    ["id", "name", "quality", "url"],
)

stream_probe_duration_seconds = Gauge(
    "stream_probe_duration_seconds",
    "Stream probe duration in seconds.",
    ["id", "name", "quality", "url"],
)


def load_streams():
    with open(STREAMS_CONFIG, "r", encoding="utf-8") as file:
        data = yaml.safe_load(file)

    return data["streams"], data.get("defaults", {})


def probe_stream(stream, timeout):
    labels = {
        "id": stream["id"],
        "name": stream["name"],
        "quality": stream["quality"],
        "url": stream["url"],
    }

    started_at = time.monotonic()

    try:
        response = requests.get(stream["url"], stream=True, timeout=timeout)
        stream_up.labels(**labels).set(1 if response.status_code < 500 else 0)
        response.close()
    except requests.RequestException:
        stream_up.labels(**labels).set(0)
    finally:
        stream_probe_duration_seconds.labels(**labels).set(time.monotonic() - started_at)


def parse_seconds(value, default):
    if value is None:
        return default
    if isinstance(value, int):
        return value
    if value.endswith("s"):
        return int(value[:-1])
    return int(value)


def main():
    streams, defaults = load_streams()
    interval = parse_seconds(defaults.get("check_interval"), 10)
    timeout = parse_seconds(defaults.get("timeout"), 5)

    start_http_server(PORT)
    print(f"stream observer metrics listening on :{PORT}")

    while True:
        for stream in streams:
            probe_stream(stream, timeout)
        time.sleep(interval)


if __name__ == "__main__":
    main()