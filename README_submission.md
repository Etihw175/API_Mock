# Lab 02: My First Intelligent System Integration — README_submission

ชื่อ-นามสกุล: Apipoo Kansuwan  รหัสนักศึกษา: 67160175

## 1. วิธีติดตั้งและรันโปรเจกต์

```powershell
py -m venv .venv ; .\.venv\Scripts\Activate.ps1
$env:PYTHONUTF8=1 ; pip install -r 03_Starter_Code\requirements.txt
cd 04_Mock_Services ; python schedule_service.py      # Terminal 1 -> :8001
cd 04_Mock_Services ; python room_service.py          # Terminal 2 -> :8002
cd 03_Starter_Code  ; python main.py                  # Terminal 3 -> http://127.0.0.1:7860
```

ทดสอบ: `cd 03_Starter_Code` แล้ว `python -m pytest -v`

## 2. สิ่งที่ทำสำเร็จ / ยังไม่สำเร็จ

ทำสำเร็จ

- **Task A** `api_clients.py`: `get_schedule()` และ `get_available_rooms()` เรียก service ผ่าน HTTP จริงด้วย `requests.get(..., timeout=config.REQUEST_TIMEOUT)` ใช้ helper `_get_json()` ร่วมกัน แปลง error ทุกแบบเป็น `ApiError` (เชื่อมต่อไม่ได้ → `connection_error()`, status ≠ 200 → `error_from_response()`, ไม่ใช่ JSON → ApiError)
- **Task B** `integration_controller.py`: `find_last_class_end()` (ใช้ `max(..., default=None)`), `compute_search_interval()` (start + 120 นาที ตัดที่ 20:00, น้อยกว่า 30 นาทีคืน `None`), `handle_integrated()` (ไม่มีคาบเรียน → ไม่เรียก Room Service, เหลือเวลาน้อย → ตอบอย่างสุภาพ)
- **Task C** `intent_router.py`: `route_intent()` ตรวจ integrated ก่อน (คำว่า หลังเรียน/หลังจากเรียน/เรียนเสร็จ/เลิกเรียน + ห้อง/ว่าง) → room (ห้อง + ว่าง) → schedule (เรียน/วิชา/ตาราง) → unknown
- **Task D** UI ตอบคำถามบังคับทั้ง 3 ข้อถูกต้อง และกรณีผิดพลาดไม่ crash
- **Task E** แผนภาพ `Lab02_Architecture_<รหัส>.png` (สถาปัตยกรรม + ลำดับการเรียกของคำถามข้อ 3)

ยังไม่สำเร็จ: ไม่มี (ส่วนเสริม Gemini ไม่ได้ทำ)

## 3. ผลการทดสอบ

```text
============================= 51 passed in 16.78s =============================
```

ผลจริงของคำถามข้อ 3 (รหัส 65010001) ตรงกับหัวข้อ 1.3 ของใบงาน:

```text
วันนี้คุณเรียนเสร็จเวลา 15:00
ค้นหาห้องว่างหลังเลิกเรียน:
ช่วงเวลา 15:00–17:00 (2026-12-02)
มีห้องว่าง 6 ห้อง:
- ENG-201 (Engineering Building, จุ 20 คน)
- ENG-204 (Engineering Building, จุ 25 คน)
- LIB-A1 (Library, จุ 8 คน)
- LIB-B1 (Library, จุ 12 คน)
- SC-102 (Science Building, จุ 30 คน)
- SC-301 (Science Building, จุ 60 คน)
```

ภาพหน้าจอจริง (โฟลเดอร์ `screenshots/`):

