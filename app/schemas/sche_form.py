from pydantic import BaseModel
from typing import Optional, Dict, Any
from datetime import datetime


class FormBase(BaseModel):
    """Schema cơ bản cho Form"""
    name: str
    manage: str
    description: Optional[str] = None
    infor: Dict[str, Any]
    status: Optional[str] = "active"


class FormCreateRequest(FormBase):
    """Schema để tạo Form mới"""
    created_by: str
    updated_by: Optional[str] = None


class FormUpdateRequest(BaseModel):
    """Schema để cập nhật Form"""
    name: Optional[str] = None
    manage: Optional[str] = None
    description: Optional[str] = None
    infor: Optional[Dict[str, Any]] = None
    status: Optional[str] = None
    updated_by: Optional[str] = None


class FormResponse(BaseModel):
    """Schema response cho Form"""
    id: int
    name: str
    manage: str
    description: Optional[str] = None
    created_at: float
    updated_at: float
    created_by: str
    updated_by: Optional[str] = None
    infor: Dict[str, Any]
    status: Optional[str] = None

    class Config:
        from_attributes = True


class FormStudentCreateRequest(BaseModel):
    """Schema để submit form student"""
    form_id: int
    infor: Dict[str, Any]  # Thông tin người dùng điền vào form (dạng JSON)
    status: Optional[str] = "pending"


class FormStudentResponse(BaseModel):
    """Schema response cho FormStudent"""
    id: int
    form_id: int
    infor: Dict[str, Any]
    created_at: float
    updated_at: float
    status: Optional[str] = None

    class Config:
        from_attributes = True
