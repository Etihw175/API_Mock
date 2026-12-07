"""REST API Clients — ฟังก์ชันที่เรียก Schedule Service และ Room Service ผ่าน HTTP

Task A: เติมโค้ดใน get_schedule() และ get_available_rooms()
(ส่วนที่มีเครื่องหมาย TODO: STUDENT IMPLEMENTATION)
"""
import requests

import config


class ApiError(Exception):
    """error ที่ผู้ใช้อ่านเข้าใจได้ (ข้อความเป็นภาษาไทย)"""

    def __init__(self, message, status_code=None, service=None):
        super().__init__(message)
        self.status_code = status_code
        self.service = service


def connection_error(service_name, base_url):
    """(ให้มาแล้ว) สร้าง ApiError กรณีติดต่อ service ไม่ได้ — ใช้ใน except ของคุณ"""
    return ApiError(f"เชื่อมต่อ {service_name} ไม่ได้ ({base_url}) — ตรวจว่าเปิด service แล้วและใช้พอร์ตถูกต้อง",
                    service=service_name)


def error_from_response(resp, service_name):
    """(ให้มาแล้ว) แปลง response ที่ status != 200 เป็น ApiError โดยดึงข้อความจาก {"detail": {"message": ...}}"""
    try:
        message = resp.json()["detail"]["message"]
    except (ValueError, KeyError, TypeError):
        message = f"{service_name} ตอบกลับด้วยสถานะ HTTP {resp.status_code}"
    return ApiError(message, status_code=resp.status_code, service=service_name)


def get_schedule(student_id, date=None):
    """เรียก GET {SCHEDULE_API_URL}/api/schedule?student_id=...&date=...  แล้วคืน dict (JSON) ที่ได้

    - ใส่พารามิเตอร์ date เฉพาะเมื่อไม่ใช่ None
    - ต้องใส่ timeout=config.REQUEST_TIMEOUT
    - ถ้าเชื่อมต่อไม่ได้ (requests.exceptions.RequestException) -> raise connection_error("Schedule Service", config.SCHEDULE_API_URL)
    - ถ้า status_code != 200 -> raise error_from_response(resp, "Schedule Service")
    - ถ้าแปลง JSON ไม่ได้ -> raise ApiError("Schedule Service ตอบกลับข้อมูลที่ไม่ใช่ JSON")
    """
    # TODO: STUDENT IMPLEMENTATION (Task A-1)
    params = {"student_id": student_id}
    if date is not None:
        params["date"] = date
    return _get_json("Schedule Service", config.SCHEDULE_API_URL, "/api/schedule", params)


def get_available_rooms(date, start, end):
    """เรียก GET {ROOM_API_URL}/api/rooms/available?date=...&start=...&end=...  แล้วคืน dict (JSON)

    หลักการเดียวกับ get_schedule() แต่ service ชื่อ "Room Service" และ URL คือ config.ROOM_API_URL
    """
    # TODO: STUDENT IMPLEMENTATION (Task A-2)
    params = {"date": date, "start": start, "end": end}
    return _get_json("Room Service", config.ROOM_API_URL, "/api/rooms/available", params)


def _get_json(service_name, base_url, path, params):
    """ส่ง HTTP GET แล้วคืน JSON — แปลงทุก error เป็น ApiError ที่ผู้ใช้อ่านเข้าใจ"""
    try:
        resp = requests.get(base_url + path, params=params, timeout=config.REQUEST_TIMEOUT)
    except requests.exceptions.RequestException:
        raise connection_error(service_name, base_url)
    if resp.status_code != 200:
        raise error_from_response(resp, service_name)
    try:
        return resp.json()
    except ValueError:
        raise ApiError(f"{service_name} ตอบกลับข้อมูลที่ไม่ใช่ JSON", status_code=resp.status_code, service=service_name)
