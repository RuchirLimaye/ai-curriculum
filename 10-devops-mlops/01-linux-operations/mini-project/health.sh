#!/usr/bin/env bash
# Machine health check with thresholds and exit codes.
# Usage: bash health.sh [--disk 80] [--mem 90] [--load 1.5] [--ports 22,8000] [--quiet]
# Exit code: 0 all OK, 1 at least one WARN, 2 at least one FAIL
set -uo pipefail

DISK_WARN=80
MEM_WARN=90
LOAD_WARN=1.5
PORTS=""
QUIET=0
STATUS=0

while [[ $# -gt 0 ]]; do
  case "$1" in
    --disk)  DISK_WARN="${2:?}"; shift ;;
    --mem)   MEM_WARN="${2:?}"; shift ;;
    --load)  LOAD_WARN="${2:?}"; shift ;;
    --ports) PORTS="${2:?}"; shift ;;
    --quiet) QUIET=1 ;;
    -h|--help) sed -n '2,4p' "$0"; exit 0 ;;
    *) echo "unknown option: $1" >&2; exit 2 ;;
  esac
  shift
done

emit() {  # level message
  local level="$1" msg="$2"
  case "$level" in
    WARN) [[ $STATUS -lt 1 ]] && STATUS=1 ;;
    FAIL) STATUS=2 ;;
  esac
  if [[ "$QUIET" -eq 0 || "$level" != "OK" ]]; then
    printf '%-5s %s\n' "$level" "$msg"
  fi
}

check_disk() {
  local use
  use="$(df --output=pcent / | tail -n1 | tr -dc '0-9')"
  if   (( use >= 95 )); then emit FAIL "disk / at ${use}%"
  elif (( use >= DISK_WARN )); then emit WARN "disk / at ${use}% (limit ${DISK_WARN}%)"
  else emit OK "disk / at ${use}%"; fi
}

check_mem() {
  local total avail used_pct
  total="$(awk '/^MemTotal:/ {print $2}' /proc/meminfo)"
  avail="$(awk '/^MemAvailable:/ {print $2}' /proc/meminfo)"
  used_pct=$(( 100 - (avail * 100 / total) ))
  if   (( used_pct >= 98 )); then emit FAIL "memory used ${used_pct}%"
  elif (( used_pct >= MEM_WARN )); then emit WARN "memory used ${used_pct}% (limit ${MEM_WARN}%)"
  else emit OK "memory used ${used_pct}%"; fi
}

check_load() {
  local load cores ratio
  load="$(cut -d' ' -f1 /proc/loadavg)"
  cores="$(nproc)"
  ratio="$(awk -v l="$load" -v c="$cores" 'BEGIN {printf "%.2f", l / c}')"
  if awk -v r="$ratio" -v t="$LOAD_WARN" 'BEGIN {exit !(r > t)}'; then
    emit WARN "load per core ${ratio} (limit ${LOAD_WARN})"
  else
    emit OK "load per core ${ratio}"
  fi
}

check_failed_units() {
  command -v systemctl >/dev/null 2>&1 || return 0
  local n
  n="$(systemctl --failed --no-legend 2>/dev/null | wc -l)"
  if (( n > 0 )); then emit WARN "${n} failed systemd unit(s)"; else emit OK "no failed systemd units"; fi
}

check_ports() {
  [[ -z "$PORTS" ]] && return 0
  local p
  IFS=',' read -ra list <<< "$PORTS"
  for p in "${list[@]}"; do
    if ss -ltn | awk 'NR>1 {print $4}' | grep -Eq "[:.]${p}$"; then
      emit OK "port ${p} is listening"
    else
      emit FAIL "port ${p} is NOT listening"
    fi
  done
}

check_gpu() {
  command -v nvidia-smi >/dev/null 2>&1 || return 0
  local temp
  temp="$(nvidia-smi --query-gpu=temperature.gpu --format=csv,noheader,nounits | head -n1)"
  if (( temp >= 85 )); then emit WARN "GPU temperature ${temp}C"; else emit OK "GPU temperature ${temp}C"; fi
}

check_disk
check_mem
check_load
check_failed_units
check_ports
check_gpu

exit "$STATUS"
