from datetime import datetime, timezone, timedelta
from unittest.mock import Mock, MagicMock, patch
import pytest
from booking_service import BookingDAO, PaymentGateway, BookingService, BookingError

NOW = datetime(2030, 1, 1, tzinfo=timezone.utc)
FUTURE = NOW + timedelta(days=1)

@pytest.fixture
def deps():
    dao = Mock(spec=BookingDAO)
    gateway = MagicMock(spec=PaymentGateway)
    dao.available_seats.return_value = 5
    dao.save.return_value = 'B001'
    gateway.charge.return_value = 'P001'
    return BookingService(dao, gateway), dao, gateway

@pytest.fixture(autouse=True)
def clock():
    with patch('booking_service.datetime') as mocked:
        mocked.now.return_value = NOW
        yield mocked

def test_success(deps, clock):
    service, dao, gateway = deps
    assert service.book('T1', 2, FUTURE) == 'B001'
    dao.available_seats.assert_called_once_with('T1')
    gateway.charge.assert_called_once_with(2000)
    dao.save.assert_called_once_with('T1', 2, 'P001')
    gateway.refund.assert_not_called()
    clock.now.assert_called_once_with(timezone.utc)

def test_payment_failure(deps):
    service, dao, gateway = deps
    gateway.charge.side_effect = RuntimeError('Declined')
    with pytest.raises(BookingError, match='Payment failed'):
        service.book('T1', 2, FUTURE)
    gateway.charge.assert_called_once_with(2000)
    dao.save.assert_not_called()
    gateway.refund.assert_not_called()

def test_database_failure(deps):
    service, dao, gateway = deps
    dao.save.side_effect = RuntimeError('Database offline')
    with pytest.raises(BookingError, match='payment refunded'):
        service.book('T1', 2, FUTURE)
    dao.save.assert_called_once_with('T1', 2, 'P001')
    gateway.refund.assert_called_once_with('P001')

def test_refund_failure(deps):
    service, dao, gateway = deps
    dao.save.side_effect = RuntimeError('Database offline')
    gateway.refund.side_effect = RuntimeError('Gateway offline')
    with pytest.raises(BookingError, match='manual review'):
        service.book('T1', 2, FUTURE)
    gateway.refund.assert_called_once_with('P001')

@pytest.mark.parametrize('available,requested,allowed', [(5,1,True),(5,5,True),(5,6,False),(0,1,False),(1,1,True)])
def test_seat_availability(deps, available, requested, allowed):
    service, dao, gateway = deps
    dao.available_seats.return_value = available
    if allowed:
        assert service.book('T1', requested, FUTURE) == 'B001'
        gateway.charge.assert_called_once_with(requested * 1000)
    else:
        with pytest.raises(BookingError, match='Insufficient seats'):
            service.book('T1', requested, FUTURE)
        gateway.charge.assert_not_called()
        dao.save.assert_not_called()
    dao.available_seats.assert_called_once_with('T1')

@pytest.mark.parametrize('seats', [0,-1,1.5,True,'2'])
def test_invalid_seats(deps, seats):
    service, dao, gateway = deps
    with pytest.raises(ValueError):
        service.book('T1', seats, FUTURE)
    dao.available_seats.assert_not_called()
    gateway.charge.assert_not_called()

@pytest.mark.parametrize('departure', [NOW, NOW-timedelta(seconds=1)])
def test_departure_not_future(deps, departure):
    service, dao, gateway = deps
    with pytest.raises(BookingError, match='future'):
        service.book('T1', 1, departure)
    dao.available_seats.assert_not_called()
    gateway.charge.assert_not_called()

def test_naive_departure(deps):
    service, dao, gateway = deps
    with pytest.raises(ValueError, match='timezone-aware'):
        service.book('T1', 1, FUTURE.replace(tzinfo=None))
    dao.available_seats.assert_not_called()
    gateway.charge.assert_not_called()
