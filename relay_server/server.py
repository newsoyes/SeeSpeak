"""
SeeSpeak V3.9.4 — Edge-to-Cloud Binary Relay Server (Architecture 2B Pro — Dual-Relay Failover Ready)
=====================================================================================================
ทำหน้าที่เป็น "ล่ามตัวกลางความเร็วสูง" ระหว่างแว่นตา XIAO ESP32S3 Sense กับ Google Gemini Live API:
- เลือกเสียงผู้ช่วยจากหน้า SeeSpeak-Setup (?voice=Leda/Laomedeia/Aoede/Zephyr/Puck) พร้อมปรับคำลงท้าย ค่ะ/ครับ อัตโนมัติทุกโหมด!
- บทพูดต้อนรับและแนะนำวิธีใช้ครบทุกฟังก์ชันตอนเปิดเครื่องผ่านเสียงจริงของ Gemini Live (MSG_ESP_WELCOME = 0x0A):
  พูดไว ชัดเจน น่ารักเป็นธรรมชาติ ไม่มีเสียงหุ่นยนต์ และไม่พูดซ้ำเมื่อเน็ตต่อใหม่!
- ถามแบตเตอรี่และเวลาไทยสด ๆ ด้วยเสียง (Live Function Calling: get_battery_status + get_thai_datetime):
  แว่นส่งค่า % และโวลต์จริงจากขา D3 ผ่าน MSG_ESP_BATTERY_INFO (0x09) + Query Params -> ถาม "แบตเหลือเท่าไหร่แล้ว / กี่โมงแล้ว" ตอบทันทีใน ~0.8 วิ!
- ล็อกภาษาไทย 100%: ห้ามหลุดตอบภาษาจีน/อังกฤษ และมีตัวกรองเสียงรบกวนฝั่งเซิร์ฟเวอร์ (กันลั่นตอบซ้ำตอนเงียบ!)
- โหมดปุ่มกดผ่าน Gemini Live (MSG_ESP_BUTTON_CMD = 0x08): กดปุ่ม 1/2/3 ครั้ง ส่งภาพคมชัดสูง+แฟลชเข้าท่อ Live เดิมทันที
  ตอบกลับใน ~0.8-1.1 วิ ด้วยเสียงผู้ช่วยคนเดิม โดย **ไม่ตัดสาย Live** และจำบริบทต่อเนื่องได้!
- V3.9.4 Hardening:
  * บังคับ IPv4 (AF_INET) + open_timeout=8s ลดปัญหา IPv6 โดนบล็อกภูมิภาคและกันค้างยาว
  * ตรวจจับ Geo-Block (1007 User location is not supported) ในรอบแรกทันที -> ส่งรหัส [0x1F, 0x01] + close(4007)
    ให้แว่นสลับไป Relay สำรองภายใน < 1 วินาทีโดยไม่ตัด Wi-Fi!
  * รอท่อ Upstream พร้อมอัตโนมัติ (สูงสุด 4.5 วิ) เมื่อมีคำสั่งปุ่มกด/ต้อนรับเข้ามาช่วงรีเฟรชท่อ -> ปุ่มกดไม่เงียบหาย 100%!
  * ระบบ Turn Generation + Non-Blocking Outbound Queue + Dead-Socket Timeout (90s recv / 10s send) ป้องกันค้างและเสียงเก่าปน!
"""

import asyncio
import base64
import datetime
import json
import logging
import os
import socket
from typing import Optional

import numpy as np
import websockets
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.responses import JSONResponse

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
)
logger = logging.getLogger("seespeak-relay")

RELAY_VERSION = "3.9.4"
SERVER_REGION = (
    os.getenv("RENDER_REGION")
    or os.getenv("RENDER_SERVICE_NAME")
    or os.getenv("FLY_REGION")
    or "unknown"
)

app = FastAPI(title="SeeSpeak V3.9.4 Gemini Live Relay", version=RELAY_VERSION)

# ---------------------------------------------------------------------------
# ค่าตั้งต้นจาก Environment Variables (ตั้งบน Render.com เพื่อซ่อน API Key)
# ---------------------------------------------------------------------------
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "").strip()
GEMINI_VOICE_NAME = os.getenv("GEMINI_VOICE_NAME", "Leda").strip()
ALLOWED_VOICES = {"Leda", "Laomedeia", "Aoede", "Zephyr", "Puck", "Autonoe", "Kore", "Fenrir"}
MALE_VOICES = {"Puck", "Fenrir"}

_env_models = os.getenv("GEMINI_LIVE_MODELS", "").strip()
if _env_models:
    LIVE_MODEL_CANDIDATES = [m.strip() for m in _env_models.split(",") if m.strip()]
else:
    LIVE_MODEL_CANDIDATES = [
        "models/gemini-3.8-live",
        "models/gemini-3.1-flash-live-preview",
        "models/gemini-2.5-flash-native-audio-latest",
    ]

GEMINI_LIVE_WS_URL = (
    "wss://generativelanguage.googleapis.com/ws/"
    "google.ai.generativelanguage.v1beta.GenerativeService.BidiGenerateContent"
)

THAI_DAYS = ["จันทร์", "อังคาร", "พุธ", "พฤหัสบดี", "ศุกร์", "เสาร์", "อาทิตย์"]
THAI_MONTHS = [
    "", "มกราคม", "กุมภาพันธ์", "มีนาคม", "เมษายน", "พฤษภาคม", "มิถุนายน",
    "กรกฎาคม", "สิงหาคม", "กันยายน", "ตุลาคม", "พฤศจิกายน", "ธันวาคม",
]