| ไฟล์                         | กรณี                                                                           |
| -------------------------------- | ---------------------------------------------------------------------------------- |
| `00_pytest_all_passed.png`     | ผล `python -m pytest -v` — 51 passed                                          |
| `01_q1_schedule.png`           | คำถามข้อ 1 ตารางเรียน (65010001)                                 |
| `02_q2_rooms.png`              | คำถามข้อ 2 ห้องว่าง 13:00–15:00 (7 ห้อง)                      |
| `03_q3_integrated.png`         | คำถามข้อ 3 หลังเรียนเสร็จ (15:00–17:00, 6 ห้อง)         |
| `04_err_invalid_student.png`   | รหัส 65099999 ไม่พบในระบบ                                           |
| `05_err_unknown_intent.png`    | คำถามไม่เกี่ยวข้อง → แนะนำวิธีถาม                   |
| `06_err_no_rooms.png`          | 65010003 เลิก 17:00 → ไม่มีห้องว่าง                              |
| `07_err_too_late.png`          | 65010006 เลิก 19:45 → เหลือเวลาไม่ถึง 30 นาที              |
| `08_err_bad_time_range.png`    | ช่วงเวลากลับด้าน 15:00-13:00                                       |
| `09_err_room_service_down.png` | ปิด Room Service → "เชื่อมต่อ Room Service ไม่ได้" ไม่ crash |

## 4. ลำดับการทำงานของคำถามข้อ 3

1. UI (`main.py`) ส่ง Student ID + คำถามไปที่ `answer()` → `route()` ของ Intent Router คืน `"integrated"`
2. Controller เรียก `handle_integrated()` → `get_schedule(id, "2026-12-02")` ส่ง HTTP GET ไป Schedule Service (:8001) ได้ JSON คาบเรียน
3. `find_last_class_end()` หาเวลาเลิกเรียนสุดท้าย (15:00) แล้ว `compute_search_interval()` คำนวณช่วงค้นหา 15:00–17:00
4. `get_available_rooms("2026-12-02", "15:00", "17:00")` ส่ง HTTP GET ไป Room Service (:8002) ได้ห้องว่าง 6 ห้อง
5. Controller รวมผลด้วย `format_rooms()` เป็นข้อความภาษาไทยส่งกลับไปแสดงที่ UI

## 5. คำตอบจากหัวข้อ 4

**(ก) สองบริการต่างกันอย่างไร** — Schedule Service (System A, :8001) ให้ข้อมูลตารางเรียนของนักศึกษา รับพารามิเตอร์ `student_id` (และ `date` ไม่บังคับ) ส่วน Room Service (System B, :8002) ให้รายการห้องที่ว่างตลอดช่วงเวลา รับ `date`, `start`, `end` และไม่รู้จักนักศึกษาเลย

**(ข) ทำไมคำถามข้อ 3 ตอบด้วยบริการเดียวไม่ได้** — เพราะต้องรู้ก่อนว่านักศึกษาเลิกเรียนกี่โมง (มีเฉพาะใน Schedule Service) แล้วจึงนำเวลานั้นไปเป็น `start` เพื่อถามห้องว่าง (มีเฉพาะใน Room Service) สองระบบไม่รู้จักกัน แอปของเราจึงต้องเป็นตัวกลางนำผลจากระบบหนึ่งไปเป็นอินพุตของอีกระบบ

## 6. ปัญหาที่เจอและวิธีแก้

- **`pip install -r requirements.txt` ล้มบน Windows** ด้วย `UnicodeDecodeError: 'charmap' codec can't decode byte 0x81` เพราะไฟล์มีคอมเมนต์ภาษาไทยแต่ Python บน Windows อ่านด้วย cp1252 — แก้โดยตั้ง `$env:PYTHONUTF8=1` (UTF-8 mode) ก่อนรัน pip
- **Intent ชนกัน**: ประโยค "หลังจากเรียนเสร็จ มีห้องไหนว่าง..." มีทั้งคำว่า "เรียน" และ "ห้อง/ว่าง" — แก้โดยตรวจ integrated ก่อน room และ schedule ส่วนคำว่า "ห้อง" คำเดียว (ไม่มี "ว่าง") ให้เป็น unknown
- **การบวกเวลา**: เวลาเป็นข้อความ `"HH:MM"` บวกตรงๆ ไม่ได้ จึงแปลงด้วย `to_minutes()` → คำนวณ `min(start+120, 20:00)` → แปลงกลับด้วย `to_hhmm()`

## 7. ส่วนเสริม Gemini

ไม่ได้ทำ (Router mode ใช้ `rule`)
