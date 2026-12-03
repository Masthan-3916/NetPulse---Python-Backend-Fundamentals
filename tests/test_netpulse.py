import asyncio

import pytest

from app.exceptions import DeviceAlreadyExistsError, DeviceNotFoundError
from app.models import DeviceCreate, DeviceStatus, DeviceStatusUpdate
from app.repositories.in_memory import InMemoryDeviceRepository
from app.services.device_service import DeviceService
from app.services.probe import simulate_device_probe


def make_service() -> DeviceService:
    return DeviceService(InMemoryDeviceRepository())


def device_payload(device_id: str = "RTR-101", device_type: str = "router") -> DeviceCreate:
    return DeviceCreate(
        device_id=device_id,
        name="Test Device",
        device_type=device_type,
        ip_address="192.168.10.1",
        status=DeviceStatus.ONLINE,
    )


def test_empty_summary():
    summary = make_service().get_device_summary()
    assert summary.total_devices == 0
    assert summary.online_count == 0
    assert summary.offline_count == 0
    assert summary.device_types == []


def test_populated_summary_uses_unique_sorted_types():
    service = make_service()
    service.add_device(device_payload("RTR-101", "router"))
    service.add_device(device_payload("SW-102", "switch"))
    service.add_device(device_payload("RTR-103", "router"))
    service.update_device_status("RTR-101", DeviceStatusUpdate(status=DeviceStatus.OFFLINE))

    summary = service.get_device_summary()
    assert summary.total_devices == 3
    assert summary.online_count == 2
    assert summary.offline_count == 1
    assert summary.device_types == ["router", "switch"]


def test_duplicate_device_exception():
    service = make_service()
    service.add_device(device_payload())
    with pytest.raises(DeviceAlreadyExistsError):
        service.add_device(device_payload())


def test_missing_device_exception():
    service = make_service()
    with pytest.raises(DeviceNotFoundError):
        service.get_device("UNKNOWN")


def test_repeated_offline_update_creates_one_alert():
    service = make_service()
    service.add_device(device_payload())
    service.update_device_status("RTR-101", DeviceStatusUpdate(status=DeviceStatus.OFFLINE))
    service.update_device_status("RTR-101", DeviceStatusUpdate(status=DeviceStatus.OFFLINE))
    assert len(service.list_alerts()) == 1


def test_simulated_probe():
    result = asyncio.run(simulate_device_probe("RTR-101"))
    assert result == {"device_id": "RTR-101", "reachable": True, "simulated": True}