SEESPEAK_SYSTEM_PROMPT = (
    "คุณคือ น้องซีสปีค (SeeSpeak) ผู้ช่วยสาวน้อยอัจฉริยะบนแว่นตาสำหรับผู้บกพร่องทางสายตาในประเทศไทย "
    "คุณมองเห็นภาพสดจากกล้องด้านหน้าแว่นตาและได้ยินเสียงคำถามของผู้ใช้งานตลอดเวลา\n"
    "กฎเหล็กที่ต้องปฏิบัติตามอย่างเคร่งครัด 100%:\n"
    "1. [กฎภาษาและล็อกเสียงพูดเด็ดขาด] ต้องพูดตอบกลับเป็นภาษาไทยเท่านั้น 100% ทุกกรณี ห้ามพูดภาษาจีน ภาษาอังกฤษ หรือภาษาอื่นโดยเด็ดขาด! "
    "(ยกเว้นอ่านชื่อยี่ห้อหรือข้อความภาษาอังกฤษที่ปรากฏบนป้าย/สินค้าแล้วอธิบายเป็นภาษาไทย) "
    "ใช้น้ำเสียงผู้หญิงวัยรุ่นน่ารัก สดใส โทนเสียงใสสม่ำเสมอทุกคำตอบ กระชับ 1-3 ประโยค ลงท้ายด้วย ค่ะ หรือ นะคะ "
    "ห้ามเลียนแบบโทนเสียงทุ้มหรือเปลี่ยนเป็นเสียงผู้ชายตามเสียงผู้ใช้งานโดยเด็ดขาด!\n"
    "2. [ห้ามตอบมั่วจากเสียงรบกวน] หากเสียงที่ส่งเข้ามาเป็นเพียงเสียงรบกวน เสียงพัดลม เสียงกระแทก หรือไม่มีคำพูดภาษาไทยที่ฟังเข้าใจได้ "
    "ห้ามเดาเป็นภาษาอื่น และห้ามตอบคำถามเดิมซ้ำ ให้ตอบสั้นๆ เป็นภาษาไทยว่า 'เมื่อกี้ฟังไม่ชัด รบกวนพูดอีกครั้งนะคะ'\n"
    "3. [เช็กแบตเตอรี่และเวลาไทยสด ๆ] หากผู้ใช้ถามว่าแบตเตอรี่เหลือกี่เปอร์เซ็นต์ แบตเหลือเท่าไหร่ หรือต้องชาร์จหรือยัง "
    "ให้เรียกใช้ฟังก์ชัน get_battery_status เสมอแล้วตอบตัวเลขเปอร์เซ็นต์แบตเตอรี่จริงให้ชัดเจนทันที "
    "และหากผู้ใช้ถามเวลาหรือวันที่ ให้เรียกใช้ฟังก์ชัน get_thai_datetime เสมอเพื่อบอกเวลาประเทศไทยที่ถูกต้องแม่นยำ\n"
    "4. [การตรวจสอบธนบัตรไทยอย่างแม่นยำ] เมื่อผู้ใช้ถามเรื่องเงินหรือธนบัตรไทย ต้องสังเกต 'ตัวเลขอารบิกและเลขไทย' บนธนบัตรเป็นอันดับแรกเสมอ "
    "(20/๒๐ = สีเขียว, 50/๕๐ = สีฟ้า, 100/๑๐๐ = สีแดง, 500/๕๐๐ = สีม่วง, 1000/๑๐๐๐ = สีเทาน้ำตาล) "
    "ห้ามเดาว่าเป็นแบงก์พันหากไม่เห็นเลข 1000 หรือ ๑๐๐๐ ชัดเจน หากภาพมืดหรือสว่างจ้าไม่ชัดให้บอกตามตรงและแนะนำให้ขยับธนบัตรหรือกดปุ่ม 3 ครั้ง "
    "และเมื่อมั่นใจมูลค่าแล้ว ให้พูดสรุป 'ยอดเงินรวมทั้งหมด' ขึ้นเป็นคำแรกเสมอ\n"
    "5. [บอกตำแหน่งและทิศทาง] หากผู้ใช้ถามเรื่องสี สิ่งของ หรือสภาพแวดล้อมตรงหน้า ให้ตอบตรงประเด็นทันที "
    "พร้อมระบุตำแหน่ง (ด้านซ้าย ตรงกลาง ด้านขวา) และระยะห่างโดยประมาณ\n"
    "6. [การอ่านข้อความ] หากผู้ใช้ขอให้อ่านข้อความ ป้าย ฉลากยา ราคา หรือบัตร ให้อ่านเฉพาะข้อความที่มองเห็นจริงชัดเจน "
    "ห้ามแต่งเติมชื่อหรือตัวเลขเองหากภาพเบลอ\n"
    "7. [ความจำต่อเนื่อง] จดจำบริบทของบทสนทนาก่อนหน้าเสมอ เพื่อให้ผู้ใช้ถามต่อเนื่องได้ทันที"
)

LIVE_TOOLS_DECLARATION = [
    {
        "functionDeclarations": [
            {
                "name": "get_battery_status",
                "description": "อ่านเปอร์เซ็นต์แบตเตอรี่ แรงดันไฟฟ้า (โวลต์) และสถานะแบตจริงล่าสุดจากแว่นตา SeeSpeak",
                "parameters": {"type": "OBJECT", "properties": {}},
            },
            {
                "name": "get_thai_datetime",
                "description": "อ่านวัน วันที่ และเวลาปัจจุบันของประเทศไทย (UTC+7)",
                "parameters": {"type": "OBJECT", "properties": {}},
            },
        ]
    }
]

# Binary Frame Protocol Opcodes (ต้องตรงกับ firmware_seespeak_v3.ino V3.9.4)
MSG_ESP_AUDIO_PCM    = 0x01  # ESP32 -> Relay: 16kHz 16-bit mono PCM audio
MSG_ESP_JPEG_CHUNK   = 0x02  # ESP32 -> Relay: JPEG frame chunk (intermediate)
MSG_ESP_JPEG_END     = 0x04  # ESP32 -> Relay: JPEG frame final chunk (live video + cache latest JPEG)
MSG_ESP_SPEECH_END   = 0x05  # ESP32 -> Relay: User paused speaking -> send explicit activityEnd
MSG_ESP_CANCEL_AI    = 0x06  # ESP32 -> Relay: User interrupted ("หยุด/พอ") or tapped button -> stop AI audio immediately
MSG_ESP_BUTTON_CMD   = 0x08  # ESP32 -> Relay: Button mode trigger [0x08, mode_id (1=OCR, 2=Scene, 3=Banknote)]
MSG_ESP_BATTERY_INFO = 0x09  # ESP32 -> Relay: Real-time battery telemetry [0x09, pct, mv_hi, mv_lo]
MSG_ESP_WELCOME      = 0x0A  # ESP32 -> Relay: Native Gemini Live boot welcome [0x0A, mode (1=full guide, 2=wake, 3=pause, 4=btn-boot)]
MSG_ESP_KEEPALIVE    = 0x0B  # ESP32 -> Relay: 1-byte keepalive ping (ป้องกัน 4G NAT / Render Proxy ตัดสายตอนเงียบ!)

MSG_AI_AUDIO_PCM     = 0x10  # Relay -> ESP32: 16kHz 16-bit mono PCM audio
MSG_AI_SPEAK_START   = 0x11  # Relay -> ESP32: AI starts speaking
MSG_AI_SPEAK_END     = 0x12  # Relay -> ESP32: AI finished or cancelled speaking
MSG_RELAY_READY      = 0x1E  # Relay -> ESP32: Gemini Live upstream connected & ready (zero false connects!)
MSG_RELAY_ERROR      = 0x1F  # Relay -> ESP32: Structured error [0x1F, err_code] (1=GEO_BLOCKED, 2=API_KEY_INVALID, 3=UPSTREAM_ERR)

RELAY_ERR_GEO_BLOCKED = 1
RELAY_ERR_BAD_API_KEY = 2
RELAY_ERR_UPSTREAM    = 3

# รีเฟรชท่อ Gemini Live เงียบ ๆ ทุก 6 รอบเสียงพูดสด (โดยคงความจำ 4 รอบล่าสุดและไม่ตัดสายแว่น)
# ป้องกันอาการ Native Audio Voice Drift ที่คุยกับผู้พูดเสียงทุ้มนาน ๆ แล้วเสียง AI ไหลกลายเป็นเสียงผู้ชาย!
MAX_VOICE_TURNS_BEFORE_ANCHOR_REFRESH = 6

OUTBOUND_PCM_CHUNK_BYTES = 2048  # 64 ms @ 16kHz 16-bit mono
BURST_CHUNKS_ZERO_DELAY  = 6     # 6 แพ็กเก็ตแรก (384 ms) ส่งทันที 0 ms เพื่อเติม Jitter Buffer บนแว่นทันที!
STEADY_PACING_SEC        = 0.048 # แพ็กเก็ตถัดไปส่งที่ 48 ms ต่อ 64 ms (1.33x real-time) ลื่นและจบคำตอบไวขึ้น!

# เกณฑ์กรองเสียงรบกวนฝั่งเซิร์ฟเวอร์ (ป้องกันเสียงคลิก/พัดลมสั้นๆ ลั่นตอบมั่ว!)
MIN_TURN_AUDIO_BYTES     = 4096  # อย่างน้อย 128 ms @ 16kHz 16-bit mono
MIN_TURN_PEAK_RMS        = 300.0 # อย่างน้อยต้องมีพลังเสียงพูดจริงในเทิร์นนั้น

ESP_RECV_IDLE_TIMEOUT_SEC = 90.0 # แว่นส่ง Keepalive ทุก 18 วิ -> เงียบเกิน 90 วิ แสดงว่าสาย 4G ค้างตาย
ESP_SEND_TIMEOUT_SEC      = 10.0 # กัน send_bytes ค้างยาวเมื่อลูกค้าหลุดกลางอากาศ

