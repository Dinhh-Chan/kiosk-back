from typing import List, Tuple, Optional, Dict, Any
from fastapi import HTTPException, status
from fastapi_sqlalchemy import db
from app.models.model_form import Form
from app.models.model_form_student import FormStudent
from app.services.srv_base import BaseService
from app.schemas.sche_base import PaginationParams, SortParams
from app.schemas.sche_response import MetadataResponse
from app.utils.paging import paginate


class FormService(BaseService[Form]):
    def __init__(self):
        super().__init__(Form)

    def get_by_manage(self, manage: str) -> List[Form]:
        """Lấy danh sách form theo loại (manage)"""
        forms = db.session.query(Form).filter(
            Form.manage == manage,
            Form.status == "active"
        ).all()
        return forms

    def get_by_status(self, status: str) -> List[Form]:
        """Lấy danh sách form theo status"""
        forms = db.session.query(Form).filter(Form.status == status).all()
        return forms

    def get_active_forms(
        self,
        pagination_params: Optional[PaginationParams] = PaginationParams(),
        sort_params: Optional[SortParams] = SortParams(),
    ) -> Tuple[List[Form], MetadataResponse]:
        """Lấy danh sách form đang active"""
        query = db.session.query(Form).filter(Form.status == "active")
        return paginate(
            model=Form,
            query=query,
            pagination_params=pagination_params,
            sort_params=sort_params,
        )

    def get_forms_by_filter(
        self,
        manage: Optional[str] = None,
        status_filter: Optional[str] = None,
        pagination_params: Optional[PaginationParams] = PaginationParams(),
        sort_params: Optional[SortParams] = SortParams(),
    ) -> Tuple[List[Form], MetadataResponse]:
        """Lấy danh sách form với filter"""
        try:
            query = db.session.query(Form)
            
            if manage:
                query = query.filter(Form.manage == manage)
            if status_filter:
                query = query.filter(Form.status == status_filter)
            
            return paginate(
                model=Form,
                query=query,
                    pagination_params=pagination_params,
                    sort_params=sort_params,
                )
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=str(e)
            )
  
class FormStudentService(BaseService[FormStudent]):
    def __init__(self):
        super().__init__(FormStudent)

    def get_by_form_id(
        self,
        form_id: int,
        pagination_params: Optional[PaginationParams] = PaginationParams(),
        sort_params: Optional[SortParams] = SortParams(),
    ) -> Tuple[List[FormStudent], MetadataResponse]:
        """Lấy danh sách form student theo form_id"""
        # Kiểm tra form có tồn tại không
        form = db.session.query(Form).get(form_id)
        if form is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Form không tồn tại"
            )
        
        query = db.session.query(FormStudent).filter(FormStudent.form_id == form_id)
        return paginate(
            model=FormStudent,
            query=query,
            pagination_params=pagination_params,
            sort_params=sort_params,
        )

    def get_by_status(
        self,
        status: str,
        pagination_params: Optional[PaginationParams] = PaginationParams(),
        sort_params: Optional[SortParams] = SortParams(),
    ) -> Tuple[List[FormStudent], MetadataResponse]:
        """Lấy danh sách form student theo status"""
        query = db.session.query(FormStudent).filter(FormStudent.status == status)
        return paginate(
            model=FormStudent,
            query=query,
            pagination_params=pagination_params,
            sort_params=sort_params,
        )

    def submit_form(self, form_id: int, infor: Dict[str, Any], status: str = "pending") -> FormStudent:
        """Submit form student - người dùng điền form và gửi"""
        # Kiểm tra form có tồn tại không
        form = db.session.query(Form).get(form_id)
        if form is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Form không tồn tại"
            )
        
        if form.status != "active":
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Form không còn active, không thể submit"
            )
        
        # Tạo form student mới
        form_student_data = {
            "form_id": form_id,
            "infor": infor,
            "status": status
        }
        
        return self.create(form_student_data)

