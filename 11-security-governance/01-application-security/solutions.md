# 01 - AppSec — Solutions

1. Cloud instance metadata services expose temporary IAM credentials at `169.254.169.254`.
2. URL encoding (`%2e%2e`), symlinks, or backslashes can bypass naive substring checks; canonicalize with `.resolve()`.
