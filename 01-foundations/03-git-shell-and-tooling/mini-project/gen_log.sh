#!/usr/bin/env bash
# Generates a synthetic nginx-style access log (deterministic for a given seed).
# Usage: bash gen_log.sh [lines=5000] [seed=42] > access.log
# Format: IP - - [dd/Mon/yyyy:HH:MM:SS +0000] "METHOD /path HTTP/1.1" STATUS BYTES "-" "agent" REQUEST_TIME
set -euo pipefail

n="${1:-5000}"
seed="${2:-42}"

if ! [[ "$n" =~ ^[0-9]+$ && "$seed" =~ ^[0-9]+$ ]]; then
  echo "usage: ${0##*/} [lines] [seed]  (both must be integers)" >&2
  exit 2
fi

awk -v n="$n" -v seed="$seed" '
BEGIN {
  srand(seed)
  pi = atan2(0, -1)
  nip = split("10.0.0.1 10.0.0.2 10.0.0.3 10.0.0.4 10.0.0.5 10.0.0.6 192.168.1.10 192.168.1.11 172.16.0.5 172.16.0.6 203.0.113.7 203.0.113.9", ips, " ")
  nag = split("curl/8.0 Mozilla/5.0 python-requests/2.31 Googlebot/2.1", agents, " ")

  # path|method|weight|base_seconds
  np = split("/index.html|GET|30|0.02 /api/items|GET|25|0.12 /api/items/42|GET|10|0.10 /api/login|POST|8|0.30 /api/search|GET|12|0.45 /static/app.js|GET|10|0.01 /images/logo.png|GET|8|0.01 /admin|GET|2|0.20 /missing-page|GET|2|0.01 /api/report|GET|3|1.20", spec, " ")
  total = 0
  for (i = 1; i <= np; i++) {
    split(spec[i], f, "|")
    path[i] = f[1]; method[i] = f[2]; weight[i] = f[3]; base[i] = f[4]
    total += weight[i]
  }
  split("Jan", mon, " ")

  for (r = 1; r <= n; r++) {
    # pick a path by weight
    x = rand() * total; acc = 0
    for (i = 1; i <= np; i++) { acc += weight[i]; if (x <= acc) break }
    if (i > np) i = np

    # skew IPs so a few are very active
    ip = ips[int(rand() * rand() * nip) + 1]
    ag = agents[int(rand() * nag) + 1]

    s = rand()
    if      (s < 0.82)  status = 200
    else if (s < 0.88)  status = 304
    else if (s < 0.93)  status = 404
    else if (s < 0.96)  status = 401
    else if (s < 0.985) status = 500
    else                status = 503
    if (path[i] == "/missing-page") status = 404
    if (path[i] == "/admin" && status == 200) status = 403

    rt = base[i] * (0.5 + rand() * 1.5)
    if (status >= 500) rt *= 3

    bytes = int(200 + rand() * 5000)
    u = (r - 1) / n
    sec = int(86399 * (u + 0.8 * sin(2 * pi * u) / (2 * pi)))   # busiest around midday
    printf "%s - - [15/Jan/2025:%02d:%02d:%02d +0000] \"%s %s HTTP/1.1\" %d %d \"-\" \"%s\" %.3f\n", \
      ip, int(sec / 3600), int(sec / 60) % 60, sec % 60, method[i], path[i], status, bytes, ag, rt
  }
}'
