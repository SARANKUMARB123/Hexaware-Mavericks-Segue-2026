# Test strategy

## Assumptions
No original implementation or discount policy was supplied. This demonstration reconstructs the defect: coupon and loyalty percentages are added, capped at 30%, and incorrectly applied twice when both are present. Correct behavior is to apply the capped combined percentage once. Amounts are nonnegative, individual percentages are 0–100, and an order ID may be discounted once per process. This shared state is illustrative, not production persistence.

## Red–green regression
For amount 1000, coupon 10%, loyalty 5%, expected price is 850. The defective code returns 700. The failing assertion proves the intended discrepancy, not an import or setup error. The fix removes the second application. The same test and the complete suite pass afterward.

## Boundary and exception tests
Test 29%, 30%, 31% individually and in combination; zero amount, no discounts, individual discounts, negative amounts, invalid percentages, non-finite amounts and duplicate orders. The autouse fixture clears the shared set before and after every test, preventing order-dependent failures and leaked state when tests reuse order IDs.

## Manual versus automated testing
Manual exploratory testing checks checkout usability, displayed prices, coupon messaging and unexpected workflows. Automated unit tests run on each commit to protect calculation rules, boundaries and exception paths. Integration tests should check checkout, database transactions and payment totals. Performance tests belong in a separate staging workflow after correctness is established: measure throughput and p95 latency under realistic concurrent checkout loads, and check duplicate-order protection under contention. This sample is not thread-safe and does not implement durable order tracking. No performance or integration tests were run.

Coverage shows executed statements and branches, not that all possible inputs, business policies, rounding rules or concurrency scenarios are correct. Malformed nonnumeric input is not normalized to ValueError in this demonstration.
