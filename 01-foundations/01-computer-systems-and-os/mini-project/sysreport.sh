#!/usr/bin/env bash
# Prints a one-page system report. Usage: bash sysreport.sh [output_file]
set -euo pipefail

section() { printf '\n== %s ==\n' "$1"; }

report() {
  echo "System report generated: $(date '+%Y-%m-%d %H:%M:%S %Z')"

  section "Host"
  echo "Hostname : $(hostname)"
  echo "User     : $(whoami)"
  echo "Kernel   : $(uname -sr)"
  if [[ -r /etc/os-release ]]; then
    # shellcheck disable=SC1091
    . /etc/os-release
    echo "Distro   : ${PRETTY_NAME:-unknown}"
  fi
  echo "Uptime   : $(uptime -p 2>/dev/null || uptime)"

  section "CPU"
  echo "Cores    : $(nproc)"
  grep -m1 'model name' /proc/cpuinfo 2>/dev/null | sed 's/^model name[[:space:]]*:/Model    :/' || true
  echo "Load avg : $(cut -d' ' -f1-3 /proc/loadavg 2>/dev/null || echo n/a)"

  section "Memory"
  free -h

  section "Disk (/)"
  df -h / | awk 'NR==1 || NR==2'

  section "Largest directories in HOME (top 5)"
  du -sh "$HOME"/* 2>/dev/null | sort -rh | head -5 || true

  section "Top 5 processes by memory"
  ps -eo pid,user,%mem,%cpu,comm --sort=-%mem | head -6

  section "GPU"
  if command -v nvidia-smi >/dev/null 2>&1; then
    nvidia-smi --query-gpu=name,memory.used,memory.total,utilization.gpu --format=csv,noheader
  else
    echo "No NVIDIA GPU tooling found"
  fi

  section "Selected environment"
  echo "SHELL=$SHELL"
  echo "PATH entries: $(echo "$PATH" | tr ':' '\n' | wc -l)"
  which python3 git 2>/dev/null || true
}

if [[ $# -ge 1 ]]; then
  report | tee "$1"
  echo "Saved to $1"
else
  report
fi
