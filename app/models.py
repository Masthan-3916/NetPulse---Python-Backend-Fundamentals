from enum import Enum

from pydantic import BaseModel, Field


class DeviceStatus(str, Enum):
    ONLINE = "online"
    OFFLINE = "offline"


class DeviceCreate(BaseModel):
    device_id: str = Field(min_length=1)
    name: str = Field(min_length=1)
    device_type: str = Field(min_length=1)
    ip_address: str = Field(min_length=1)
    status: DeviceStatus


class Device(BaseModel):
    device_id: str
    name: str
    device_type: str
    ip_address: str
    status: DeviceStatus


class DeviceStatusUpdate(BaseModel):
    status: DeviceStatus


class Alert(BaseModel):
    device_id: str
    message: str


class DeviceSummary(BaseModel):
    total_devices: int
    online_count: int
    offline_count: int
    device_types: list[str]


class ProbeResult(BaseModel):
    device_id: str
    reachable: bool
    simulated: bool
