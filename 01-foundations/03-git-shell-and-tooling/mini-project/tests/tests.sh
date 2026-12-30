#!/usr/bin/env bash
# Minimal test runner: asserts analyse.sh output against the known fixture.
set -uo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")/.."

pass=0 fail=0
out="$(bash analyse.sh -n 3 tests/fixture.log)"

assert_contains() {  # description, expected substring
  if grep -qF -- "$2" <<< "$out"; then
    echo "ok   - $1"; pass=$((pass + 1))
  else
    echo "FAIL - $1 (expected: $2)"; fail=$((fail + 1))
  fi
}

assert_contains "total requests"  "Total requests : 6"
assert_contains "unique IPs"      "Unique IPs     : 3"
assert_contains "bytes"           "Bytes served   : 3296"
assert_contains "5xx errors"      "Server errors  : 1 (5xx)"
assert_contains "5xx rate"        "5xx error rate : 16.67%"
assert_contains "top ip"          "3  1.1.1.1"
assert_contains "top path"        "3  /api/items"
assert_contains "status 200"      "200        3   50.0%"
assert_contains "error path"      "1  /api/items"

# stdin mode and error handling
cat tests/fixture.log | bash analyse.sh - >/dev/null && { echo "ok   - stdin mode"; pass=$((pass + 1)); } || { echo "FAIL - stdin mode"; fail=$((fail + 1)); }
bash analyse.sh /nonexistent >/dev/null 2>&1; rc=$?
if [[ $rc -eq 1 ]]; then echo "ok   - missing file exits 1"; pass=$((pass + 1)); else echo "FAIL - missing file exit=$rc"; fail=$((fail + 1)); fi
bash analyse.sh >/dev/null 2>&1; rc=$?
if [[ $rc -eq 2 ]]; then echo "ok   - usage error exits 2"; pass=$((pass + 1)); else echo "FAIL - usage exit=$rc"; fail=$((fail + 1)); fi

echo "passed=$pass failed=$fail"
[[ $fail -eq 0 ]]
