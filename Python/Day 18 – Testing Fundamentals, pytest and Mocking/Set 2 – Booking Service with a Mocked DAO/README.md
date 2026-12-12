# Travel Booking Service – Unit Testing

## Run
Open this folder in PyCharm or VS Code and run:

    python -m pip install -r requirements.txt
    python -m pytest -v
    python -m pytest --cov=booking_service --cov-branch --cov-report=term-missing --cov-report=html

Open htmlcov/index.html in a browser. coverage_output.txt contains the actual run on Python 3.13.5 (17 passed, 100% statement and branch coverage).

## Task mapping
1. BookingService receives BookingDAO and PaymentGateway via constructor injection. Protocols define their contracts; no database or gateway is needed.
2. Mock and MagicMock with specs, return_value and side_effect exercise success, payment failure, database failure and refund failure.
3. assert_called_once_with verifies arguments and call count; assert_not_called verifies that rejected bookings do not trigger unnecessary operations.
4. unittest.mock.patch replaces datetime in booking_service, with a fixed UTC clock supplied by an autouse fixture. Past and exact-current-time departures are rejected.
5. pytest.mark.parametrize covers available seats, exact capacity, excess demand, zero availability, invalid seat counts and departure boundaries.

## Assumptions and limitations
A seat costs 1000 currency units; only positive integer quantities and timezone-aware future departures are allowed. Payment precedes saving; a failed save triggers a refund, and a failed refund signals manual review. These are illustrative rules because no pricing or cancellation policy was supplied. DAO availability lookup failures propagate directly. The sample does not implement concurrent seat reservation, durable refund recovery, idempotency or real integrations. A real system needs atomic seat reservation and reconciliation for ambiguous payment/database outcomes. 100% coverage does not prove correctness for every input or real dependency behavior.
