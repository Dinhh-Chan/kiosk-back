from typing import Any, List, Optional, Dict
from fastapi import APIRouter, Depends, status, Query, HTTPException
from app.schemas.sche_base import PaginationParams, SortParams
from app.schemas.sche_form import (
    FormCreateRequest,
    FormUpdateRequest,
    FormResponse,
    FormStudentCreateRequest,
    FormStudentResponse,
)
from app.services.srv_form import FormService, FormStudentService

router = APIRouter(prefix="/forms")

form_service: FormService = FormService()
form_student_service: FormStudentService = FormStudentService()


# ========== FORM ENDPOINTS ==========

@router.get(
    "",
    response_model=Dict[str, Any],
    status_code=status.HTTP_200_OK,
)
def get_forms(
    manage: Optional[str] = Query(None, description="Lọc theo loại form (manage)"),
    status_filter: Optional[str] = Query(None, description="Lọc theo status", alias="status"),
    sort_params: SortParams = Depends(),
    pagination_params: PaginationParams = Depends(),
) -> Dict[str, Any]:
    """Lấy danh sách forms với filter"""
    try:
        data, metadata = form_service.get_forms_by_filter(
            manage=manage,
            status_filter=status_filter,
            pagination_params=pagination_params,
            sort_params=sort_params,
        )
        return {"data": data, "metadata": metadata}
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(e))


@router.get(
    "/active",
    response_model=Dict[str, Any],
    status_code=status.HTTP_200_OK,
)
def get_active_forms(
    sort_params: SortParams = Depends(),
    pagination_params: PaginationParams = Depends(),
) -> Dict[str, Any]:
    """Lấy danh sách forms đang active"""
    try:
        data, metadata = form_service.get_active_forms(
            pagination_params=pagination_params,
            sort_params=sort_params,
        )
        return {"data": data, "metadata": metadata}
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(e))


@router.get(
    "/by-manage/{manage}",
    response_model=List[FormResponse],
    status_code=status.HTTP_200_OK,
)
def get_forms_by_manage(manage: str) -> List[FormResponse]:
    """Lấy danh sách forms theo loại (manage)"""
    try:
        return form_service.get_by_manage(manage)
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(e))


@router.get(
    "/{form_id}",
    response_model=FormResponse,
    status_code=status.HTTP_200_OK,
)
def get_form_by_id(form_id: int) -> FormResponse:
    """Lấy chi tiết form theo ID"""
    try:
        return form_service.get_by_id(id=form_id)
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(e))


@router.post(
    "",
    response_model=FormResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_form(form_data: FormCreateRequest) -> FormResponse:
    """Tạo form mới"""
    try:
        from datetime import datetime
        form_dict = form_data.model_dump()
        form_dict["created_at"] = datetime.now().timestamp()
        form_dict["updated_at"] = datetime.now().timestamp()
        if not form_dict.get("updated_by"):
            form_dict["updated_by"] = form_dict.get("created_by")
        
        return form_service.create(data=form_dict)
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(e))


@router.put(
    "/{form_id}",
    response_model=FormResponse,
    status_code=status.HTTP_200_OK,
)
def update_form(form_id: int, form_data: FormUpdateRequest) -> FormResponse:
    """Cập nhật form"""
    try:
        from datetime import datetime
        form_dict = form_data.model_dump(exclude_unset=True)
        if form_dict.get("updated_by") or any(form_dict.values()):
            form_dict["updated_at"] = datetime.now().timestamp()
        
        return form_service.update_by_id(id=form_id, data=form_dict)
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(e))


@router.patch(
    "/{form_id}",
    response_model=FormResponse,
    status_code=status.HTTP_200_OK,
)
def partial_update_form(form_id: int, form_data: FormUpdateRequest) -> FormResponse:
    """Cập nhật một phần form"""
    try:
        from datetime import datetime
        form_dict = form_data.model_dump(exclude_unset=True)
        if form_dict.get("updated_by") or any(form_dict.values()):
            form_dict["updated_at"] = datetime.now().timestamp()
        
        return form_service.partial_update_by_id(id=form_id, data=form_dict)
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(e))


@router.delete(
    "/{form_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def delete_form(form_id: int) -> None:
    """Xóa form"""
    try:
        form_service.delete_by_id(id=form_id)
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(e))


# ========== FORM STUDENT ENDPOINTS ==========

@router.post(
    "/submit",
    response_model=FormStudentResponse,
    status_code=status.HTTP_201_CREATED,
)
def submit_form(form_student_data: FormStudentCreateRequest) -> FormStudentResponse:
    """Submit form - Người dùng điền form và gửi"""
    try:
        return form_student_service.submit_form(
            form_id=form_student_data.form_id,
            infor=form_student_data.infor,
            status=form_student_data.status or "pending"
        )
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(e))


@router.get(
    "/students",
    response_model=Dict[str, Any],
    status_code=status.HTTP_200_OK,
)
def get_form_students(
    form_id: Optional[int] = Query(None, description="Lọc theo form_id"),
    status_filter: Optional[str] = Query(None, description="Lọc theo status", alias="status"),
    sort_params: SortParams = Depends(),
    pagination_params: PaginationParams = Depends(),
) -> Dict[str, Any]:
    """Lấy danh sách form students"""
    try:
        if form_id:
            data, metadata = form_student_service.get_by_form_id(
                form_id=form_id,
                pagination_params=pagination_params,
                sort_params=sort_params,
            )
        elif status_filter:
            data, metadata = form_student_service.get_by_status(
                status=status_filter,
                pagination_params=pagination_params,
                sort_params=sort_params,
            )
        else:
            data, metadata = form_student_service.get_by_filter(
                pagination_params=pagination_params,
                sort_params=sort_params,
            )
        
        return {"data": data, "metadata": metadata}
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(e))


@router.get(
    "/students/{form_student_id}",
    response_model=FormStudentResponse,
    status_code=status.HTTP_200_OK,
)
def get_form_student_by_id(form_student_id: int) -> FormStudentResponse:
    """Lấy chi tiết form student theo ID"""
    try:
        return form_student_service.get_by_id(id=form_student_id)
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(e))


@router.patch(
    "/students/{form_student_id}/status",
    response_model=FormStudentResponse,
    status_code=status.HTTP_200_OK,
)
def update_form_student_status(
    form_student_id: int,
    status: str = Query(..., description="Status mới")
) -> FormStudentResponse:
    """Cập nhật status của form student"""
    try:
        from datetime import datetime
        return form_student_service.partial_update_by_id(
            id=form_student_id,
            data={"status": status, "updated_at": datetime.now().timestamp()}
        )
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(e))