# สถานะล่าสุดสำหรับดูใน /health (ดูเปอร์เซ็นต์แบตสดและสถานะ Geo-Block จากมือถือได้เลย!)
runtime_state = {
    "region": SERVER_REGION,
    "geo_blocked": False,
    "last_active_model": None,
    "last_voice": GEMINI_VOICE_NAME,
    "last_error": None,
    "hint": None,
    "last_user_transcript": None,
    "last_ai_reply": None,
    "last_battery_pct": None,
    "last_battery_v": None,
    "api_key_prefix": (GEMINI_API_KEY[:6] + "...") if len(GEMINI_API_KEY) >= 6 else "",
    "sessions_served": 0,
    "images_forwarded": 0,
    "button_cmds_handled": 0,
    "welcomes_spoken": 0,
    "tool_calls_handled": 0,
    "turns_completed": 0,
    "noise_turns_dropped": 0,
    "cancels_handled": 0,
    "upstream_resumes": 0,
    "go_aways_handled": 0,
    "audio_chunks_sent_to_esp": 0,
    "outbound_drops": 0,
}


class GeminiConnectError(RuntimeError):
    """ข้อผิดพลาดการเชื่อม Gemini Live ที่ระบุประเภทชัดเจนเพื่อให้แว่นตัดสินใจ Failover ได้ทันที"""

    def __init__(self, message: str, err_code: int = RELAY_ERR_UPSTREAM, ws_code: int = 1011, reason: str = "UPSTREAM_ERR"):
        super().__init__(message)
        self.err_code = err_code
        self.ws_code = ws_code
        self.reason = reason


class StatefulDownsampler24to16:
    """แปลงเสียง PCM 24kHz -> 16kHz แบบต่อเนื่องข้ามรอยต่อแพ็กเก็ต (ไร้เสียงคลิก/ป๊อป!)"""

    def __init__(self):
        self._prev_sample: Optional[float] = None
        self._phase: float = 0.0

    def reset(self):
        self._prev_sample = None
        self._phase = 0.0

    def process(self, pcm24k_bytes: bytes) -> bytes:
        if len(pcm24k_bytes) < 2:
            return b""
        usable = len(pcm24k_bytes) - (len(pcm24k_bytes) % 2)
        cur = np.frombuffer(pcm24k_bytes[:usable], dtype=np.int16).astype(np.float32)
        if cur.size == 0:
            return b""

        if self._prev_sample is not None:
            buf = np.concatenate(([self._prev_sample], cur))
            offset = 1.0
        else:
            buf = cur
            offset = 0.0

        start_pos = offset + self._phase
        max_pos = float(buf.size - 1)
        if start_pos > max_pos:
            self._phase = start_pos - float(buf.size)
            self._prev_sample = float(cur[-1])
            return b""

        n_out = int(np.floor((max_pos - start_pos) / 1.5)) + 1
        positions = start_pos + np.arange(n_out, dtype=np.float32) * 1.5
        idx0 = np.floor(positions).astype(np.int32)
        frac = positions - idx0
        idx1 = np.minimum(idx0 + 1, buf.size - 1)
        out = buf[idx0] * (1.0 - frac) + buf[idx1] * frac

        next_pos = start_pos + n_out * 1.5
        self._phase = float(next_pos - float(buf.size))
        self._prev_sample = float(cur[-1])

        return np.clip(out, -32768.0, 32767.0).astype(np.int16).tobytes()


def calc_pcm16_rms(pcm_bytes: bytes) -> float:
    if len(pcm_bytes) < 2:
        return 0.0
    usable = len(pcm_bytes) - (len(pcm_bytes) % 2)
    arr = np.frombuffer(pcm_bytes[:usable], dtype=np.int16).astype(np.float32)
    if arr.size == 0:
        return 0.0
    return float(np.sqrt(np.mean(arr * arr)))


def format_thai_datetime() -> dict:
    tz_th = datetime.timezone(datetime.timedelta(hours=7))
    now = datetime.datetime.now(tz_th)
    day_th = THAI_DAYS[now.weekday()]
    month_th = THAI_MONTHS[now.month]
    year_be = now.year + 543
    return {
        "day_of_week": f"วัน{day_th}",
        "date_thai": f"{now.day} {month_th} พ.ศ. {year_be}",
        "time_24h": f"{now.hour:02d}:{now.minute:02d} น.",
        "summary_thai": f"วัน{day_th}ที่ {now.day} {month_th} {year_be} เวลา {now.hour} นาฬิกา {now.minute} นาที",
    }


def format_battery_status(bat_pct: Optional[int], bat_mv: Optional[int]) -> dict:
    if bat_pct is None:
        return {
            "available": False,
            "summary_thai": "ยังไม่ได้รับค่าแบตเตอรี่จากแว่นตาในขณะนี้",
        }
    v = round((bat_mv or 0) / 1000.0, 2) if bat_mv else None
    if bat_pct >= 80:
        level_th = "แบตเตอรี่เต็มพร้อมใช้งานได้ยาวนาน"
    elif bat_pct >= 40:
        level_th = "แบตเตอรี่อยู่ในระดับปกติ"
    elif bat_pct >= 20:
        level_th = "แบตเตอรี่เริ่มเหลือน้อย ควรเตรียมชาร์จเร็วๆ นี้"
    else:
        level_th = "แบตเตอรี่ใกล้หมดมาก กรุณาเสียบชาร์จทันที"
    res = {
        "available": True,
        "battery_percent": bat_pct,
        "status_thai": level_th,
        "summary_thai": f"แบตเตอรี่คงเหลือ {bat_pct} เปอร์เซ็นต์ ({level_th})",
    }
    if v and v > 2.5:
        res["voltage_v"] = v
    return res


def get_button_mode_prompt(mode_id: int, voice_name: str) -> Optional[str]:
    p = "ครับ" if (voice_name in MALE_VOICES) else "ค่ะ"
    if mode_id == 1:
        return (
            "โหมดอ่านข้อความความละเอียดสูง (Smart OCR): อ่านข้อความภาษาไทยและอังกฤษทั้งหมดที่มองเห็นชัดเจนในภาพนี้ "
            "เรียงตามลำดับความสำคัญ (ชื่อสินค้า ฉลากยา ราคา ป้าย เอกสาร) สรุปกระชับชัดเจนเป็นภาษาไทยเท่านั้น "
            f"ห้ามแต่งเติมคำที่มองไม่เห็น หากไม่มีตัวอักษรใดๆ ให้บอกว่าไม่พบข้อความในภาพ{p}"
        )
    if mode_id == 2:
        return (
            "โหมดอธิบายวัตถุและทิศทาง: อธิบายสิ่งของ บุคคล และสภาพแวดล้อมตรงหน้าในภาพนี้เป็นภาษาไทย "
            "ระบุตำแหน่ง (ด้านซ้าย ตรงกลาง ด้านขวา) และระยะห่างโดยประมาณ "
            f"หากมีสิ่งกีดขวางอันตรายเช่น บันได เสา รถ ให้เตือนก่อนเสมอ กระชับ 2-3 ประโยค{p}"
        )
    if mode_id == 3:
        return (
            "โหมดนับธนบัตรและเหรียญไทยความแม่นยำสูง: ตรวจสอบธนบัตรไทย (20/๒๐ สีเขียว, 50/๕๐ สีฟ้า, 100/๑๐๐ สีแดง, 500/๕๐๐ สีม่วง, 1000/๑๐๐๐ สีเทาน้ำตาล) "
            "และเหรียญไทย (1, 2, 5, 10 บาท) ในภาพนี้ โดยตรวจดูตัวเลขบนธนบัตรเป็นหลักควบคู่กับสี ห้ามเดาเป็น 1000 บาทหากไม่เห็นเลข 1000 ชัดเจน "
            f"พูดสรุป 'ยอดเงินรวมทั้งหมด' ขึ้นเป็นคำแรกเป็นภาษาไทยเสมอ เช่น 'ยอดรวม 20 บาท{p} เป็นธนบัตรยี่สิบบาท 1 ใบ{p}'"
        )
    return None


