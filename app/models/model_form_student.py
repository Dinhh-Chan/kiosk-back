from sqlalchemy import Column, String, Boolean, Float, Integer, ForeignKey
from sqlalchemy.dialects.postgresql import ARRAY, JSONB

from app.models.model_base import BareBaseModel

class FormStudent(BareBaseModel):
    __tablename__ = "form_students"

    id = Column(Integer, primary_key=True, autoincrement=True)
    form_id = Column(Integer, ForeignKey("forms.id"))
    infor = Column(JSONB)   
    created_at = Column(Float)
    updated_at = Column(Float)
    status = Column(String, default="pending")