# app/services/websocket_manager.py
from fastapi import WebSocket
from typing import Dict, Any
import logging

logger = logging.getLogger(__name__)

class ConnectionManager:
    def __init__(self):
        # Kết nối WebSocket theo kiosk_id
        self.active_connections: Dict[str, WebSocket] = {}
        
        # Ánh xạ device_id -> kiosk_id
        self.device_to_kiosk: Dict[str, str] = {}
    
    def update_connection(self, websocket: WebSocket, kiosk_id: str):
        """Cập nhật kết nối WebSocket với kiosk_id"""
        self.active_connections[kiosk_id] = websocket
        logger.info(f"Updated connection for kiosk_id: {kiosk_id}")
    
    def register_device(self, kiosk_id: str, device_id: str):
        """Đăng ký device_id với kiosk_id"""
        self.device_to_kiosk[device_id] = kiosk_id
        logger.info(f"Registered device {device_id} with kiosk {kiosk_id}")
    
    def get_kiosk_for_device(self, device_id: str) -> str:
        """Lấy kiosk_id cho device_id"""
        return self.device_to_kiosk.get(device_id)
    
    async def send_json(self, data: Any, kiosk_id: str):
        """Gửi dữ liệu đến kiosk_id cụ thể"""
        if kiosk_id in self.active_connections:
            websocket = self.active_connections[kiosk_id]
            await websocket.send_json(data)
            logger.debug(f"Sent data to kiosk {kiosk_id}")
        else:
            logger.warning(f"No active connection for kiosk {kiosk_id}")
    
    def disconnect(self, websocket: WebSocket):
        """Ngắt kết nối WebSocket"""
        # Tìm kiosk_id có websocket này
        kiosk_to_remove = None
        for kiosk_id, ws in self.active_connections.items():
            if ws == websocket:
                kiosk_to_remove = kiosk_id
                break
        
        if kiosk_to_remove:
            del self.active_connections[kiosk_to_remove]
            logger.info(f"Disconnected kiosk {kiosk_to_remove}")
            
            # Xóa các ánh xạ device -> kiosk
            for device_id, k_id in list(self.device_to_kiosk.items()):
                if k_id == kiosk_to_remove:
                    del self.device_to_kiosk[device_id]
                    logger.info(f"Unregistered device {device_id}")

# Tạo single instance
connection_manager = ConnectionManager()

