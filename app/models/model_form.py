from sqlalchemy import Column, String, Boolean, Float, Integer
from sqlalchemy.dialects.postgresql import ARRAY, JSONB

from app.models.model_base import BareBaseModel

class Form(BareBaseModel):
    __tablename__ = "forms"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String)
    manage = Column(String)
    description = Column(String)
    created_at = Column(Float)
    updated_at = Column(Float)
    created_by = Column(String)
    updated_by = Column(String)
    infor = Column(JSONB)
    status = Column(String, default="active")   