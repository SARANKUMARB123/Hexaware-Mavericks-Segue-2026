from datetime import datetime, timezone
from typing import Protocol

class BookingDAO(Protocol):
    def available_seats(self, trip_id: str) -> int: ...
    def save(self, trip_id: str, seats: int, payment_id: str) -> str: ...

class PaymentGateway(Protocol):
    def charge(self, amount: int) -> str: ...
    def refund(self, payment_id: str) -> None: ...

class BookingError(Exception):
    pass

class BookingService:
    def __init__(self, dao: BookingDAO, gateway: PaymentGateway):
        self.dao = dao
        self.gateway = gateway

    def book(self, trip_id: str, seats: int, departure: datetime) -> str:
        if type(seats) is not int or seats <= 0:
            raise ValueError('Seats must be a positive integer')
        if departure.tzinfo is None or departure.utcoffset() is None:
            raise ValueError('Departure must be timezone-aware')
        if departure <= datetime.now(timezone.utc):
            raise BookingError('Departure must be in the future')
        if seats > self.dao.available_seats(trip_id):
            raise BookingError('Insufficient seats')
        try:
            payment_id = self.gateway.charge(seats * 1000)
        except Exception as exc:
            raise BookingError('Payment failed') from exc
        try:
            return self.dao.save(trip_id, seats, payment_id)
        except Exception as exc:
            try:
                self.gateway.refund(payment_id)
            except Exception as refund_exc:
                raise BookingError('Database failed; refund failed; manual review required') from refund_exc
            raise BookingError('Database failed; payment refunded') from exc