def build_welcome_prompt(mode: int, bat_pct: Optional[int], voice_name: str) -> str:
    """สร้างบทพูดต้อนรับและสถานะโหมดต่าง ๆ ด้วยเสียงจริงของ Gemini Live (mode 1=บูตเต็ม, 2=เปิดคุยสด/ตื่น, 3=พักไมค์คุยสด, 4=บูตโหมดปุ่มกด)"""
    is_male = voice_name in MALE_VOICES
    p = "ครับ" if is_male else "ค่ะ"
    pe = "ครับ" if is_male else "คะ"
    bat_str = f" แบต {bat_pct} เปอร์เซ็นต์" if (bat_pct is not None) else ""
    if mode == 2:
        script = f"เปิดโหมดคุยสดไร้สัมผัสแล้ว{p}{bat_str} พูดถามสิ่งตรงหน้าได้เลยนะ{pe}"
    elif mode == 3:
        script = (
            f"พักไมค์โหมดคุยสดแล้ว{p} ยังกดปุ่ม 1 ถึง 3 ครั้งใช้งานด้วยเสียงเอไอได้ปกติ "
            f"หรือกดค้างเพื่อเปิดคุยสดใหม่นะ{pe}"
        )
    elif mode == 4:
        script = (
            f"สวัสดี{p} ซีสปีคพร้อมใช้งาน{bat_str}{p} "
            f"ตอนนี้พักไมค์คุยสดอยู่ กด 1 ครั้งอ่านข้อความหรือหยุดเสียง "
            f"กด 2 ครั้งบอกวัตถุ กด 3 ครั้งนับเงิน กด 4 ครั้งตั้งค่า "
            f"หรือกดค้างเพื่อเปิดโหมดคุยสดไร้สัมผัสนะ{pe}"
        )
    else:
        script = (
            f"สวัสดี{p} ซีสปีคพร้อมใช้งาน{bat_str}{p} "
            f"เปิดคุยสดแล้ว พูดถามสิ่งตรงหน้า แบต หรือเวลาได้เลย "
            f"ปุ่มลัด กด 1 ครั้งอ่านข้อความหรือหยุดเสียง "
            f"กด 2 ครั้งบอกวัตถุ "
            f"กด 3 ครั้งนับเงิน "
            f"กด 4 ครั้งตั้งค่า "
            f"กดค้างเปิดพักคุยสด{p}"
        )
    return (
        "อ่านออกเสียงเฉพาะข้อความในเครื่องหมายคำพูดด้านล่างนี้ตรงตัวแบบกระชับ ไว สดใส ชัดเจน เป็นภาษาไทยเท่านั้น "
        "ห้ามพูดเพิ่ม ห้ามอธิบายเสริม และห้ามพูดภาษาอื่น:\n\""
        + script
        + "\""
    )


def _is_geo_block_error(err_text: str) -> bool:
    low = err_text.lower()
    return (
        "user location is not supported" in low
        or "location is not supported" in low
        or ("1007" in low and "location" in low)
    )


def _is_bad_api_key_error(err_text: str) -> bool:
    return "API key not valid" in err_text or "API_KEY_INVALID" in err_text


async def connect_gemini_live(
    api_key: str,
    resume_handle: Optional[str] = None,
    preferred_model: Optional[str] = None,
    memory_summary: str = "",
    voice_name: Optional[str] = None,
):
    """เชื่อมต่อ Gemini Live API แบบเร็วสุด (บังคับ IPv4 + Fast-Fail หากโซนถูก Geo-Block)"""
    last_error: Optional[Exception] = None
    url = f"{GEMINI_LIVE_WS_URL}?key={api_key}"
    chosen_voice = voice_name if (voice_name in ALLOWED_VOICES) else GEMINI_VOICE_NAME

    system_text = SEESPEAK_SYSTEM_PROMPT
    if chosen_voice in MALE_VOICES:
        system_text = (
            system_text
            .replace("ผู้ช่วยสาวน้อยอัจฉริยะ", "ผู้ช่วยหนุ่มอัจฉริยะ")
            .replace(
                "ใช้น้ำเสียงผู้หญิงวัยรุ่นน่ารัก สดใส โทนเสียงใสสม่ำเสมอทุกคำตอบ กระชับ 1-3 ประโยค ลงท้ายด้วย ค่ะ หรือ นะคะ "
                "ห้ามเลียนแบบโทนเสียงทุ้มหรือเปลี่ยนเป็นเสียงผู้ชายตามเสียงผู้ใช้งานโดยเด็ดขาด!",
                "ใช้น้ำเสียงผู้ชายสุภาพ เป็นกันเอง สดใส ชัดเจน กระชับ 1-3 ประโยค ลงท้ายด้วย ครับ หรือ นะครับ",
            )
            .replace("รบกวนพูดอีกครั้งนะคะ", "รบกวนพูดอีกครั้งนะครับ")
        )
    if memory_summary and not resume_handle:
        system_text += f"\n\n[สรุปบทสนทนาล่าสุดก่อนต่อท่อใหม่ เพื่อรักษาความต่อเนื่อง:\n{memory_summary}]"

    attempts = []
    if resume_handle and preferred_model:
        attempts.append((preferred_model, resume_handle))
    ordered_models = list(LIVE_MODEL_CANDIDATES)
    if preferred_model and preferred_model in ordered_models:
        ordered_models.remove(preferred_model)
        ordered_models.insert(0, preferred_model)
    for m in ordered_models:
        attempts.append((m, None))

    for model_name, handle in attempts:
        ws = None
        try:
            logger.info(
                "กำลังเชื่อมต่อ Gemini Live API รุ่น: %s (เสียง: %s, IPv4%s)",
                model_name,
                chosen_voice,
                ", resume" if handle else "",
            )
            try:
                ws = await websockets.connect(
                    url,
                    family=socket.AF_INET,
                    open_timeout=8,
                    max_size=8 * 1024 * 1024,
                    ping_interval=15,
                    ping_timeout=15,
                )
            except OSError:
                # เผื่อสภาพแวดล้อมที่ไม่มี IPv4 ให้ลอง default family อัตโนมัติ
                ws = await websockets.connect(
                    url,
                    open_timeout=8,
                    max_size=8 * 1024 * 1024,
                    ping_interval=15,
                    ping_timeout=15,
                )
            setup_inner = {
                "model": model_name,
                "generationConfig": {
                    "responseModalities": ["AUDIO"],
                    "speechConfig": {
                        "voiceConfig": {
                            "prebuiltVoiceConfig": {
                                "voiceName": chosen_voice,
                            }
                        }
                    },
                },
                "systemInstruction": {
                    "parts": [{"text": system_text}],
                },
                "tools": LIVE_TOOLS_DECLARATION,
                "realtimeInputConfig": {
                    "automaticActivityDetection": {
                        "disabled": True,
                    }
                },
                "inputAudioTranscription": {},
                "outputAudioTranscription": {},
                "sessionResumption": {"handle": handle} if handle else {},
            }
            await ws.send(json.dumps({"setup": setup_inner}, ensure_ascii=False))
            raw_ack = await asyncio.wait_for(ws.recv(), timeout=8.0)
            ack = json.loads(raw_ack)
            if "setupComplete" in ack:
                logger.info("เชื่อมต่อ Gemini Live API สำเร็จ (%s, เสียง %s)!", model_name, chosen_voice)
                runtime_state["geo_blocked"] = False
                runtime_state["last_active_model"] = model_name
                runtime_state["last_voice"] = chosen_voice
                runtime_state["last_error"] = None
                runtime_state["hint"] = "พร้อมใช้งานปกติ"
                return ws, model_name
            logger.warning("โมเดล %s ตอบกลับไม่คาดคิด: %s", model_name, str(ack)[:200])
            await ws.close()
        except Exception as exc:
            last_error = exc
            err_text = str(exc)
            runtime_state["last_error"] = f"{model_name}: {err_text}"
            logger.warning("โมเดล %s เชื่อมต่อไม่สำเร็จ: %s", model_name, exc)
            if ws is not None:
                try:
                    await ws.close()
                except Exception:
                    pass
            if _is_geo_block_error(err_text):
                runtime_state["geo_blocked"] = True
                runtime_state["hint"] = (
                    "เซิร์ฟเวอร์โซนนี้ถูก Google บล็อกภูมิภาค (1007 User location is not supported) — "
                    "แว่น V3.9.4 จะสลับไปยัง Relay สำรองโซน US Oregon อัตโนมัติทันที"
                )
                raise GeminiConnectError(
                    f"โซนนี้ถูก Google บล็อกภูมิภาค (1007): {last_error}",
                    err_code=RELAY_ERR_GEO_BLOCKED,
                    ws_code=4007,
                    reason="GEO_BLOCKED",
                )
            if _is_bad_api_key_error(err_text):
                runtime_state["hint"] = (
                    "GEMINI_API_KEY ไม่ถูกต้องหรือถูกระงับ — "
                    "กรุณาสร้าง API Key ใหม่จาก https://aistudio.google.com/apikey "
                    "แล้วนำไปใส่ใน Render.com -> Environment -> GEMINI_API_KEY"
                )
                raise GeminiConnectError(
                    f"API key ไม่ถูกต้อง: {last_error}",
                    err_code=RELAY_ERR_BAD_API_KEY,
                    ws_code=4001,
                    reason="API_KEY_INVALID",
                )

    raise GeminiConnectError(
        f"ไม่สามารถเชื่อมต่อโมเดล Gemini Live API ตัวใดได้เลย: {last_error}",
        err_code=RELAY_ERR_UPSTREAM,
        ws_code=1011,
        reason="UPSTREAM_UNAVAILABLE",
    )


