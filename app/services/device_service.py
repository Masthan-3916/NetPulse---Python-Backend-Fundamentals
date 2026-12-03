from app.exceptions import DeviceAlreadyExistsError, DeviceNotFoundError
from app.models import Alert, Device, DeviceCreate, DeviceStatus, DeviceStatusUpdate, DeviceSummary
from app.repositories.contracts import DeviceRepository


class DeviceService:
    def __init__(self, repository: DeviceRepository) -> None:
        self.repository = repository

    def add_device(self, payload: DeviceCreate) -> Device:
        if self.repository.get_device(payload.device_id) is not None:
            raise DeviceAlreadyExistsError(payload.device_id)
        device = Device(**payload.model_dump())
        return self.repository.add_device(device)

    def get_device(self, device_id: str) -> Device:
        device = self.repository.get_device(device_id)
        if device is None:
            raise DeviceNotFoundError(device_id)
        return device

    def list_devices(self) -> list[Device]:
        return self.repository.list_devices()

    def update_device_status(self, device_id: str, payload: DeviceStatusUpdate) -> Device:
        previous = self.repository.get_device(device_id)
        if previous is None:
            raise DeviceNotFoundError(device_id)

        updated = self.repository.update_device_status(device_id, payload.status.value)
        if updated is None:
            raise DeviceNotFoundError(device_id)

        if previous.status == DeviceStatus.ONLINE and updated.status == DeviceStatus.OFFLINE:
            alert = Alert(
                device_id=device_id,
                message=f"Device {device_id} changed from online to offline",
            )
            existing_alert = any(
                item.device_id == device_id
                and item.message == alert.message
                for item in self.repository.list_alerts()
            )
            if not existing_alert:
                self.repository.add_alert(alert)
        return updated

    def list_alerts(self) -> list[Alert]:
        return self.repository.list_alerts()

    def get_device_summary(self) -> DeviceSummary:
        devices = self.repository.list_devices()
        online_count = sum(device.status == DeviceStatus.ONLINE for device in devices)
        offline_count = sum(device.status == DeviceStatus.OFFLINE for device in devices)
        device_types = sorted({device.device_type for device in devices})
        return DeviceSummary(
            total_devices=len(devices),
            online_count=online_count,
            offline_count=offline_count,
            device_types=device_types,
        )
