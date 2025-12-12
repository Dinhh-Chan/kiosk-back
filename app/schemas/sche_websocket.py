from pydantic import BaseModel


class CCCDData(BaseModel):
    """Schema cho dữ liệu CCCD từ máy quét"""
    device_id: str | None = None
    identity_code: str | None = None
    name: str | None = None
    dob: str | None = ""
    gender: str | None = ""


class DeviceRegistration(BaseModel):
    """Schema cho đăng ký thiết bị"""
    device_id: str
    kiosk_id: str