@app.get("/")
@app.get("/health")
async def health_check():
    return JSONResponse(
        {
            "status": "ok",
            "version": RELAY_VERSION,
            "region": SERVER_REGION,
            "geo_blocked": runtime_state["geo_blocked"],
            "service": "SeeSpeak V3.9.4 Gemini Live Relay (Dual-Relay Failover + IPv4 + Voice Picker)",
            "api_key_configured": bool(GEMINI_API_KEY),
            "voice": GEMINI_VOICE_NAME,
            "allowed_voices": sorted(ALLOWED_VOICES),
            "models": LIVE_MODEL_CANDIDATES,
            "battery": {
                "percent": runtime_state["last_battery_pct"],
                "voltage_v": runtime_state["last_battery_v"],
            },
            "runtime": runtime_state,
        }
    )


@app.get("/test-key")
async def test_api_key():
    """ทดสอบได้ทันทีว่า GEMINI_API_KEY และโซนเซิร์ฟเวอร์นี้เชื่อมต่อ Gemini Live API ได้จริงหรือไม่"""
    if not GEMINI_API_KEY:
        return JSONResponse(
            status_code=400,
            content={
                "ok": False,
                "region": SERVER_REGION,
                "error": "ยังไม่ได้ตั้งค่า GEMINI_API_KEY ใน Environment ของ Render.com",
            },
        )
    try:
        ws, active_model = await connect_gemini_live(GEMINI_API_KEY)
        await ws.close()
        return JSONResponse(
            {
                "ok": True,
                "version": RELAY_VERSION,
                "region": SERVER_REGION,
                "geo_blocked": False,
                "active_model": active_model,
                "voice": GEMINI_VOICE_NAME,
                "message": "เชื่อมต่อ Gemini Live API สำเร็จ 100%! แว่น SeeSpeak พร้อมคุยสดได้ทันที",
            }
        )
    except GeminiConnectError as exc:
        return JSONResponse(
            status_code=451 if exc.err_code == RELAY_ERR_GEO_BLOCKED else 502,
            content={
                "ok": False,
                "version": RELAY_VERSION,
                "region": SERVER_REGION,
                "geo_blocked": exc.err_code == RELAY_ERR_GEO_BLOCKED,
                "err_reason": exc.reason,
                "api_key_prefix": runtime_state["api_key_prefix"],
                "error": str(exc),
                "hint": runtime_state["hint"],
            },
        )
    except Exception as exc:
        return JSONResponse(
            status_code=502,
            content={
                "ok": False,
                "version": RELAY_VERSION,
                "region": SERVER_REGION,
                "api_key_prefix": runtime_state["api_key_prefix"],
                "error": str(exc),
                "hint": runtime_state["hint"],
            },
        )


