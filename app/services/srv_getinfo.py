import requests  
URL = "http://gw.aisoftech.vn/ptit/qldt/internal/kqht-hoc-ky/tong-hop/hoc-ky/20241/sinh-vien/"
import os 

def get_info(ma_sinh_vien: str):
    url = URL + ma_sinh_vien
    headers = {
        "x-api-key": os.getenv("API_KEY_SLINK")
    }
    response = requests.get(url, headers=headers)
    data = response.json()["data"]["sinhVien"]
    mssv = data["ma"]
    return mssv