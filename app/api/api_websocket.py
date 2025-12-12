# app/api/api_websocket.py
from fastapi import APIRouter, WebSocket, WebSocketDisconnect, HTTPException, status
import logging
from app.services.websocket_manager import connection_manager
from app.services.srv_getinfo import get_info
from app.schemas.sche_websocket import CCCDData, DeviceRegistration

router = APIRouter()
logger = logging.getLogger(__name__)


# WebSocket endpoint
@router.websocket("/ws/{kiosk_id}")
async def websocket_endpoint(websocket: WebSocket, kiosk_id: str):
    """WebSocket endpoint cho kiosk"""
    try:
        await websocket.accept()
        connection_manager.update_connection(websocket, kiosk_id)
        
        # Thông báo kết nối thành công
        await websocket.send_json({
            "success": True,
            "event": "connection",
            "message": f"Kết nối thành công với kiosk {kiosk_id}"
        })
        
        while True:
            try:
                # Nhận message từ client
                await websocket.receive_text()
                # Xử lý các message nếu cần
                    
            except WebSocketDisconnect:
                # Xử lý khi client ngắt kết nối
                logger.info("WebSocket disconnected")
                connection_manager.disconnect(websocket)
                break
                
    except Exception as e:
        # Xử lý các lỗi khác
        logger.error(f"WebSocket error: {e}")
        connection_manager.disconnect(websocket)


# API đăng ký thiết bị
@router.post("/register-device")
async def register_device(request: DeviceRegistration):
    """Đăng ký thiết bị với kiosk qua API POST"""
    try:
        # Đăng ký thiết bị vào connection manager
        connection_manager.register_device(request.kiosk_id, request.device_id)
        
        logger.info(f"Đã đăng ký thiết bị {request.device_id} với kiosk {request.kiosk_id}")
        
        return {
            "success": True,
            "message": f"Đã đăng ký thiết bị {request.device_id} với kiosk {request.kiosk_id}"
        }
    except Exception as e:
        logger.error(f"Lỗi khi đăng ký thiết bị: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )


# API nhận dữ liệu CCCD
@router.post("/face-recognition/IdReader")
async def cccd_reader(cccd_data: CCCDData):
    """API endpoint để nhận dữ liệu từ máy quét CCCD và gửi qua WebSocket"""
    try:
        device_id = cccd_data.device_id
        identity_code = cccd_data.identity_code
        logger.info(f"Received CCCD data from device: {device_id}")
        
        if not device_id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Missing device_id"
            )
        if not identity_code:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Missing identity_code"
            )
        
        # Tìm kiosk được ánh xạ với device_id này
        kiosk_id = connection_manager.get_kiosk_for_device(device_id)
        
        if not kiosk_id:
            logger.warning(f"No kiosk mapped for device: {device_id}")
            return {
                "success": False,
                "message": "Không tìm thấy kiosk được ánh xạ với thiết bị này"
            }
        # Lấy thông tin bổ sung theo mã CCCD (mssv)
        try:
            mssv = get_info(identity_code)
        except Exception as info_err:
            logger.error(f"Error get_info for identity_code {identity_code}: {info_err}")
            mssv = None
        
        # Gửi dữ liệu CCCD đến kiosk tương ứng qua WebSocket
        await connection_manager.send_json({
            "success": True,
            "event": "cccd",
            "payload": {
                "Identity Code": identity_code,
                "Name": cccd_data.name,
                "DOB": cccd_data.dob,
                "Gender": cccd_data.gender,
                "device_id": device_id,
                "mssv": mssv
            }
        }, kiosk_id)
        
        return {
            "success": True,
            "message": f"Đã gửi dữ liệu thành công tới kiosk {kiosk_id}"
        }
        
    except HTTPException:
        # Giữ nguyên HTTPException đã raise trước đó
        raise
    except Exception as err:
        logger.error(f"Error processing CCCD data: {err}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(err)
        )