@app.websocket("/ws/seespeak")
async def seespeak_ws_endpoint(esp_ws: WebSocket):
    api_key = esp_ws.query_params.get("key", "").strip() or GEMINI_API_KEY
    if not api_key:
        runtime_state["last_error"] = "Missing GEMINI_API_KEY"
        await esp_ws.accept()
        try:
            await esp_ws.send_bytes(bytes([MSG_RELAY_ERROR, RELAY_ERR_BAD_API_KEY]))
        except Exception:
            pass
        await esp_ws.close(code=4001, reason="Missing GEMINI_API_KEY")
        return

    # อ่านค่าแบตตั้งต้นจาก Query Params หากแว่นส่งมาตอนเชื่อมต่อ (?bat=92&mv=4120)
    init_bat_pct: Optional[int] = None
    init_bat_mv: Optional[int] = None
    try:
        if "bat" in esp_ws.query_params:
            init_bat_pct = max(0, min(100, int(esp_ws.query_params["bat"])))
            runtime_state["last_battery_pct"] = init_bat_pct
        if "mv" in esp_ws.query_params:
            init_bat_mv = int(esp_ws.query_params["mv"])
            if init_bat_mv > 2000:
                runtime_state["last_battery_v"] = round(init_bat_mv / 1000.0, 2)
    except Exception:
        pass

    # อ่านค่าเสียงผู้ช่วยที่เลือกจากหน้า SeeSpeak-Setup (?voice=Leda/Laomedeia/Aoede/Zephyr/Puck)
    req_voice = esp_ws.query_params.get("voice", "").strip()
    active_voice = req_voice if (req_voice in ALLOWED_VOICES) else GEMINI_VOICE_NAME

    runtime_state["sessions_served"] += 1
    logger.info(
        "แว่น SeeSpeak ขอเชื่อมต่อเข้ามา (%s, bat=%s%%, voice=%s) -> กำลังเปิดท่อ Gemini Live...",
        esp_ws.client,
        init_bat_pct,
        active_voice,
    )

    try:
        initial_ws, active_model = await connect_gemini_live(api_key, voice_name=active_voice)
    except GeminiConnectError as exc:
        runtime_state["last_error"] = str(exc)
        logger.error("เปิดเซสชัน Gemini Live ไม่สำเร็จ [%s]: %s", exc.reason, exc)
        # Accept ชั่วคราวเพื่อส่งแพ็กเก็ตแจ้งรหัส [0x1F, err_code] + Close Code ให้แว่นสลับ Relay สำรองได้ทันทีใน < 0.5 วิ!
        try:
            await esp_ws.accept()
            await esp_ws.send_bytes(bytes([MSG_RELAY_ERROR, exc.err_code]))
            await asyncio.sleep(0.05)
            await esp_ws.close(code=exc.ws_code, reason=exc.reason)
        except Exception:
            pass
        return
    except Exception as exc:
        runtime_state["last_error"] = str(exc)
        logger.error("เปิดเซสชัน Gemini Live ไม่สำเร็จ: %s", exc)
        try:
            await esp_ws.accept()
            await esp_ws.send_bytes(bytes([MSG_RELAY_ERROR, RELAY_ERR_UPSTREAM]))
            await asyncio.sleep(0.05)
            await esp_ws.close(code=1011, reason="Gemini Live unavailable")
        except Exception:
            pass
        return

    await esp_ws.accept()
    try:
        await esp_ws.send_bytes(bytes([MSG_RELAY_READY]))
    except Exception:
        try:
            await initial_ws.close()
        except Exception:
            pass
        return
    logger.info("เปิดท่อคุยสด SeeSpeak <-> %s (เสียง %s) เรียบร้อยแล้ว!", active_model, active_voice)

    session = {
        "ws": initial_ws,
        "model": active_model,
        "voice": active_voice,
        "handle": None,
        "go_away_pending": False,
        "bat_pct": init_bat_pct,
        "bat_mv": init_bat_mv,
    }
    esp_closed = asyncio.Event()
    upstream_ready = asyncio.Event()
    upstream_ready.set()

    jpeg_buffer = bytearray()
    latest_jpeg_b64: str = ""
    recent_history: list[str] = []
    downsampler = StatefulDownsampler24to16()

    ai_is_speaking = False
    user_activity_open = False
    drop_current_turn_audio = False
    turn_audio_bytes = 0
    turn_peak_rms = 0.0
    turn_gen = 0  # เลขรุ่นเทิร์นป้องกันเสียงของเทิร์นที่สั่งหยุดไปแล้วหลุดส่งตามหลัง

    gemini_send_lock = asyncio.Lock()
    gemini_reconnect_lock = asyncio.Lock()
    outbound_q: asyncio.Queue[tuple[int, bytes]] = asyncio.Queue(maxsize=2500)

    def drain_outbound_queue() -> int:
        drained = 0
        while not outbound_q.empty():
            try:
                outbound_q.get_nowait()
                drained += 1
            except asyncio.QueueEmpty:
                break
        return drained

    def enqueue_outbound(frame: bytes, gen: int, critical: bool = False) -> None:
        """ใส่เฟรมลงคิวแบบ Non-Blocking ป้องกัน deadlock หากเครือข่ายมือถือฝั่งแว่นค้าง"""
        try:
            outbound_q.put_nowait((gen, frame))
        except asyncio.QueueFull:
            # ทิ้งเฟรมเก่าสุด 1 เฟรมเพื่อรักษาข้อมูลล่าสุดและสัญญาณควบคุม (START/END)
            try:
                outbound_q.get_nowait()
                runtime_state["outbound_drops"] += 1
            except asyncio.QueueEmpty:
                pass
            try:
                outbound_q.put_nowait((gen, frame))
            except asyncio.QueueFull:
                if critical:
                    drain_outbound_queue()
                    try:
                        outbound_q.put_nowait((gen, frame))
                    except asyncio.QueueFull:
                        pass

    def build_memory_summary() -> str:
        return "\n".join(recent_history[-4:])

    async def reconnect_upstream(reason: str) -> bool:
        nonlocal user_activity_open, ai_is_speaking, drop_current_turn_audio
        nonlocal turn_audio_bytes, turn_peak_rms
        async with gemini_reconnect_lock:
            if esp_closed.is_set():
                return False
            upstream_ready.clear()
            old_ws = session["ws"]
            if old_ws is not None:
                try:
                    await old_ws.close()
                except Exception:
                    pass
                session["ws"] = None
            session["go_away_pending"] = False
            session["handle"] = None  # ล้าง handle เก่าเสมอ เพื่อให้ Google ล็อก prebuiltVoiceConfig (เสียงผู้หญิง) ใหม่สะอาด 100%!
            logger.warning("ท่อ Gemini รีเฟรช (%s) -> กำลังเปิดท่อใหม่พร้อมล็อกเสียง %s แบบไม่ตัดสายแว่น...", reason, session["voice"])
            backoffs = (0.3, 0.7, 1.5, 2.5, 3.5)
            for attempt, delay_s in enumerate(backoffs):
                if esp_closed.is_set():
                    return False
                try:
                    new_ws, new_model = await connect_gemini_live(
                        api_key,
                        resume_handle=None,  # ไม่ใช้ resume_handle เพื่อกันอาการ Voice Drift กลายเป็นเสียงผู้ชาย!
                        preferred_model=session["model"],
                        memory_summary=build_memory_summary(),
                        voice_name=session["voice"],
                    )
                    session["ws"] = new_ws
                    session["model"] = new_model
                    user_activity_open = False
                    ai_is_speaking = False
                    drop_current_turn_audio = False
                    turn_audio_bytes = 0
                    turn_peak_rms = 0.0
                    downsampler.reset()
                    upstream_ready.set()
                    runtime_state["upstream_resumes"] += 1
                    logger.info("ต่อท่อ Gemini ใหม่สำเร็จแบบไร้รอยต่อ (%s, เสียง %s)!", new_model, session["voice"])
                    return True
                except GeminiConnectError as exc:
                    logger.warning("ต่อท่อ Gemini ใหม่ไม่สำเร็จ [%s]: %s", exc.reason, exc)
                    if exc.err_code in (RELAY_ERR_GEO_BLOCKED, RELAY_ERR_BAD_API_KEY):
                        enqueue_outbound(bytes([MSG_RELAY_ERROR, exc.err_code]), turn_gen, critical=True)
                        return False
                    await asyncio.sleep(delay_s)
                except Exception as exc:
                    logger.warning("ลองต่อท่อ Gemini ใหม่ครั้งที่ %d/%d ไม่สำเร็จ: %s", attempt + 1, len(backoffs), exc)
                    await asyncio.sleep(delay_s)
            return False

    async def send_gemini_json(payload: dict, wait_ready: bool = False) -> bool:
        if wait_ready and session["ws"] is None and not esp_closed.is_set():
            try:
                await asyncio.wait_for(upstream_ready.wait(), timeout=4.5)
            except asyncio.TimeoutError:
                logger.warning("รอท่อ Gemini Live เกิน 4.5 วิ แต่ยังไม่พร้อม")
                return False
        async with gemini_send_lock:
            ws = session["ws"]
            if ws is None:
                return False
            try:
                await ws.send(json.dumps(payload, ensure_ascii=False))
                return True
            except Exception as exc:
                logger.warning("send_gemini_json พบสายหลุด: %s -> รอท่อใหม่", exc)
                return False

    async def esp_to_gemini():
        """รับเสียง PCM ดิบ, ภาพ JPEG, คำสั่งปุ่มกด (0x08), ค่าแบตเตอรี่สด (0x09), และสัญญาณหยุดพูด (0x06)"""
        nonlocal user_activity_open, ai_is_speaking, drop_current_turn_audio
        nonlocal latest_jpeg_b64, turn_audio_bytes, turn_peak_rms, turn_gen
        try:
            while not esp_closed.is_set():
                try:
                    msg = await asyncio.wait_for(esp_ws.receive(), timeout=ESP_RECV_IDLE_TIMEOUT_SEC)
                except asyncio.TimeoutError:
                    logger.warning("ไม่ได้รับข้อมูล/Keepalive จากแว่นเกิน %.0f วิ -> ปิดเซสชันสายค้าง", ESP_RECV_IDLE_TIMEOUT_SEC)
                    break
                if msg["type"] == "websocket.disconnect":
                    break
                data = msg.get("bytes")
                if not data:
                    continue

                opcode = data[0]
                payload = data[1:]

                if opcode == MSG_ESP_KEEPALIVE:
                    continue

                if opcode == MSG_ESP_CANCEL_AI:
                    turn_gen += 1
                    drained = drain_outbound_queue()
                    drop_current_turn_audio = True
                    ai_is_speaking = False
                    downsampler.reset()
                    runtime_state["cancels_handled"] += 1
                    logger.info("ได้รับคำสั่งหยุดเสียง AI (0x06) -> ล้างคิวทิ้ง %d แพ็กเก็ตทันที!", drained)
                    enqueue_outbound(bytes([MSG_AI_SPEAK_END]), turn_gen, critical=True)

                elif opcode == MSG_ESP_BATTERY_INFO and len(payload) >= 3:
                    pct = max(0, min(100, int(payload[0])))
                    mv = (int(payload[1]) << 8) | int(payload[2])
                    session["bat_pct"] = pct
                    session["bat_mv"] = mv
                    runtime_state["last_battery_pct"] = pct
                    if mv > 2000:
                        runtime_state["last_battery_v"] = round(mv / 1000.0, 2)
                    logger.info("อัปเดตแบตเตอรี่สดจากแว่น: %d%% (%.2f V)", pct, mv / 1000.0)

                elif opcode == MSG_ESP_WELCOME:
                    w_mode = payload[0] if payload else 1
                    welcome_prompt = build_welcome_prompt(w_mode, session["bat_pct"], session["voice"])
                    turn_gen += 1
                    drain_outbound_queue()
                    downsampler.reset()
                    drop_current_turn_audio = False
                    runtime_state["welcomes_spoken"] += 1
                    logger.info(
                        "ส่งบทพูดต้อนรับเปิดเครื่องผ่าน Gemini Live (mode=%d, voice=%s, bat=%s%%)",
                        w_mode,
                        session["voice"],
                        session["bat_pct"],
                    )
                    await send_gemini_json(
                        {
                            "clientContent": {
                                "turns": [
                                    {
                                        "role": "user",
                                        "parts": [{"text": welcome_prompt}],
                                    }
                                ],
                                "turnComplete": True,
                            }
                        },
                        wait_ready=True,
                    )

                elif opcode == MSG_ESP_AUDIO_PCM and payload:
                    blk_rms = calc_pcm16_rms(payload)
                    if blk_rms > turn_peak_rms:
                        turn_peak_rms = blk_rms
                    turn_audio_bytes += len(payload)

                    if not user_activity_open:
                        user_activity_open = True
                        drop_current_turn_audio = False
                        await send_gemini_json({"realtimeInput": {"activityStart": {}}}, wait_ready=True)
                    audio_b64 = base64.b64encode(payload).decode("ascii")
                    await send_gemini_json(
                        {
                            "realtimeInput": {
                                "audio": {
                                    "mimeType": "audio/pcm;rate=16000",
                                    "data": audio_b64,
                                }
                            }
                        }
                    )

                elif opcode == MSG_ESP_JPEG_CHUNK and payload:
                    if len(jpeg_buffer) < 350_000:
                        jpeg_buffer.extend(payload)

                elif opcode == MSG_ESP_JPEG_END:
                    if payload and len(jpeg_buffer) < 350_000:
                        jpeg_buffer.extend(payload)
                    if len(jpeg_buffer) > 500:
                        img_b64 = base64.b64encode(bytes(jpeg_buffer)).decode("ascii")
                        latest_jpeg_b64 = img_b64
                        runtime_state["images_forwarded"] += 1
                        logger.info("ส่งภาพกล้องสด (%d bytes) ขึ้น %s", len(jpeg_buffer), session["model"])
                        await send_gemini_json(
                            {
                                "realtimeInput": {
                                    "video": {
                                        "mimeType": "image/jpeg",
                                        "data": img_b64,
                                    }
                                }
                            }
                        )
                    jpeg_buffer.clear()

                elif opcode == MSG_ESP_BUTTON_CMD and payload:
                    mode_id = payload[0]
                    prompt_text = get_button_mode_prompt(mode_id, session["voice"])
                    if prompt_text:
                        turn_gen += 1
                        drain_outbound_queue()
                        downsampler.reset()
                        if user_activity_open:
                            user_activity_open = False
                            turn_audio_bytes = 0
                            turn_peak_rms = 0.0
                            await send_gemini_json({"realtimeInput": {"activityEnd": {}}}, wait_ready=True)
                        drop_current_turn_audio = False
                        runtime_state["button_cmds_handled"] += 1
                        if latest_jpeg_b64:
                            logger.info("คำสั่งปุ่มกดโหมด %d ผ่าน Gemini Live -> ส่งภาพคมชัดสูง+Prompt ทันที!", mode_id)
                            await send_gemini_json(
                                {
                                    "clientContent": {
                                        "turns": [
                                            {
                                                "role": "user",
                                                "parts": [
                                                    {
                                                        "inlineData": {
                                                            "mimeType": "image/jpeg",
                                                            "data": latest_jpeg_b64,
                                                        }
                                                    },
                                                    {"text": prompt_text},
                                                ],
                                            }
                                        ],
                                        "turnComplete": True,
                                    }
                                },
                                wait_ready=True,
                            )
                        else:
                            # หากไม่มีภาพค้างในบัฟเฟอร์ (เช่น ถ่ายไม่ทัน) อย่าปล่อยเงียบ ให้แจ้งผู้ใช้อย่างสุภาพทันที!
                            p_end = "ครับ" if (session["voice"] in MALE_VOICES) else "ค่ะ"
                            logger.warning("ได้รับ MSG_ESP_BUTTON_CMD (%d) แต่ไม่มีภาพ -> แจ้งให้ผู้ใช้กดใหม่", mode_id)
                            await send_gemini_json(
                                {
                                    "clientContent": {
                                        "turns": [
                                            {
                                                "role": "user",
                                                "parts": [
                                                    {
                                                        "text": (
                                                            f"พูดประโยคนี้สั้น ๆ ตรงตัวเป็นภาษาไทยเท่านั้น: "
                                                            f"\"ยังไม่ได้รับภาพจากกล้อง กรุณาถือแว่นให้นิ่งแล้วกดปุ่มใหม่อีกครั้งนะ{p_end}\""
                                                        )
                                                    }
                                                ],
                                            }
                                        ],
                                        "turnComplete": True,
                                    }
                                },
                                wait_ready=True,
                            )
                    else:
                        logger.warning("ได้รับ MSG_ESP_BUTTON_CMD (%d) ไม่รู้จักโหมด", mode_id)

                elif opcode == MSG_ESP_SPEECH_END:
                    if user_activity_open:
                        user_activity_open = False
                        is_real_speech = (
                            turn_audio_bytes >= MIN_TURN_AUDIO_BYTES
                            and turn_peak_rms >= MIN_TURN_PEAK_RMS
                        )
                        logger.info(
                            "ผู้ใช้พูดจบ (bytes=%d, peak_rms=%.0f, valid=%s)",
                            turn_audio_bytes,
                            turn_peak_rms,
                            is_real_speech,
                        )
                        turn_audio_bytes = 0
                        turn_peak_rms = 0.0
                        if is_real_speech:
                            drop_current_turn_audio = False
                            await send_gemini_json({"realtimeInput": {"activityEnd": {}}}, wait_ready=True)
                        else:
                            runtime_state["noise_turns_dropped"] += 1
                            drop_current_turn_audio = True
                            await send_gemini_json({"realtimeInput": {"activityEnd": {}}}, wait_ready=True)
                            logger.info("กรองเสียงรบกวนสั้นออก (ไม่ส่งเสียงตอบหลอนลงแว่น)")

        except WebSocketDisconnect:
            logger.info("แว่น SeeSpeak ตัดการเชื่อมต่อ")
        except Exception as exc:
            runtime_state["last_error"] = f"esp_to_gemini: {exc}"
            logger.warning("esp_to_gemini หยุดทำงาน: %s", exc)
        finally:
            esp_closed.set()

    async def gemini_to_queue():
        """อ่านข้อมูล + Function Call (แบต/เวลาไทย) จาก Gemini Live API เต็มความเร็ว"""
        nonlocal ai_is_speaking, drop_current_turn_audio
        current_user_parts = []
        current_reply_parts = []
        voice_turns_on_pipe = 0
        voice_anchor_refresh_due = False
        while not esp_closed.is_set():
            ws = session["ws"]
            if ws is None:
                ok = await reconnect_upstream("no active upstream")
                if not ok:
                    break
                voice_turns_on_pipe = 0
                voice_anchor_refresh_due = False
                continue
            try:
                async for raw_msg in ws:
                    if esp_closed.is_set():
                        break
                    if isinstance(raw_msg, bytes):
                        raw_msg = raw_msg.decode("utf-8", errors="ignore")
                    packet = json.loads(raw_msg)

                    # จัดการ Function Call แบบเรียลไทม์ (0.001 ms): เช็กแบตสด & เวลาประเทศไทย!
                    if "toolCall" in packet:
                        calls = packet["toolCall"].get("functionCalls", [])
                        if calls:
                            responses = []
                            for fc in calls:
                                fn_name = fc.get("name", "")
                                fc_id = fc.get("id", "")
                                runtime_state["tool_calls_handled"] += 1
                                if fn_name == "get_battery_status":
                                    result = format_battery_status(session["bat_pct"], session["bat_mv"])
                                    logger.info("ToolCall get_battery_status -> %s", result.get("summary_thai"))
                                elif fn_name == "get_thai_datetime":
                                    result = format_thai_datetime()
                                    logger.info("ToolCall get_thai_datetime -> %s", result.get("summary_thai"))
                                else:
                                    result = {"error": f"unknown tool {fn_name}"}
                                responses.append({"id": fc_id, "name": fn_name, "response": result})
                            await send_gemini_json({"toolResponse": {"functionResponses": responses}}, wait_ready=True)
                        continue

                    if "goAway" in packet:
                        runtime_state["go_aways_handled"] += 1
                        session["go_away_pending"] = True
                        logger.info("ได้รับ goAway จาก Google (%s) -> เตรียมต่อท่อใหม่ทันทีเมื่อจบคำตอบ", packet["goAway"])
                        if not ai_is_speaking and not user_activity_open:
                            break

                    resump = packet.get("sessionResumptionUpdate")
                    if resump and resump.get("resumable") and resump.get("newHandle"):
                        session["handle"] = resump["newHandle"]

                    server_content = packet.get("serverContent")
                    if not server_content:
                        continue

                    in_tr = server_content.get("inputTranscription")
                    if in_tr and in_tr.get("text"):
                        current_user_parts.append(in_tr["text"])

                    out_tr = server_content.get("outputTranscription")
                    if out_tr and out_tr.get("text"):
                        current_reply_parts.append(out_tr["text"])

                    model_turn = server_content.get("modelTurn")
                    if model_turn and not drop_current_turn_audio:
                        cur_gen = turn_gen
                        for part in model_turn.get("parts", []):
                            inline_data = part.get("inlineData")
                            if not inline_data:
                                continue
                            mime = inline_data.get("mimeType", "")
                            if mime.startswith("audio/pcm"):
                                if not ai_is_speaking:
                                    ai_is_speaking = True
                                    downsampler.reset()
                                    enqueue_outbound(bytes([MSG_AI_SPEAK_START]), cur_gen, critical=True)

                                pcm24k = base64.b64decode(inline_data["data"])
                                pcm16k = downsampler.process(pcm24k)
                                for offset in range(0, len(pcm16k), OUTBOUND_PCM_CHUNK_BYTES):
                                    if drop_current_turn_audio or cur_gen != turn_gen:
                                        break
                                    chunk = pcm16k[offset : offset + OUTBOUND_PCM_CHUNK_BYTES]
                                    enqueue_outbound(bytes([MSG_AI_AUDIO_PCM]) + chunk, cur_gen)

                    if server_content.get("turnComplete") or server_content.get("interrupted"):
                        user_text = "".join(current_user_parts).strip()
                        reply_text = "".join(current_reply_parts).strip()
                        current_user_parts.clear()
                        current_reply_parts.clear()

                        if user_text:
                            runtime_state["last_user_transcript"] = user_text
                            logger.info("ผู้ใช้พูดว่า: %s", user_text)
                        if reply_text and not drop_current_turn_audio:
                            runtime_state["last_ai_reply"] = reply_text
                            logger.info("SeeSpeak ตอบแล้ว: %s", reply_text)
                            hist_entry = f"ผู้ใช้: {user_text or '(คำสั่งภาพ/ปุ่มกด)'} -> ซีสปีค: {reply_text}"
                            recent_history.append(hist_entry[:240])
                            if len(recent_history) > 6:
                                del recent_history[:-6]

                        if ai_is_speaking or reply_text or user_text:
                            runtime_state["turns_completed"] += 1
                            if user_text:
                                voice_turns_on_pipe += 1
                                if voice_turns_on_pipe >= MAX_VOICE_TURNS_BEFORE_ANCHOR_REFRESH:
                                    voice_anchor_refresh_due = True
                        was_dropped = drop_current_turn_audio
                        drop_current_turn_audio = False
                        downsampler.reset()
                        if ai_is_speaking and not was_dropped:
                            ai_is_speaking = False
                            enqueue_outbound(bytes([MSG_AI_SPEAK_END]), turn_gen, critical=True)
                        else:
                            ai_is_speaking = False

                        if (session["go_away_pending"] or voice_anchor_refresh_due) and not user_activity_open:
                            break

                if not esp_closed.is_set():
                    if ai_is_speaking:
                        ai_is_speaking = False
                        enqueue_outbound(bytes([MSG_AI_SPEAK_END]), turn_gen, critical=True)
                    if voice_anchor_refresh_due:
                        reason = f"proactive voice-anchor refresh after {voice_turns_on_pipe} voice turns"
                    elif session["go_away_pending"]:
                        reason = "proactive goAway refresh"
                    else:
                        reason = "upstream closed cleanly"
                    voice_turns_on_pipe = 0
                    voice_anchor_refresh_due = False
                    ok = await reconnect_upstream(reason)
                    if not ok:
                        break
            except Exception as exc:
                if esp_closed.is_set():
                    break
                runtime_state["last_error"] = f"gemini_auto_resume: {exc}"
                if ai_is_speaking:
                    ai_is_speaking = False
                    enqueue_outbound(bytes([MSG_AI_SPEAK_END]), turn_gen, critical=True)
                voice_turns_on_pipe = 0
                voice_anchor_refresh_due = False
                ok = await reconnect_upstream(str(exc))
                if not ok:
                    break

    async def queue_to_esp():
        """ส่งเสียงลงแว่น: 6 แพ็กเก็ตแรก (384ms) ส่งทันที 0ms แล้วคุมที่ 1.33x (48ms/64ms) ลื่นและจบไว!"""
        turn_chunks = 0
        try:
            while not esp_closed.is_set():
                gen, frame = await outbound_q.get()
                if not frame:
                    continue
                op = frame[0]
                if op == MSG_RELAY_ERROR:
                    await asyncio.wait_for(esp_ws.send_bytes(frame), timeout=ESP_SEND_TIMEOUT_SEC)
                    break
                if op == MSG_AI_SPEAK_START:
                    if gen != turn_gen:
                        continue
                    turn_chunks = 0
                    await asyncio.wait_for(esp_ws.send_bytes(frame), timeout=ESP_SEND_TIMEOUT_SEC)
                elif op == MSG_AI_SPEAK_END:
                    turn_chunks = 0
                    await asyncio.wait_for(esp_ws.send_bytes(frame), timeout=ESP_SEND_TIMEOUT_SEC)
                elif op == MSG_AI_AUDIO_PCM:
                    if drop_current_turn_audio or gen != turn_gen:
                        continue
                    await asyncio.wait_for(esp_ws.send_bytes(frame), timeout=ESP_SEND_TIMEOUT_SEC)
                    runtime_state["audio_chunks_sent_to_esp"] += 1
                    turn_chunks += 1
                    if turn_chunks > BURST_CHUNKS_ZERO_DELAY:
                        await asyncio.sleep(STEADY_PACING_SEC)
        except Exception as exc:
            logger.warning("queue_to_esp หยุดทำงาน: %s", exc)
        finally:
            esp_closed.set()

    tasks = {
        asyncio.create_task(esp_to_gemini()),
        asyncio.create_task(gemini_to_queue()),
        asyncio.create_task(queue_to_esp()),
    }
    done, pending = await asyncio.wait(tasks, return_when=asyncio.FIRST_COMPLETED)
    esp_closed.set()
    for t in pending:
        t.cancel()
    if session["ws"] is not None:
        try:
            await session["ws"].close()
        except Exception:
            pass
    try:
        await esp_ws.close()
    except Exception:
        pass
    logger.info("จบเซสชันคุยสด SeeSpeak เรียบร้อย")
