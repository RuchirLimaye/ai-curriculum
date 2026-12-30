# 01 - ML Fundamentals — Solutions

## Part A
1. Repeatedly selecting models based on test-set scores leaks test information into model selection, turning the test set into an optimistic validation set.
2. Including `cancellation_email_sent_at` or `refund_amount` as an input feature when predicting churn before cancellation.

## Part B
1. Sequential slicing fails on sorted-by-label data (one split gets all 0s) unless shuffled first; however, for **time-series** data, chronological sequential splitting is *required* to prevent future leakage.
