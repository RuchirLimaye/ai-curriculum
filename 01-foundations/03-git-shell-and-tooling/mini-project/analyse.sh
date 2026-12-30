#!/usr/bin/env bash
# Analyse an access log produced by gen_log.sh (or nginx with request_time appended).
# Usage: bash analyse.sh [-n TOP] [-s MIN_STATUS] FILE   (FILE may be - for stdin)
set -euo pipefail
export LC_ALL=C

TOP=5
usage() {
  cat >&2 <<'EOF'
Usage: analyse.sh [-n TOP] FILE
  -n TOP   rows in each "top" table (default 5)
  FILE     access log path, or - for stdin
EOF
}

while getopts ":n:h" opt; do
  case "$opt" in
    n) TOP="$OPTARG" ;;
    h) usage; exit 0 ;;
    :) echo "option -$OPTARG needs a value" >&2; usage; exit 2 ;;
    \?) echo "unknown option -$OPTARG" >&2; usage; exit 2 ;;
  esac
done
shift $((OPTIND - 1))

[[ "$TOP" =~ ^[0-9]+$ ]] || { echo "-n must be an integer" >&2; exit 2; }
[[ $# -eq 1 ]] || { usage; exit 2; }

src="$1"
if [[ "$src" == "-" ]]; then
  tmp="$(mktemp)"
  trap 'rm -f "$tmp"' EXIT
  cat > "$tmp"
  src="$tmp"
fi
[[ -r "$src" ]] || { echo "cannot read: $src" >&2; exit 1; }
[[ -s "$src" ]] || { echo "empty log: $src" >&2; exit 1; }

heading() { printf '\n== %s ==\n' "$1"; }

# Fields (split on spaces): $1 ip, $4 [date:time, $6 "METHOD, $7 path, $9 status, $10 bytes, $NF request time.

summary() {
  heading "Summary"
  awk '
    { n++; bytes += $10; ip[$1] = 1
      if ($9 >= 500) e5++; else if ($9 >= 400) e4++ }
    END {
      printf "Total requests : %d\n", n
      printf "Unique IPs     : %d\n", length(ip)
      printf "Bytes served   : %d\n", bytes
      printf "Client errors  : %d (4xx)\n", e4
      printf "Server errors  : %d (5xx)\n", e5
      printf "5xx error rate : %.2f%%\n", (e5 / n) * 100
    }' "$src"
}

status_table() {
  heading "Status codes"
  awk '{c[$9]++; n++} END {for (s in c) printf "%s %d %.1f\n", s, c[s], c[s] * 100 / n}' "$src" \
    | sort -k1,1n \
    | awk '{printf "  %-4s %7d  %5.1f%%\n", $1, $2, $3}'
}

top_ips() {
  heading "Top $TOP client IPs"
  awk '{print $1}' "$src" | sort | uniq -c | sort -k1,1nr -k2 | awk -v t="$TOP" 'NR <= t {printf "  %7d  %s\n", $1, $2}'
}

top_paths() {
  heading "Top $TOP paths"
  awk '{print $7}' "$src" | sort | uniq -c | sort -k1,1nr -k2 | awk -v t="$TOP" 'NR <= t {printf "  %7d  %s\n", $1, $2}'
}

slowest() {
  heading "Slowest $TOP paths (average seconds)"
  awk '{s[$7] += $NF; c[$7]++} END {for (p in s) printf "%.3f %d %s\n", s[p] / c[p], c[p], p}' "$src" \
    | sort -k1,1nr -k3 \
    | awk -v t="$TOP" 'NR <= t {printf "  %7.3f s  (%d reqs)  %s\n", $1, $2, $3}'
}

latency() {
  heading "Latency percentiles"
  awk '{print $NF}' "$src" | sort -n | awk '
    { a[NR] = $1 }
    END {
      p50 = a[int(NR * 0.50) > 0 ? int(NR * 0.50) : 1]
      p95 = a[int(NR * 0.95) > 0 ? int(NR * 0.95) : 1]
      p99 = a[int(NR * 0.99) > 0 ? int(NR * 0.99) : 1]
      printf "  p50 %.3f s   p95 %.3f s   p99 %.3f s   max %.3f s\n", p50, p95, p99, a[NR]
    }'
}

hourly() {
  heading "Requests per hour"
  awk '{split($4, t, ":"); h[t[2]]++; if (h[t[2]] > m) m = h[t[2]]}
       END {for (k in h) printf "%s %d %d\n", k, h[k], m}' "$src" \
    | sort -k1,1n \
    | awk '{bar = int($2 * 40 / $3); s = ""; for (i = 0; i < bar; i++) s = s "#"; printf "  %s:00  %6d  %s\n", $1, $2, s}'
}

errors_by_path() {
  heading "5xx errors by path"
  awk '$9 >= 500 {print $7}' "$src" | sort | uniq -c | sort -k1,1nr -k2 \
    | awk -v t="$TOP" 'NR <= t {printf "  %7d  %s\n", $1, $2} END {if (NR == 0) print "  none"}'
}

summary
status_table
top_ips
top_paths
slowest
latency
hourly
errors_by_path
