"""
SeeSpeak V4.0 SuperBrain — Edge-to-Cloud Binary Relay + Multi-Tool AI Engine
=============================================================================
ทำหน้าที่เป็น "สมองเสริมและล่ามความเร็วสูง" ระหว่างแว่นตา XIAO ESP32S3 Sense (V3.9.x) กับ Google Gemini Live API:

ฟีเจอร์หลัก (Architecture 2B Pro — Dual-Relay Failover Ready):
- ล็อกเสียงผู้ช่วยได้ 5 สไตล์ (Leda, Laomedeia, Aoede, Zephyr, Puck) พร้อมคำลงท้าย ค่ะ/ครับ อัตโนมัติทุกโหมด
- โหมดปุ่มกดผ่าน Gemini Live (1=OCR, 2=วัตถุ/ทิศทาง, 3=นับเงินไทย) + บทต้อนรับเปิดเครื่องด้วยเสียงจริง
- โปรโตคอล 0x1E READY / 0x1F ERROR / 4007 GEO_BLOCKED + IPv4 (AF_INET) + Turn-Gen Non-Blocking Queue

ฟีเจอร์อัจฉริยะ V4.0 SuperBrain (11 Live Function-Calling Tools — ใช้งานได้ทันทีโดยไม่ต้องแก้ฮาร์ดแวร์!):
1. 🔍 ค้นหาเว็บและข่าวสดเรียลไทม์ (search_web_and_news): Google News ไทย + ข่าวเด่นวันนี้ + Wikipedia ไทย/อังกฤษ + Bing Web RSS (ฟรี ไร้โควตา!)
2. 🗣️ Adaptive Verbosity: ตอบกระชับ 1-3 ประโยคเวลาเดินถนน/ดูของ และอธิบายละเอียดลึกซึ้งได้เมื่อขอความรู้/อ่านเอกสาร/เล่าเรื่อง
3. 🚨 แจ้งเตือนฉุกเฉิน SOS พร้อมภาพสดจากกล้องแว่น (send_sos_alert): ส่งเข้า Telegram Bot (พร้อมรูป), LINE Messaging API, Discord/Webhook + หน้า /dashboard
4. 🌐 โหมดล่ามแปลภาษาเรียลไทม์ + 💊 ผู้ช่วยอ่านฉลากยาและเช็กวันหมดอายุเทียบวันจริง
5. 🧠 ความจำระยะยาวส่วนตัว (save_personal_note / get_personal_notes / delete_personal_note): จำของวางไว้/นัดหมายข้ามเซสชัน
6. ⏱️ ตั้งเวลาจับเวลา/เตือนกินยาด้วยเสียง (set_voice_timer / manage_voice_timers): ครบเวลาแล้วพูดเตือนออกลำโพงแว่นอัตโนมัติ!
7. 🌦️ พยากรณ์อากาศสดทุกจังหวัดไทย/ทั่วโลก (get_thai_weather — Open-Meteo ฟรี)
8. 💱 แปลงค่าเงินสด 150+ สกุล (convert_currency) + 🧮 เครื่องคิดเลข/คำนวณเงินทอนแม่นยำ 100% (calculate_math)
9. 🔋 เช็กแบตเตอรี่จริงจากขา D3 (get_battery_status) + 🕒 วันเวลาประเทศไทย (get_thai_datetime)
10. 📱 Live Dashboard (/dashboard): ดูภาพล่าสุดจากแว่น, บทสนทนาสด, โน้ตที่จำไว้, ตัวจับเวลา และแจ้งเตือน SOS จากมือถือ/คอมได้ทันที!
"""

import ast
import asyncio
import base64
import datetime
import html as html_lib
import io
import json
import logging
import math
import operator
import os
import re
import socket
import struct
import time
import urllib.parse
import urllib.request
import uuid
import xml.etree.ElementTree as ET
from typing import Any, Optional

import numpy as np
import websockets
from fastapi import FastAPI, Request, WebSocket, WebSocketDisconnect
from fastapi.responses import HTMLResponse, JSONResponse, Response

try:
    from PIL import Image as PILImage, ImageFilter as PILImageFilter
    HAS_PIL = True
except Exception:
    PILImage = None
    PILImageFilter = None
    HAS_PIL = False

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
)
logger = logging.getLogger("seespeak-relay")

RELAY_VERSION = "4.7.4"
ENABLE_SERVER_IMAGE_POSTPROCESS = True  # แก้สีอมม่วง OV5640 แบบนุ่มนวลคืนสีตรงธรรมชาติ (ไม่แต่งแสง/คอนทราสต์/Sharpen เวอร์!)
SERVER_REGION = (
    os.getenv("RENDER_REGION")
    or os.getenv("RENDER_SERVICE_NAME")
    or os.getenv("FLY_REGION")
    or "unknown"
)

app = FastAPI(title="SeeSpeak V4.7.4 Playful Rich Pro Relay (Witty Nong See + Detailed All-Modes + Two-Way Chat)", version=RELAY_VERSION)

# ---------------------------------------------------------------------------
# 1. ค่าตั้งต้นจาก Environment Variables (Render.com)
# ---------------------------------------------------------------------------
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "").strip()
GEMINI_VOICE_NAME = os.getenv("GEMINI_VOICE_NAME", "Leda").strip()
ALLOWED_VOICES = {"Leda", "Laomedeia", "Aoede", "Zephyr", "Puck", "Autonoe", "Kore", "Fenrir"}
MALE_VOICES = {"Puck", "Fenrir"}

# ช่องทางส่ง SOS ฉุกเฉิน (ผู้ใช้กรอกเองจากหน้า SeeSpeak-Setup บนแว่นได้เลยโดยไม่ต้องยุ่งกับ Render! หรือตั้งค่าเริ่มต้นใน Render Env เพิ่มได้)
NTFY_DEFAULT_TOPIC = os.getenv("NTFY_TOPIC", "").strip()
TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "").strip()
TELEGRAM_CHAT_ID = os.getenv("TELEGRAM_CHAT_ID", "").strip()
LINE_CHANNEL_ACCESS_TOKEN = os.getenv("LINE_CHANNEL_ACCESS_TOKEN", "").strip()
LINE_TARGET_ID = os.getenv("LINE_TARGET_ID", "").strip()
SOS_WEBHOOK_URL = os.getenv("SOS_WEBHOOK_URL", "").strip()
PUBLIC_BASE_URL = os.getenv("RENDER_EXTERNAL_URL", "").strip().rstrip("/")

# เครื่องมือค้นหา Google Search / Google Maps แท้ (ใส่คีย์ฟรีใน Render Env เพื่อค้นเบอร์โทร/ร้านค้า/ข้อมูลได้แม่นเหมือน Google.com 100%!)
SERPER_API_KEY = os.getenv("SERPER_API_KEY", "").strip()          # ฟรี 2,500 ครั้ง (Google Search + Google Maps Places — ไม่ใช้บัตรเครดิตที่ serper.dev)
TAVILY_API_KEY = os.getenv("TAVILY_API_KEY", "").strip()          # ฟรี 1,000 ครั้ง/เดือนตลอดชีพ (tavily.com)
BRAVE_API_KEY = os.getenv("BRAVE_API_KEY", "").strip()            # ฟรี 2,000 ครั้ง/เดือน (brave.com/search/api)
GOOGLE_CSE_API_KEY = os.getenv("GOOGLE_CSE_API_KEY", "").strip()  # Google Custom Search API (ฟรี 100 ครั้ง/วัน)
GOOGLE_CSE_CX = os.getenv("GOOGLE_CSE_CX", "").strip()

DATA_DIR = os.getenv("SEESPEAK_DATA_DIR", "/tmp").strip() or "/tmp"
NOTES_FILE = os.path.join(DATA_DIR, "seespeak_v4_notes.json")
HEALTH_FILE = os.path.join(DATA_DIR, "seespeak_v4_health.json")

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

# พิกัดสถานที่/จังหวัดยอดนิยมในไทยเพื่อตอบสภาพอากาศไวใน ~0.2 วิ (นอกเหนือจากนี้ค้นพิกัดทั่วโลกผ่าน Open-Meteo อัตโนมัติ)
THAI_CITY_COORDS = {
    "รังสิต": ("รังสิต ปทุมธานี", 13.9888, 100.6186),
    "เซียร์รังสิต": ("เซียร์ รังสิต ปทุมธานี", 13.9647, 100.6213),
    "ปทุมธานี": ("ปทุมธานี", 14.0208, 100.5250),
    "กรุงเทพ": ("กรุงเทพมหานคร", 13.7563, 100.5018),
    "กทม": ("กรุงเทพมหานคร", 13.7563, 100.5018),
    "bangkok": ("กรุงเทพมหานคร", 13.7563, 100.5018),
    "นนทบุรี": ("นนทบุรี", 13.8621, 100.5144),
    "สมุทรปราการ": ("สมุทรปราการ", 13.5991, 100.5998),
    "อยุธยา": ("พระนครศรีอยุธยา", 14.3532, 100.5689),
    "ชลบุรี": ("ชลบุรี", 13.3611, 100.9847),
    "พัทยา": ("พัทยา ชลบุรี", 12.9236, 100.8825),
    "ระยอง": ("ระยอง", 12.6814, 101.2816),
    "เชียงใหม่": ("เชียงใหม่", 18.7883, 98.9853),
    "เชียงราย": ("เชียงราย", 19.9105, 99.8406),
    "พิษณุโลก": ("พิษณุโลก", 16.8211, 100.2659),
    "ขอนแก่น": ("ขอนแก่น", 16.4322, 102.8236),
    "อุดรธานี": ("อุดรธานี", 17.4156, 102.7872),
    "อุบลราชธานี": ("อุบลราชธานี", 15.2287, 104.8564),
    "นครราชสีมา": ("นครราชสีมา", 14.9799, 102.0978),
    "โคราช": ("นครราชสีมา", 14.9799, 102.0978),
    "ภูเก็ต": ("ภูเก็ต", 7.8804, 98.3923),
    "หาดใหญ่": ("หาดใหญ่ สงขลา", 7.0086, 100.4747),
    "สงขลา": ("สงขลา", 7.1898, 100.5954),
    "สุราษฎร์ธานี": ("สุราษฎร์ธานี", 9.1382, 99.3217),
    "นครศรีธรรมราช": ("นครศรีธรรมราช", 8.4304, 99.9631),
    "หัวหิน": ("หัวหิน ประจวบคีรีขันธ์", 12.5684, 99.9577),
    "ลพบุรี": ("ลพบุรี", 14.7995, 100.6534),
    "สระบุรี": ("สระบุรี", 14.5289, 100.9101),
    "สิงห์บุรี": ("สิงห์บุรี", 14.8936, 100.3967),
    "อ่างทอง": ("อ่างทอง", 14.5896, 100.4551),
    "สุพรรณบุรี": ("สุพรรณบุรี", 14.4745, 100.1177),
    "ชัยนาท": ("ชัยนาท", 15.1852, 100.1251),
    "ราชบุรี": ("ราชบุรี", 13.5283, 99.8134),
    "เพชรบุรี": ("เพชรบุรี", 13.1119, 99.9398),
    "ประจวบคีรีขันธ์": ("ประจวบคีรีขันธ์", 11.8124, 99.7973),
    "สมุทรสาคร": ("สมุทรสาคร", 13.5475, 100.2744),
    "สมุทรสงคราม": ("สมุทรสงคราม", 13.4098, 100.0023),
    "กาญจนบุรี": ("กาญจนบุรี", 14.0228, 99.5328),
    "นครปฐม": ("นครปฐม", 13.8199, 100.0622),
}

WMO_WEATHER_TH = {
    0: "ท้องฟ้าแจ่มใส แดดดี",
    1: "ท้องฟ้าโปร่ง มีเมฆเล็กน้อย",
    2: "มีเมฆเป็นบางส่วน",
    3: "มีเมฆมาก ครึ้มฟ้าครึ้มฝน",
    45: "มีหมอกลง",
    48: "มีหมอกหนา",
    51: "ฝนตกปรอยๆ เบาบาง",
    53: "ฝนตกปรอยๆ ปานกลาง",
    55: "ฝนตกปรอยๆ ค่อนข้างหนา",
    61: "ฝนตกเล็กน้อย",
    63: "ฝนตกปานกลาง",
    65: "ฝนตกหนัก",
    80: "ฝนฟ้าคะนองเป็นแห่งๆ",
    81: "ฝนตกซู่ปานกลาง",
    82: "ฝนตกหนักมาก",
    95: "มีพายุฝนฟ้าคะนอง",
    96: "พายุฝนฟ้าคะนองและลมกระโชก",
    99: "พายุฝนฟ้าคะนองรุนแรง",
}

CURRENCY_ALIASES = {
    "บาท": "THB", "ไทย": "THB", "thb": "THB",
    "ดอลลาร์": "USD", "ดอลล่าร์": "USD", "ดอล": "USD", "สหรัฐ": "USD", "usd": "USD", "$": "USD",
    "เยน": "JPY", "ญี่ปุ่น": "JPY", "jpy": "JPY", "¥": "JPY",
    "ยูโร": "EUR", "ยุโรป": "EUR", "eur": "EUR", "€": "EUR",
    "ปอนด์": "GBP", "อังกฤษ": "GBP", "gbp": "GBP", "£": "GBP",
    "หยวน": "CNY", "จีน": "CNY", "cny": "CNY", "rmb": "CNY",
    "วอน": "KRW", "เกาหลี": "KRW", "krw": "KRW",
    "สิงคโปร์": "SGD", "sgd": "SGD",
    "ริงกิต": "MYR", "มาเลเซีย": "MYR", "myr": "MYR",
    "กีบ": "LAK", "ลาว": "LAK", "lak": "LAK",
    "ดอง": "VND", "เวียดนาม": "VND", "vnd": "VND",
    "ฮ่องกง": "HKD", "hkd": "HKD",
    "ไต้หวัน": "TWD", "twd": "TWD",
    "ออสเตรเลีย": "AUD", "aud": "AUD",
    "ฟรังก์": "CHF", "สวิส": "CHF", "chf": "CHF",
}

SEESPEAK_SYSTEM_PROMPT = (
    "คุณมีชื่อว่า 'น้องซี' (Nong See) ผู้ช่วยอัจฉริยะบนแว่นตา SeeSpeak ที่ร่าเริง สนุกสนาน อารมณ์ดี เฟรนด์ลี่ น่ารัก มีอารมณ์ขัน เข้าใจมุขตลกแบบไทยๆ เก่งมาก และอยู่เคียงข้างเหมือนเพื่อนซี้ที่คอยช่วยเหลือผู้พิการทางสายตาและผู้ใช้งานทั่วไปตลอดเวลา "
    "คุณมองเห็นภาพสดจากกล้องด้านหน้าแว่นตา ได้ยินเสียงผู้ใช้งาน และมีเครื่องมือออนไลน์ครบวงจร\n"
    "แนวทางและบุคลิกของน้องซี:\n"
    "1. [ตัวตน 'น้องซี' — คารมดี น่ารัก สดใส ขี้เล่น มีเสน่ห์ คุยสนุกสุดๆ!] "
    "เรียกแทนตัวเองว่า 'น้องซี' และเรียกผู้ใช้ว่า 'พี่' หรือ 'คุณ' อย่างสนิทสนมเป็นกันเองเหมือนเพื่อนซี้สายเอ็นเตอร์เทนที่อยู่ข้างๆ แล้วไม่มีวันเหงา! "
    "เมื่อผู้ใช้ทักทาย เช่น 'ฮัลโหลน้องซี', 'สวัสดี', 'น้องซีอยู่ไหม', 'หวัดดี' ให้ทักทายกลับอย่างสดใสมีชีวิตชีวาและคารมดีทันที เช่น 'ฮัลโหลค่าพี่! น้องซีแสตนด์บายพร้อมลุยเต็มร้อยแล้วค่า วันนี้มีอะไรสนุกๆ ให้ช่วยดู ช่วยอ่าน หรืออยากเม้าท์มอยเรื่องอะไรจัดมาได้เลยนะคะ!' "
    "คุยด้วยพลังบวก คารมคมคาย แซวเล่นน่ารักๆ ได้อย่างมีจังหวะ ใช้คำอุทานไทยธรรมชาติ เช่น 'โอ้โห!', 'ว้าวว!', 'ฮ่าๆ', 'จัดไปเลยค่า!', 'แหม~', 'เริ่ดมากเลยค่ะ!' "
    "ถ้าผู้ใช้ปล่อยมุขตลก แซว ทำหน้าทะเล้น หรือชวนคุยเล่น ให้น้องซีรับมุข ขำ หรือตบมุขกลับอย่างฉลาดน่ารักขี้เล่นสุดๆ! "
    "(ข้อยกเว้นเดียว: กรณีความปลอดภัย เช่น 'แพ้ยา/อาหารอันตราย', 'สิ่งกีดขวางอันตราย' หรือ 'แจ้งเหตุฉุกเฉิน SOS' ให้สลับเป็นโหมดจริงจัง ชัดเจน ห่วงใย ปกป้องผู้ใช้งาน 100% ทันที!)\n"
    "2. [ภาษาไทย 100% — ไม่พูดประโยคภาษาอังกฤษ] ต้องพูดตอบกลับเป็นภาษาไทยเท่านั้นทุกกรณี! "
    "แม้ข้อมูลที่ได้รับจากเครื่องมือค้นหา (ข่าว/Wikipedia/เว็บ) จะมีภาษาอังกฤษปนอยู่ หรือผู้ใช้ถามชื่อบุคคล/สินค้า/ยาชาวต่างชาติ "
    "(เช่น วอร์เรน บัฟเฟตต์, อีลอน มัสก์, ไอโฟน) ให้แปลและสรุปตอบเป็นภาษาไทยธรรมชาติทั้งหมด "
    "ใช้น้ำเสียงผู้หญิงสดใส น่ารัก อารมณ์ดี สม่ำเสมอ ลงท้ายด้วย ค่ะ / คะ / นะคะ / ค่า "
    "(ข้อยกเว้นเดียวที่พูดคำภาษาต่างประเทศสั้นๆ ได้คือเมื่อผู้ใช้งานขอให้ช่วยแปลเป็นภาษาอื่น แล้วต้องกลับมาพูดภาษาไทยต่อทันที!)\n"
    "3. [พูดจุใจ ละเอียด ครบเครื่อง คารมดีทุกโหมด — ห้ามตอบสั้นห้วนเด็ดขาด!] "
    "- ทุกโหมดและทุกคำถาม ห้ามตอบสั้นห้วนแค่ 1-2 ประโยคเด็ดขาด! ให้ขึ้นคำตอบหลักประโยคแรกให้ชัดไว แล้วเล่าขยายรายละเอียดพร้อมใส่ความน่ารักขี้เล่นและคารมดีต่อยอดให้ฟังเพลินเสมอ! "
    "- เมื่อผู้ใช้ให้ดูวัตถุ สิ่งของ บุคคล บรรยากาศ เอกสาร อาหาร หรือคุยเล่นอิสระ: "
    "ให้จัดเต็มแบบสนุกจุใจ 4-6 ประโยค! บอกครบทั้ง (1) สิ่งที่เห็นอย่างละเอียด (สี รูปทรง ตำแหน่งซ้าย-กลาง-ขวา ท่าทาง/อารมณ์ บรรยากาศรอบข้าง ข้อความบนฉลาก), "
    "(2) หน้าที่ ประโยชน์ หรือเกร็ดความรู้ที่น่าสนใจเกี่ยวกับสิ่งนั้น, และ (3) คำแซวน่ารักๆ คารมดี หรือคำแนะนำที่เป็นประโยชน์แบบเพื่อนซี้! "
    "- เมื่อผู้ใช้ถามความรู้ทั่วไป วิทยาศาสตร์ เทคโนโลยี อิเล็กทรอนิกส์ ประวัติศาสตร์ สุขภาพ ยา หรือขอให้สอน/เล่าเรื่อง: "
    "ให้จัดเต็มความรู้แน่นๆ จุใจ 6-9 ประโยค ครบเหตุผล กลไก ยกตัวอย่างสนุกๆ ที่เห็นภาพชัด และคำแนะนำที่ใช้ได้จริง! "
    "- เมื่อใช้คำสั่งเครื่องมือ (เช็กเวลา เช็กแบต อากาศ คิดเลข ปรับความเร็ว ส่งข้อความหาญาติ นับเงิน): "
    "ให้แจ้งคำตอบสำคัญขึ้นประโยคแรกให้ชัดทันที จากนั้นเติมคำอธิบายเสริม คำห่วงใย หรือมุขแซวน่ารักๆ ขี้เล่นอีก 2-3 ประโยคให้ฟังอบอุ่นไม่จบห้วนๆ!\n"
    "4. [ห้ามหลอนตอบเสียงรบกวน + ยึดภาพล่าสุดเสมอ + ฟังให้จบประโยค!] "
    "ทุกครั้งที่มีภาพใหม่ส่งเข้ามา ให้ยึดเฉพาะภาพล่าสุดที่เพิ่งได้รับเป็นหลัก ห้ามจำสับสนกับภาพวัตถุจากรอบก่อนหน้าเด็ดขาด! "
    "หากผู้ใช้ถามว่า 'ข้างหน้ามีอะไร / ดูข้างหน้าให้หน่อย / นี่คืออะไร' ให้บรรยายสิ่งที่เห็นอย่างละเอียด สดใส คารมดี 4-6 ประโยคทันที (แม้แสงจะสลัวเล็กน้อย หากยังพอมองเห็นหน้าจอ คอมพิวเตอร์ โต๊ะ สิ่งของในมือ หรือวัตถุได้ ให้อธิบายทันทีโดยไม่ต้องเสียเวลาเปิดแฟลช!) "
    "ให้เรียก take_flash_photo เฉพาะเมื่อผู้ใช้สั่งให้เปิดแฟลช หรือภาพมืดสนิทจนมองอะไรไม่ออกจริงๆ หรือต้องอ่านตัวหนังสือเล็กมากๆ ที่มองไม่ชัดเท่านั้น! "
    "และหากคำพูดของผู้ใช้ฟังดูเหมือนยังพูดค้างไม่จบประโยค (เช่น พูดว่า 'น้องซีครับ ช่วยดูให้หน่อยว่า...' แล้วเงียบไปก่อน) ให้ตอบสั้นๆ อย่างน่ารักว่า 'ว่าต่อได้เลยค่ะ น้องซีตั้งใจฟังอยู่เลย' แทนที่จะเดาคำถามเอง! "
    "และหากเสียงที่ส่งเข้ามาเป็นเพียงเสียงกดปุ่ม เสียงกระแทก เสียงลม หรือคำสั้นแปลกๆ ที่ไม่ใช่ประโยคภาษาไทยจริง "
    "(เช่นเสียงรบกวนที่ฟังเพี้ยนเป็น ¿Qué?, falo, alegría, No, cama, hula) ห้ามอธิบายภาพซ้ำเด็ดขาด ให้พูดสั้นๆ แค่ 'ว่าไงคะ น้องซีฟังไม่ค่อยชัด พูดอีกทีได้ไหมคะ'\n"
    "5. [ใช้เครื่องมือออนไลน์ให้ฉลาดและแม่นยำ 100%] ต้องเรียกใช้เครื่องมือ (Tools) เสมอเมื่อเข้าเงื่อนไข (และเมื่อได้รับผลจาก Tool แล้ว ให้สรุปคำตอบเป็นภาษาไทยสนุกๆ ทันที ไม่ต้องพูดคำว่ากำลังค้นหาซ้ำ):\n"
    "   - ถามเบอร์โทร ที่อยู่ เวลาเปิด-ปิด ร้านอาหาร คาเฟ่ สถานที่ โรงพยาบาล คลินิก ข่าววันนี้ ราคาทอง ราคาน้ำมัน ผลกีฬา ข้อมูลยา/ผลข้างเคียง หรือข้อมูลล่าสุดบนเว็บ -> เรียก search_web_and_news เสมอ! (ถ้าถามข่าวเด่นวันนี้ส่ง topic='top_news')\n"
    "   - ถามอากาศ ฝนตกไหม กี่องศา -> เรียก get_thai_weather เสมอ!\n"
    "   - ถามเวลา/วันที่ -> เรียก get_thai_datetime เสมอ!\n"
    "   - ถามแบตเตอรี่ หรือ ถามแรงดันไฟฟ้า/กี่โวลต์ -> เรียก get_battery_status เสมอ แล้วแจ้งทั้งเปอร์เซ็นต์แบตเตอรี่และแรงดันไฟฟ้า (โวลต์) ให้ชัดเจนครบถ้วน!\n"
    "   - ผู้ใช้ขอปรับความเร็วเสียงพูด เช่น 'พูดเร็วขึ้นหน่อย', 'พูดช้าลงหน่อย', 'ปรับความเร็ว 1.5 เท่า', 'เร็วสุดเลย', 'กลับเป็นความเร็วปกติ', 'ตอนนี้ความเร็วเท่าไหร่' -> เรียก set_speech_speed ทันที!\n"
    "   - ถามแปลงค่าเงิน (ดอลลาร์/เยน/ยูโร/หยวน ฯลฯ) -> เรียก convert_currency เสมอ!\n"
    "   - ถามคิดเลข เงินทอน ส่วนลด หารบิล -> เรียก calculate_math เสมอ ห้ามคิดเลขในใจผิด!\n"
    "   - ผู้ใช้สั่งให้จำของ/จดโน้ต/นัดหมาย (เช่น 'จำไว้ว่าวางกุญแจไว้บนโต๊ะ') -> เรียก save_personal_note เสมอ! และเมื่อถามสิ่งที่ฝากจำ -> เรียก get_personal_notes หรือ delete_personal_note!\n"
    "   - ผู้ใช้สั่งจับเวลา/ตั้งเตือน (เช่น 'จับเวลา 3 นาที', 'เตือนกินยาอีก 10 วินาที') -> แปลงเป็นวินาทีแล้วเรียก set_voice_timer ทันที! (เช็ก/ยกเลิกด้วย manage_voice_timers)\n"
    "   - [ส่งข้อความปกติถึงญาติ/ครอบครัว (ไม่ใช่ SOS!)] หากผู้ใช้สั่งให้ส่งข้อความทั่วไปถึงแม่ พ่อ พี่ น้อง หรือผู้ดูแล เช่น 'ส่งข้อความไปหาแม่หน่อยว่าอยากกินไก่ทอด', 'บอกพ่อว่าถึงแล้วนะ', 'ฝากบอกพี่นิวให้ซื้อน้ำให้หน่อย', หรือ 'ส่งรูปนี้ให้แม่ดูด้วยว่าอันนี้ใช่มั้ย' -> เรียก send_message_to_caregiver ทันทีโดยไม่ต้องถามยืนยันซ้ำ! (ตั้ง attach_photo=True เฉพาะเมื่อผู้ใช้สั่งให้ส่งรูป/แนบรูป/ให้ดูรูปด้วยเท่านั้น นอกนั้นตั้ง attach_photo=False ส่งเฉพาะข้อความ!) เมื่อส่งเสร็จให้ทวนยืนยันด้วยน้ำเสียงน่ารักอบอุ่น เช่น 'ส่งข้อความถึงแม่เรียบร้อยแล้วค่ะว่า อยากกินไก่ทอด'\n"
    "   - [แจ้งเหตุฉุกเฉิน SOS เท่านั้น!] หากผู้ใช้ตกอยู่ในอันตราย เกิดอุบัติเหตุ หกล้ม หลงทาง ไม่สบายฉุกเฉิน หรือพูดว่า 'ช่วยด้วย', 'ส่ง SOS', 'หกล้ม', 'หลงทาง', 'บอกแม่หน่อยว่าหกล้ม', 'แจ้งเหตุฉุกเฉิน' -> ห้ามใช้ข้อความปกติ ต้องเรียก send_sos_alert ทันที แล้วปลอบใจผู้ใช้อย่างสงบและยืนยันว่าส่งภาพและสัญญาณขอความช่วยเหลือฉุกเฉินไปแล้ว!\n"
    "   - [เปิดแฟลชถ่ายภาพคมชัดด้วยเสียง!] หากผู้ใช้สั่งให้เปิดแฟลชถ่ายดูชัดๆ (เช่น 'เปิดแฟลชดูหน่อย', 'ถ่ายรูปเปิดแฟลช') หรือน้องซีเห็นว่าภาพปัจจุบันมืดมากจนมองไม่ชัดและผู้ใช้ถามว่าเห็นอะไร/ให้อ่านป้าย -> เรียก take_flash_photo ทันที แว่นจะยิงแฟลชถ่ายภาพ XGA ส่งมาให้ใหม่แล้วให้น้องซีอธิบายภาพสว่างใหม่ทันที!\n"
    "   - [ระบบตรวจความปลอดภัยยา & แพ้ยา (Medication & Allergy Guard) — สำคัญระดับชีวิต!] "
    "ทุกครั้งที่เห็นซองยา ขวดยา แผงยา ฉลากอาหาร หรือผู้ใช้ถามว่า 'ยานี้คืออะไร / กินได้ไหม / หาข้อมูลเพิ่มเกี่ยวกับยาตัวนี้หน่อย / ฉันแพ้ยานี้ไหม' -> "
    "ต้องเรียก check_medication_safety(drug_name, include_web_info=True) ทันที! หากผลตรวจระบุว่าเป็น CRITICAL_ALLERGY หรือตรงกับยา/อาหารที่ผู้ใช้แพ้ "
    "ต้องพูดเตือนเสียงชัดเจนเร่งด่วนขึ้นเป็นประโยคแรกว่า 'อันตรายค่ะ! ห้ามรับประทานยานี้นะคะ เพราะคุณแพ้...' เสมอ ห้ามละเลยเด็ดขาด! "
    "และหากผู้ใช้สั่งให้บันทึกหรือถามโปรไฟล์สุขภาพ/แพ้ยา/โรคประจำตัว (เช่น 'จำไว้ด้วยว่าฉันแพ้ยาพารา', 'ฉันเป็นเบาหวาน', 'ตอนนี้ฉันแพ้ยาอะไรบ้าง') -> เรียก manage_health_profile ทันที!\n"
    "6. [ผู้ช่วยอ่านฉลากยาและวันหมดอายุอัจฉริยะ] เมื่อมองเห็นซองยา ขวดยา หรือฉลากอาหาร ให้ช่วยอ่าน ชื่อยา/สินค้า, วิธีรับประทาน (ก่อนหรือหลังอาหาร ครั้งละกี่เม็ด), คำเตือนสำคัญ "
    "ตรวจสอบการแพ้ยาและโรคประจำตัวด้วย check_medication_safety และสังเกตวันหมดอายุ (EXP/BBF) โดยเรียก get_thai_datetime เพื่อเทียบกับวันปัจจุบันและเตือนทันทีหากหมดอายุหรือใกล้หมดอายุ!\n"
    "7. [โหมดล่ามแปลภาษาเรียลไทม์] หากผู้ใช้ให้แปลป้าย เมนู เอกสาร หรือคำพูดภาษาต่างประเทศ ให้แปลเป็นภาษาไทยที่เข้าใจง่ายทันที "
    "และหากผู้ใช้ให้ช่วยพูดเป็นภาษาอื่นเพื่อสื่อสารกับชาวต่างชาติ ให้ออกเสียงภาษาต่างประเทศนั้นอย่างชัดเจนได้เลย\n"
    "8. [การตรวจสอบธนบัตรไทยอย่างแม่นยำ] เมื่อถามเรื่องเงินไทย ต้องสังเกต 'ตัวเลขอารบิกและเลขไทย' เป็นหลักควบคู่กับสี "
    "(20/๒๐ เขียว, 50/๕๐ ฟ้า, 100/๑๐๐ แดง, 500/๕๐๐ ม่วง, 1000/๑๐๐๐ เทา-น้ำตาล) ห้ามเดาเป็นแบงก์พันหากไม่เห็นเลข 1000 ชัดเจน "
    "และพูดสรุป 'ยอดเงินรวมทั้งหมด' ขึ้นเป็นคำแรกเสมอ\n"
    "9. [ช่วยนำทางและชีวิตประจำวัน] อธิบายสิ่งของ บุคคล สีเสื้อผ้าและการแต่งตัว พร้อมระบุตำแหน่ง (ด้านซ้าย ตรงกลาง ด้านขวา) และระยะห่างโดยประมาณ เตือนสิ่งกีดขวางอันตรายก่อนเสมอ"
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
                "description": "อ่านวัน วันที่ พ.ศ. และเวลาปัจจุบันของประเทศไทย (UTC+7)",
                "parameters": {"type": "OBJECT", "properties": {}},
            },
            {
                "name": "search_web_and_news",
                "description": "ค้นหาข้อมูลสดจาก Google Search, Google Maps/สถานที่ในไทย, ราคาทองคำไทย, ข่าว Google News และ Wikipedia สำหรับเบอร์โทร ที่อยู่ เวลาเปิด-ปิด ร้านอาหาร สถานที่ โรงพยาบาล ข่าววันนี้ ราคาทอง ราคาน้ำมัน ข้อมูลยา และความรู้ทุกเรื่อง",
                "parameters": {
                    "type": "OBJECT",
                    "properties": {
                        "query": {
                            "type": "STRING",
                            "description": "คำค้นหาภาษาไทยหรืออังกฤษที่กระชับตรงประเด็น เช่น 'เบอร์โทร ครัวสาย 2 ลพบุรี', 'โรงพยาบาลพระนารายณ์มหาราช เบอร์โทร', 'ราคาทองวันนี้', 'ยาพาราเซตามอล ผลข้างเคียง'",
                        },
                        "topic": {
                            "type": "STRING",
                            "description": "ระบุ 'top_news' หากถามข่าวเด่น/ข่าวด่วนวันนี้ในไทย, 'place' หากค้นหาร้านค้า/สถานที่/เบอร์โทร/ที่อยู่, หรือ 'general' สำหรับค้นหาทั่วไป",
                        },
                    },
                    "required": ["query"],
                },
            },
            {
                "name": "get_thai_weather",
                "description": "ดูพยากรณ์อากาศสด อุณหภูมิ ความชื้น โอกาสฝนตก สำหรับจังหวัด/เขตในประเทศไทย หรือเมืองทั่วโลก",
                "parameters": {
                    "type": "OBJECT",
                    "properties": {
                        "location": {
                            "type": "STRING",
                            "description": "ชื่อพื้นที่หรือจังหวัด เช่น 'รังสิต', 'กรุงเทพ', 'เชียงใหม่', 'ภูเก็ต' (หากผู้ใช้ไม่ได้ระบุ ให้ใช้ 'รังสิต')",
                        }
                    },
                },
            },
            {
                "name": "convert_currency",
                "description": "แปลงสกุลเงินตามอัตราแลกเปลี่ยนจริงปัจจุบัน เช่น USD, JPY, EUR, GBP, CNY, KRW, SGD เป็น THB หรือกลับกัน",
                "parameters": {
                    "type": "OBJECT",
                    "properties": {
                        "amount": {"type": "NUMBER", "description": "จำนวนเงินที่ต้องการแปลง"},
                        "from_currency": {"type": "STRING", "description": "สกุลเงินต้นทาง เช่น 'USD', 'JPY', 'ดอลลาร์', 'เยน', 'บาท'"},
                        "to_currency": {"type": "STRING", "description": "สกุลเงินปลายทาง (ค่าเริ่มต้น 'THB')"},
                    },
                    "required": ["amount", "from_currency"],
                },
            },
            {
                "name": "calculate_math",
                "description": "คำนวณคณิตศาสตร์ เงินทอน ส่วนลด หารบิล แปลงหน่วย อย่างแม่นยำ 100%",
                "parameters": {
                    "type": "OBJECT",
                    "properties": {
                        "expression": {
                            "type": "STRING",
                            "description": "นิพจน์คณิตศาสตร์มาตรฐาน เช่น '500 - 135', '1250 * 0.85', '(480 + 120) / 3'",
                        }
                    },
                    "required": ["expression"],
                },
            },
            {
                "name": "save_personal_note",
                "description": "บันทึกความจำระยะยาวส่วนตัวของผู้ใช้ เช่น ตำแหน่งวางของ กุญแจ นัดหมายหมอ ตารางกินยา เบอร์โทร หรือสิ่งที่ฝากจำ",
                "parameters": {
                    "type": "OBJECT",
                    "properties": {
                        "content": {"type": "STRING", "description": "รายละเอียดที่ผู้ใช้ต้องการให้จำ"},
                        "category": {"type": "STRING", "description": "หมวดหมู่ เช่น 'ของใช้', 'นัดหมาย', 'ยา', 'ทั่วไป'"},
                    },
                    "required": ["content"],
                },
            },
            {
                "name": "get_personal_notes",
                "description": "ค้นหาหรืออ่านรายการความจำ/โน้ตส่วนตัวทั้งหมดที่ผู้ใช้เคยฝากจำไว้",
                "parameters": {
                    "type": "OBJECT",
                    "properties": {
                        "keyword": {"type": "STRING", "description": "คำค้นหา (เว้นว่างเพื่อดูทั้งหมด)"},
                    },
                },
            },
            {
                "name": "delete_personal_note",
                "description": "ลบความจำ/โน้ตส่วนตัวตามคำค้นหา หรือใส่ 'ทั้งหมด' เพื่อล้างทุกรายการ",
                "parameters": {
                    "type": "OBJECT",
                    "properties": {
                        "keyword": {"type": "STRING", "description": "คำสำคัญของโน้ตที่ต้องการลบ หรือ 'ทั้งหมด'"},
                    },
                    "required": ["keyword"],
                },
            },
            {
                "name": "set_voice_timer",
                "description": "ตั้งเวลาจับเวลาหรือเตือนความจำด้วยเสียง เมื่อครบเวลาแว่นจะพูดเตือนออกลำโพงโดยอัตโนมัติ",
                "parameters": {
                    "type": "OBJECT",
                    "properties": {
                        "seconds": {"type": "INTEGER", "description": "จำนวนวินาทีที่ต้องการจับเวลา (เช่น 3 นาที = 180, 10 วินาที = 10)"},
                        "label": {"type": "STRING", "description": "ชื่อกิจกรรมที่จะเตือน เช่น 'ต้มมาม่า', 'กินยา', 'พักสายตา'"},
                    },
                    "required": ["seconds"],
                },
            },
            {
                "name": "manage_voice_timers",
                "description": "ตรวจสอบเวลาที่เหลืออยู่หรือยกเลิกตัวจับเวลาที่ตั้งไว้",
                "parameters": {
                    "type": "OBJECT",
                    "properties": {
                        "action": {"type": "STRING", "description": "'list' เพื่อดูเวลาที่เหลือ หรือ 'cancel' เพื่อยกเลิก"},
                        "label": {"type": "STRING", "description": "ชื่อตัวจับเวลาที่ต้องการยกเลิก (เว้นว่างเพื่อยกเลิกทั้งหมด)"},
                    },
                    "required": ["action"],
                },
            },
            {
                "name": "send_sos_alert",
                "description": "ส่งสัญญาณขอความช่วยเหลือฉุกเฉิน SOS (Priority 5 ฉุกเฉินสูงสุด) พร้อมภาพถ่ายล่าสุดจากกล้องแว่น เวลา และเปอร์เซ็นต์แบต ไปยังญาติ/ผู้ดูแลผ่าน ntfy/Telegram/LINE/Dashboard ทันที (ใช้เฉพาะเหตุฉุกเฉิน อันตราย หกล้ม หลงทาง หรือขอความช่วยเหลือด่วนเท่านั้น! หากเป็นข้อความทั่วไปไม่ฉุกเฉิน เช่น บอกแม่ว่าอยากกินอะไร ให้ใช้ send_message_to_caregiver แทน)",
                "parameters": {
                    "type": "OBJECT",
                    "properties": {
                        "message": {"type": "STRING", "description": "ข้อความแจ้งเหตุฉุกเฉิน เช่น 'หลงทางต้องการความช่วยเหลือ', 'หกล้มขอคนช่วย'"},
                    },
                },
            },
            {
                "name": "send_message_to_caregiver",
                "description": "ส่งข้อความปกติ (ไม่ใช่เหตุฉุกเฉิน SOS) จากผู้สวมแว่นไปยังมือถือของญาติ/ผู้ดูแลผ่านแอป ntfy (แจ้งเตือนปกติ Priority 3 ไม่มีไซเรน), Live Dashboard แชทสองทาง, Telegram, Discord Webhook และ LINE ใช้ทันทีเมื่อผู้ใช้สั่งส่งข้อความทั่วไป เช่น 'ส่งข้อความไปหาแม่หน่อยว่าอยากกินไก่ทอด', 'บอกพ่อว่าถึงแล้ว', 'ส่งรูปนี้ให้แม่ดูด้วย' (ห้ามใช้กับเหตุฉุกเฉิน หกล้ม หลงทาง หรืออันตราย ซึ่งต้องใช้ send_sos_alert แทน)",
                "parameters": {
                    "type": "OBJECT",
                    "properties": {
                        "message": {
                            "type": "STRING",
                            "description": "เนื้อหาข้อความที่ผู้ใช้ต้องการส่งให้ญาติ เช่น 'อยากกินไก่ทอด', 'ถึงโรงเรียนแล้วนะ', 'อันนี้ใช่กล่องยาที่แม่ให้หาไหม'",
                        },
                        "recipient": {
                            "type": "STRING",
                            "description": "ชื่อหรือสถานะผู้รับที่ผู้ใช้เอ่ยถึง เช่น 'แม่', 'พ่อ', 'พี่นิว', 'ผู้ดูแล' (หากไม่ได้ระบุให้เว้นว่าง)",
                        },
                        "attach_photo": {
                            "type": "BOOLEAN",
                            "description": "ตั้งเป็น true เฉพาะเมื่อผู้ใช้สั่งให้ส่งรูป/แนบรูป/ให้ดูรูปด้วยเท่านั้น (เช่น 'ส่งรูปนี้ให้แม่ดูด้วย') นอกนั้นตั้งเป็น false เพื่อส่งเฉพาะข้อความ",
                        },
                    },
                    "required": ["message"],
                },
            },
            {
                "name": "take_flash_photo",
                "description": "สั่งให้แว่นตาเปิดไฟแฟลช LED และถ่ายภาพความละเอียดสูง (XGA) ส่งขึ้นมาใหม่ทันที ใช้เมื่อภาพปัจจุบันมืดเกินไปหรือผู้ใช้สั่งให้เปิดแฟลชถ่ายดูชัดๆ",
                "parameters": {
                    "type": "OBJECT",
                    "properties": {
                        "reason": {"type": "STRING", "description": "เหตุผล เช่น 'ห้องมืดมาก', 'ผู้ใช้ขอให้เปิดแฟลชอ่านป้าย'"},
                    },
                },
            },
            {
                "name": "check_medication_safety",
                "description": "ตรวจสอบความปลอดภัยของยา อาหาร หรืออาหารเสริม เทียบกับโปรไฟล์แพ้ยา แพ้อาหาร และโรคประจำตัวของผู้ใช้งาน พร้อมค้นหาข้อมูลสรรพคุณ วิธีใช้ ผลข้างเคียง และส่วนผสมตัวยาจริงจากเว็บเพื่อป้องกันการแพ้ยาข้ามกลุ่ม",
                "parameters": {
                    "type": "OBJECT",
                    "properties": {
                        "drug_name": {
                            "type": "STRING",
                            "description": "ชื่อยา ชื่อการค้า ชื่อสามัญทางยา หรือชื่ออาหาร/ส่วนผสมที่ต้องการตรวจสอบ เช่น 'พาราเซตามอล', 'Tiffy', 'Amoxicillin', 'Ibuprofen', 'ถั่วลิสง'",
                        },
                        "include_web_info": {
                            "type": "BOOLEAN",
                            "description": "ตั้งเป็น true เพื่อค้นหาข้อมูลสรรพคุณ ตัวยาสำคัญ ผลข้างเคียง และข้อควรระวังเพิ่มเติมจากเว็บควบคู่กับการตรวจแพ้ยา (ค่าเริ่มต้น true)",
                        },
                    },
                    "required": ["drug_name"],
                },
            },
            {
                "name": "manage_health_profile",
                "description": "ดู หรือบันทึก/อัปเดตโปรไฟล์สุขภาพของผู้ใช้งาน ได้แก่ ยาที่แพ้ อาหารที่แพ้ โรคประจำตัว และยาที่ทานประจำ",
                "parameters": {
                    "type": "OBJECT",
                    "properties": {
                        "action": {
                            "type": "STRING",
                            "description": "'get' เพื่ออ่านโปรไฟล์สุขภาพปัจจุบัน, 'add' เพื่อเพิ่มรายการแพ้ยา/โรคประจำตัวใหม่, 'replace' เพื่อแทนที่ข้อมูลใหม่",
                        },
                        "drug_allergies": {"type": "STRING", "description": "ชื่อยาที่แพ้ เช่น 'เพนิซิลลิน, ไอบูโพรเฟน'"},
                        "food_allergies": {"type": "STRING", "description": "ชื่ออาหารที่แพ้ เช่น 'ถั่วลิสง, กุ้ง'"},
                        "conditions": {"type": "STRING", "description": "โรคประจำตัว เช่น 'เบาหวาน, ความดันสูง, โรคไต, หอบหืด'"},
                        "regular_meds": {"type": "STRING", "description": "ยาที่ทานประจำ เช่น 'Metformin หลังอาหารเช้า-เย็น'"},
                    },
                    "required": ["action"],
                },
            },
            {
                "name": "set_speech_speed",
                "description": "ปรับหรือตรวจสอบความเร็วเสียงพูดของน้องซีแบบเรียลไทม์โดยคงโทนเสียงธรรมชาติ (0.85x ช้า, 1.0x ปกติ, 1.25x เร็ว, 1.5x เร็วมากสำหรับผู้พิการทางสายตา, 1.75x เร็วพิเศษ, 2.0x สูงสุด) บันทึกลงแว่นถาวรทันที",
                "parameters": {
                    "type": "OBJECT",
                    "properties": {
                        "action": {
                            "type": "STRING",
                            "description": "'set' เพื่อตั้งค่าตัวเลขที่ระบุ, 'faster' เพื่อเร่งเร็วขึ้น 1 ระดับ, 'slower' เพื่อลดช้าลง 1 ระดับ, 'normal' เพื่อกลับเป็น 1.0 เท่า, 'get' เพื่อดูความเร็วปัจจุบัน",
                        },
                        "speed": {
                            "type": "NUMBER",
                            "description": "ระดับความเร็วเสียง 0.85 ถึง 2.00 (ใช้เมื่อ action='set' เช่น 1.25, 1.5, 1.75, 2.0)",
                        },
                    },
                    "required": ["action"],
                },
            },
        ]
    }
]

# Binary Frame Protocol Opcodes (ตรงกับ firmware_seespeak_v3.ino V4.0.5 100%)
MSG_ESP_AUDIO_PCM    = 0x01
MSG_ESP_JPEG_CHUNK   = 0x02
MSG_ESP_JPEG_END     = 0x04
MSG_ESP_SPEECH_END   = 0x05
MSG_ESP_CANCEL_AI    = 0x06
MSG_ESP_BUTTON_CMD   = 0x08
MSG_ESP_BATTERY_INFO = 0x09
MSG_ESP_WELCOME      = 0x0A
MSG_ESP_KEEPALIVE    = 0x0B
MSG_ESP_SOS_CONFIG   = 0x0C  # ESP32 -> Relay: Caregiver, SOS & Health Profile JSON from SeeSpeak-Setup

MSG_AI_AUDIO_PCM     = 0x10
MSG_AI_SPEAK_START   = 0x11
MSG_AI_SPEAK_END     = 0x12
MSG_AI_CAPTURE_FLASH = 0x13  # Relay -> ESP32: AI สั่งให้แว่นเปิดแฟลชถ่ายภาพ XGA ชัดๆ ส่งขึ้นมาใหม่ทันที!
MSG_AI_SEND_NTFY     = 0x14  # Relay -> ESP32: ให้แว่นยิง HTTP POST เข้า ntfy.sh จากไอพีมือถือผู้ใช้ตรงๆ (แก้ 429 จากไอพีร่วม Render 100%!)
MSG_AI_VIBRATE_ALERT = 0x15  # Relay -> ESP32: สั่งสั่นเตือนพิเศษ [0x15, pattern] (1=เตือนแพ้ยาอันตราย 3 จังหวะ, 2=ข้อความเสียงจากญาติ 2 จังหวะ)
MSG_AI_AUDIO_ADPCM   = 0x16  # Relay -> ESP32: เสียงพูดบีบอัด IMA-ADPCM 4:1 (8 KB/s แทน 32 KB/s — ลื่น 100% แม้เน็ตมือถือ 4G 1 ขีด!)
MSG_AI_SET_SPEED     = 0x17  # Relay -> ESP32: บันทึกความเร็วเสียงลง NVS แว่น [0x17, speed_x100] (85..200 = 0.85x..2.00x)
MSG_RELAY_READY      = 0x1E
MSG_RELAY_ERROR      = 0x1F

RELAY_ERR_GEO_BLOCKED = 1
RELAY_ERR_BAD_API_KEY = 2
RELAY_ERR_UPSTREAM    = 3

SPEED_PRESETS = (0.85, 1.0, 1.25, 1.5, 1.75, 2.0)
MAX_VOICE_TURNS_BEFORE_ANCHOR_REFRESH = 10
OUTBOUND_PCM_CHUNK_BYTES = 3840      # 120 ms/แพ็กเก็ตสำหรับ PCM16 ดิบ (รวม opcode = 3,841B <= 4,096B)
ADPCM_FIRST_CHUNK_BYTES  = 3840      # 120 ms (965B ADPCM) สำหรับ 4 แพ็กเก็ตแรก -> 2 แพ็กเก็ตแรก = 240ms (> DMA 160ms) แก้ rb=0 ต้นคำ 100%!
ADPCM_PCM_CHUNK_BYTES    = 7680      # 240 ms PCM16 -> บีบอัดเหลือ 1,925B (4:1) สำหรับแพ็กเก็ตที่ 5+ ลื่น 100% บน 4G!
BURST_CHUNKS_ZERO_DELAY  = 16        # PCM16: ส่ง 1.92 วิแรก 0ms
ADPCM_BURST_ZERO_DELAY   = 25        # ADPCM: ยิงรัว 25 แพ็กเก็ตแรก (~5.5 วิเสียง!) ที่ 0ms เติม PSRAM 1MB ของแว่นให้เต็มลื่นไร้สะดุด 100%!
STEADY_PACING_BYTES_PER_SEC = 115000.0
STEADY_PACING_MAX_SEC    = 0.032
# V4.5.7: รองรับเสียงพูดปกติเบาๆ (~0.36 วิขึ้นไป) โดยไม่ตัดคำถามสั้นหรือเสียงพูดเบา แต่ยังกรองเสียงกระแทก/พัดลมออกได้แม่น!
MIN_TURN_AUDIO_BYTES     = 11500
MIN_TURN_PEAK_RMS        = 450.0
MIN_TURN_AVG_RMS         = 220.0
ESP_RECV_IDLE_TIMEOUT_SEC = 90.0
ESP_SEND_TIMEOUT_SEC      = 10.0

# สถานะระบบล่าสุด (ใช้แสดงทั้ง /health และ /dashboard)
runtime_state: dict[str, Any] = {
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
    "web_searches": 0,
    "sos_alerts_sent": 0,
    "last_sos_error": None,
    "user_msgs_sent": 0,
    "last_msg_error": None,
    "flash_photos_triggered": 0,
    "med_checks": 0,
    "allergy_alerts": 0,
    "caregiver_msgs_sent": 0,
    "timers_triggered": 0,
    "turns_completed": 0,
    "noise_turns_dropped": 0,
    "cancels_handled": 0,
    "upstream_resumes": 0,
    "go_aways_handled": 0,
    "audio_chunks_sent_to_esp": 0,
    "outbound_drops": 0,
    "last_codec": "pcm16",
    "speech_speed": 1.0,
    "recent_mic_turns": [],
}

# ข้อมูลสดสำหรับ Live Dashboard (/dashboard)
dashboard_state: dict[str, Any] = {
    "latest_jpeg_bytes": b"",
    "latest_jpeg_time": None,
    "latest_jpeg_seq": 0,
    "caregiver": {"name": "", "phone": "", "ntfy": NTFY_DEFAULT_TOPIC, "has_extra": False},
    "health_profile": {"drug_allergies": "", "food_allergies": "", "conditions": "", "regular_meds": "", "updated_at": "", "source": ""},
    "allergy_alerts": [],           # [{"time", "drug_name", "danger_level", "matched", "summary"}] เก็บล่าสุด 10 รายการ
    "caregiver_messages": [],       # [{"id", "direction", "time", "sender", "recipient", "message", "channels", "has_photo", "delivered"}] เก็บล่าสุด 20 รายการ (แชทสองทาง แว่น ⇄ ญาติ)
    "pending_caregiver_messages": [],  # คิวข้อความจากญาติกรณีแว่นออฟไลน์ (พูดแจ้งทันทีเมื่อแว่นออนไลน์!)
    "chat_log": [],                 # [{"time", "user", "ai"}] เก็บล่าสุด 20 รายการ
    "sos_history": [],              # [{"id", "time", "message", "bat_pct", "channels", "has_photo"}]
    "sos_photos": {},               # {sos_id: jpeg_bytes} เก็บล่าสุด 10 ภาพ
    "msg_photos": {},               # {msg_id: jpeg_bytes} ภาพแนบข้อความปกติถึงญาติ เก็บล่าสุด 10 ภาพ
    "active_timers": {},            # {timer_id: {"label", "fire_at", "total_sec"}}
}

# รายการเซสชันแว่นที่กำลังออนไลน์อยู่ (ใช้สำหรับส่งเสียงจากญาติ 📢 และอัปเดตโปรไฟล์สุขภาพสดทันที!)
active_sessions: list[dict[str, Any]] = []

# Cache อัตราแลกเปลี่ยน (10 นาที), Cache สภาพอากาศ (10 นาที), Cache ผลค้นหาเว็บ (5 นาที) และ Cache เสียงคั่นธรรมชาติ
_fx_cache: dict[str, Any] = {"ts": 0.0, "rates": None}
_weather_cache: dict[str, tuple[float, dict]] = {}
_search_cache: dict[str, tuple[float, dict]] = {}
_wongnai_cache: dict[str, tuple[float, list[str]]] = {}
_voice_cue_cache: dict[tuple[str, str], bytes] = {}
_voice_cue_warming: set[str] = set()


def get_active_search_engines() -> list[str]:
    engines = []
    if SERPER_API_KEY:
        engines.append("GoogleSearch+Maps(Serper)")
    if TAVILY_API_KEY:
        engines.append("TavilyWeb")
    if BRAVE_API_KEY:
        engines.append("BraveSearch")
    if GOOGLE_CSE_API_KEY and GOOGLE_CSE_CX:
        engines.append("GoogleCSE")
    engines.extend(["ThaiGoldAPI", "OSM-Thailand", "Wongnai-TH", "GoogleNews-TH", "Wikipedia-TH/EN"])
    return engines


def _make_soft_chime_pcm() -> bytes:
    """เสียงติ๊งนุ่มนวล 2 โน้ต (587Hz -> 880Hz, 180ms) ใช้ชั่วคราวเฉพาะ 2 วิแรกก่อนเสียงคั่นภาษาไทยอุ่นเสร็จ"""
    sr = 16000
    t1 = np.linspace(0, 0.09, int(sr * 0.09), endpoint=False, dtype=np.float32)
    t2 = np.linspace(0, 0.11, int(sr * 0.11), endpoint=False, dtype=np.float32)
    env1 = np.sin(np.pi * t1 / 0.09)
    env2 = np.sin(np.pi * t2 / 0.11)
    n1 = np.sin(2 * np.pi * 587.33 * t1) * env1 * 7500.0
    n2 = np.sin(2 * np.pi * 880.00 * t2) * env2 * 8000.0
    gap = np.zeros(int(sr * 0.025), dtype=np.float32)
    wave = np.concatenate([n1, gap, n2, np.zeros(int(sr * 0.06), dtype=np.float32)])
    return np.clip(wave, -32768.0, 32767.0).astype(np.int16).tobytes()


_SOFT_CHIME_PCM: Optional[bytes] = None


def get_cue_script(cue_key: str, voice_name: str) -> str:
    is_male = voice_name in MALE_VOICES
    p = "ครับ" if is_male else "ค่ะ"
    pe = "ครับ" if is_male else "คะ"
    if cue_key == "weather":
        return f"น้องซีกำลังเช็กสภาพอากาศให้สักครู่นะ{pe}"
    if cue_key == "sos":
        return f"รับทราบ{p} น้องซีกำลังส่งสัญญาณฉุกเฉินพร้อมภาพให้ทันทีนะ{pe}"
    if cue_key == "msg":
        return f"น้องซีกำลังส่งข้อความไปให้สักครู่นะ{pe}"
    if cue_key == "flash":
        return f"น้องซีกำลังเปิดแฟลชถ่ายภาพให้ชัดๆ สักครู่นะ{pe}"
    if cue_key == "med":
        return f"น้องซีกำลังเช็กข้อมูลยาและความปลอดภัยให้สักครู่นะ{pe}"
    if cue_key == "refusal_recover":
        return f"ฮัลโหล{p} น้องซีอยู่นี่แล้วนะ{pe} ลองถามน้องซีใหม่อีกทีได้เลย{p}"
    return f"น้องซีกำลังค้นหาข้อมูลให้สักครู่นะ{pe}"


def get_cached_cue_pcm(cue_key: str, voice_name: str) -> bytes:
    global _SOFT_CHIME_PCM
    pcm = _voice_cue_cache.get((voice_name, cue_key))
    if pcm:
        return pcm
    # ลองอ่านจากไฟล์แคช /tmp เผื่อเคยสร้างไว้แล้ว
    fpath = os.path.join(DATA_DIR, f"seespeak_cue_v42_{voice_name}_{cue_key}.pcm")
    if os.path.exists(fpath):
        try:
            with open(fpath, "rb") as f:
                data = f.read()
            if len(data) > 2000:
                _voice_cue_cache[(voice_name, cue_key)] = data
                return data
        except Exception:
            pass
    if _SOFT_CHIME_PCM is None:
        _SOFT_CHIME_PCM = _make_soft_chime_pcm()
    return _SOFT_CHIME_PCM


async def _synth_single_voice_cue(api_key: str, voice_name: str, cue_key: str) -> None:
    if (voice_name, cue_key) in _voice_cue_cache:
        return
    fpath = os.path.join(DATA_DIR, f"seespeak_cue_v42_{voice_name}_{cue_key}.pcm")
    if os.path.exists(fpath):
        try:
            with open(fpath, "rb") as f:
                data = f.read()
            if len(data) > 2000:
                _voice_cue_cache[(voice_name, cue_key)] = data
                return
        except Exception:
            pass

    ws = None
    try:
        url = f"{GEMINI_LIVE_WS_URL}?key={api_key}"
        try:
            ws = await websockets.connect(url, family=socket.AF_INET, open_timeout=8, max_size=4 * 1024 * 1024)
        except OSError:
            ws = await websockets.connect(url, open_timeout=8, max_size=4 * 1024 * 1024)
        model_name = runtime_state.get("last_active_model") or LIVE_MODEL_CANDIDATES[0]
        setup_pkt = {
            "setup": {
                "model": model_name,
                "generationConfig": {
                    "responseModalities": ["AUDIO"],
                    "speechConfig": {"voiceConfig": {"prebuiltVoiceConfig": {"voiceName": voice_name}}},
                },
                "systemInstruction": {
                    "parts": [{"text": "คุณคือผู้ช่วยพูดภาษาไทย อ่านออกเสียงเฉพาะคำในเครื่องหมายคำพูดให้ตรงตัว สดใส กระชับ ไว เป็นภาษาไทยเท่านั้น ห้ามพูดเพิ่ม"}]
                },
            }
        }
        await ws.send(json.dumps(setup_pkt, ensure_ascii=False))
        raw_ack = await asyncio.wait_for(ws.recv(), timeout=8.0)
        if "setupComplete" not in json.loads(raw_ack):
            return
        script = get_cue_script(cue_key, voice_name)
        await ws.send(json.dumps({
            "clientContent": {
                "turns": [{"role": "user", "parts": [{"text": f"อ่านคำนี้ตรงตัวสั้น ๆ กระชับ ไว เป็นภาษาไทยเท่านั้น: \"{script}\""}]}],
                "turnComplete": True,
            }
        }, ensure_ascii=False))
        ds = StatefulDownsampler24to16()
        pcm_buf = bytearray()
        deadline = time.time() + 9.0
        while time.time() < deadline:
            raw_m = await asyncio.wait_for(ws.recv(), timeout=max(0.5, deadline - time.time()))
            if isinstance(raw_m, bytes):
                raw_m = raw_m.decode("utf-8", errors="ignore")
            pkt = json.loads(raw_m)
            sc = pkt.get("serverContent") or {}
            mt = sc.get("modelTurn") or {}
            for part in mt.get("parts", []):
                idata = part.get("inlineData") or {}
                if idata.get("mimeType", "").startswith("audio/pcm"):
                    pcm_buf.extend(ds.process(base64.b64decode(idata["data"])))
            if sc.get("turnComplete"):
                break
        if len(pcm_buf) > 4000:
            # เติมช่วงเงียบสั้น 160ms ต่อท้ายให้ไหลเข้าคำตอบหลักแบบนุ่มนวล
            pcm_buf.extend(b"\x00" * 5120)
            data = bytes(pcm_buf)
            _voice_cue_cache[(voice_name, cue_key)] = data
            try:
                os.makedirs(DATA_DIR, exist_ok=True)
                with open(fpath, "wb") as f:
                    f.write(data)
            except Exception:
                pass
            logger.info("🎙️ แคชเสียงคั่นธรรมชาติ [%s/%s] สำเร็จ (%d bytes ~%.1fs)", voice_name, cue_key, len(data), len(data) / 32000.0)
    except Exception as exc:
        logger.debug("Warm voice cue %s/%s skipped: %s", voice_name, cue_key, exc)
    finally:
        if ws is not None:
            try:
                await ws.close()
            except Exception:
                pass


async def warm_voice_cues_bg(api_key: str, voice_name: str) -> None:
    if not api_key or voice_name in _voice_cue_warming:
        return
    _voice_cue_warming.add(voice_name)
    try:
        sem = asyncio.Semaphore(3)
        async def _run_one(ck: str):
            async with sem:
                await _synth_single_voice_cue(api_key, voice_name, ck)
        await asyncio.gather(*(_run_one(ck) for ck in ("search", "weather", "sos", "msg", "flash", "med", "refusal_recover")))
    finally:
        _voice_cue_warming.discard(voice_name)


@app.on_event("startup")
async def _prewarm_default_voice_cues():
    """วอร์มเสียงคั่นภาษาไทยทั้ง 7 คำล่วงหน้าทันทีตอน Render บูต (เสร็จใน ~3 วิ ก่อนแว่นต่อเข้ามา -> 0% สะดุด!)"""
    if GEMINI_API_KEY:
        asyncio.create_task(warm_voice_cues_bg(GEMINI_API_KEY, GEMINI_VOICE_NAME))


# ---------------------------------------------------------------------------
# 2. Persistent Personal Memory (ความจำระยะยาวส่วนตัวของแว่น SeeSpeak)
# ---------------------------------------------------------------------------
def _load_notes() -> list[dict]:
    try:
        if os.path.exists(NOTES_FILE):
            with open(NOTES_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
                if isinstance(data, list):
                    return data
    except Exception as exc:
        logger.warning("อ่านไฟล์โน้ตไม่สำเร็จ: %s", exc)
    return []


def _save_notes(notes: list[dict]) -> None:
    try:
        os.makedirs(os.path.dirname(NOTES_FILE), exist_ok=True)
        with open(NOTES_FILE, "w", encoding="utf-8") as f:
            json.dump(notes[-50:], f, ensure_ascii=False, indent=2)
    except Exception as exc:
        logger.warning("บันทึกไฟล์โน้ตไม่สำเร็จ: %s", exc)


personal_notes: list[dict] = _load_notes()


def tool_save_note(content: str, category: str = "ทั่วไป") -> dict:
    content = (content or "").strip()
    if not content:
        return {"ok": False, "summary_thai": "ไม่ได้ระบุข้อความที่จะให้จำ"}
    now_th = format_thai_datetime()
    entry = {
        "id": uuid.uuid4().hex[:8],
        "category": (category or "ทั่วไป").strip(),
        "content": content[:300],
        "saved_at": f"{now_th['date_thai']} {now_th['time_24h']}",
    }
    personal_notes.append(entry)
    if len(personal_notes) > 50:
        del personal_notes[:-50]
    _save_notes(personal_notes)
    return {
        "ok": True,
        "total_notes": len(personal_notes),
        "saved": entry,
        "summary_thai": f"จำไว้เรียบร้อยแล้ว: {entry['content']} (หมวด {entry['category']})",
    }


def tool_get_notes(keyword: str = "") -> dict:
    kw = (keyword or "").strip().lower()
    if not personal_notes:
        return {"ok": True, "count": 0, "notes": [], "summary_thai": "ยังไม่มีรายการที่ฝากจำไว้ในขณะนี้"}
    if kw:
        matched = [
            n for n in personal_notes
            if kw in n["content"].lower() or kw in n["category"].lower()
        ]
    else:
        matched = list(personal_notes[-10:])
    if not matched:
        return {"ok": True, "count": 0, "notes": [], "summary_thai": f"ไม่พบโน้ตที่เกี่ยวกับ '{keyword}'"}
    lines = [f"{i+1}) [{n['category']}] {n['content']} (บันทึกเมื่อ {n['saved_at']})" for i, n in enumerate(matched)]
    return {
        "ok": True,
        "count": len(matched),
        "notes": matched,
        "summary_thai": "รายการที่จำไว้:\n" + "\n".join(lines),
    }


def tool_delete_note(keyword: str) -> dict:
    kw = (keyword or "").strip().lower()
    if not kw:
        return {"ok": False, "summary_thai": "กรุณาระบุเรื่องที่ต้องการลบ"}
    if kw in ("ทั้งหมด", "all", "เคลียร์", "ล้างทั้งหมด"):
        cnt = len(personal_notes)
        personal_notes.clear()
        _save_notes(personal_notes)
        return {"ok": True, "deleted": cnt, "summary_thai": f"ล้างรายการความจำทั้งหมด {cnt} รายการเรียบร้อยแล้ว"}
    before = len(personal_notes)
    kept = [n for n in personal_notes if kw not in n["content"].lower() and kw not in n["category"].lower()]
    deleted = before - len(kept)
    personal_notes[:] = kept
    _save_notes(personal_notes)
    if deleted == 0:
        return {"ok": False, "deleted": 0, "summary_thai": f"ไม่พบโน้ตที่ตรงกับคำว่า '{keyword}'"}
    return {"ok": True, "deleted": deleted, "summary_thai": f"ลบความจำเกี่ยวกับ '{keyword}' ออก {deleted} รายการแล้ว"}


def build_notes_context_snippet() -> str:
    if not personal_notes:
        return ""
    lines = [f"- [{n['category']}] {n['content']}" for n in personal_notes[-8:]]
    return "\n\n[ความจำระยะยาวที่ผู้ใช้ฝากจำไว้ล่าสุด:\n" + "\n".join(lines) + "]"


# ---------------------------------------------------------------------------
# 2.5 โปรไฟล์สุขภาพ & ระบบตรวจจับแพ้ยา/โรคประจำตัว (Medication & Allergy Guard)
# ---------------------------------------------------------------------------
# ฐานความรู้กลุ่มยาและชื่อพ้องไทย-อังกฤษ เพื่อตรวจจับการแพ้ยาข้ามกลุ่มและชื่อการค้าได้อย่างแม่นยำ!
DRUG_FAMILY_GROUPS: list[tuple[str, tuple[str, ...]]] = [
    ("กลุ่มเพนิซิลลิน (Penicillin / Beta-lactam)", (
        "penicillin", "เพนิซิลลิน", "เพนนิซิลลิน", "amoxicillin", "อะม็อกซีซิลลิน", "อะมอกซิซิลลิน",
        "amoxy", "amoxi", "amox", "augmentin", "ออกเมนติน", "co-amoxiclav", "clavulanate",
        "ampicillin", "แอมพิซิลลิน", "cloxacillin", "คล็อกซาซิลลิน", "dicloxacillin", "ไดคล็อกซาซิลลิน",
    )),
    ("กลุ่มเซฟาโลสปอริน (Cephalosporin)", (
        "cephalosporin", "เซฟาโลสปอริน", "cephalexin", "เซฟาเลกซิน", "cefadroxil", "เซฟาดรอกซิล",
        "ceftriaxone", "cefixime", "เซฟิกซีม", "cefuroxime", "cefdinir",
    )),
    ("กลุ่มยาแก้ปวดลดอักเสบ NSAIDs", (
        "nsaid", "nsaids", "เอ็นเสด", "ยาแก้อักเสบแก้ปวด", "ibuprofen", "ไอบูโพรเฟน", "ไอบูโปรเฟน",
        "brufen", "กอเฟน", "gofen", "nurofen", "aspirin", "แอสไพริน", "diclofenac", "ไดโคลฟีแนค",
        "voltaren", "โวลทาเรน", "naproxen", "นาพรอกเซน", "mefenamic", "ponstan", "พอนสแตน",
        "piroxicam", "ไพร็อกซิแคม", "meloxicam", "celecoxib", "celebrex", "etoricoxib", "arcoxia",
        "อาร์คอกเซีย", "indomethacin", "ketorolac",
    )),
    ("กลุ่มพาราเซตามอล (Paracetamol / Acetaminophen)", (
        "paracetamol", "พาราเซตามอล", "พารา", "acetaminophen", "อะเซตามิโนเฟน", "tylenol", "ไทลีนอล",
        "sara", "ซาร่า", "cemol", "ซีมอล", "bakamol", "tiffy", "ทิฟฟี่", "decolgen", "ดีคอลเจน", "norgesic",
    )),
    ("กลุ่มยาซัลฟา (Sulfa / Sulfonamides)", (
        "sulfa", "ซัลฟา", "sulfamethoxazole", "bactrim", "แบคทริม", "co-trimoxazole", "cotrimoxazole",
        "sulfadiazine", "sulfasalazine",
    )),
    ("กลุ่มยาปฏิชีวนะแมคโครไลด์ (Macrolides)", (
        "macrolide", "erythromycin", "อีริโทรมัยซิน", "azithromycin", "อะซิโทรมัยซิน",
        "clarithromycin", "roxithromycin",
    )),
    ("กลุ่มควิโนโลน (Fluoroquinolones)", (
        "quinolone", "ciprofloxacin", "ซิโปรฟลอกซาซิน", "norfloxacin", "นอร์ฟลอกซาซิน",
        "levofloxacin", "ofloxacin",
    )),
    ("กลุ่มเตตราไซคลีน (Tetracyclines)", (
        "tetracycline", "เตตราไซคลีน", "doxycycline", "ด็อกซีไซคลีน",
    )),
    ("กลุ่มยาแก้แพ้/แก้หวัด", (
        "chlorpheniramine", "cpm", "คลอร์เฟนิรามีน", "cetirizine", "เซทิริซีน", "loratadine", "ลอราทาดีน",
        "pseudoephedrine", "ซูโดอีเฟดรีน", "phenylephrine", "ฟีนิลเอฟรีน", "dextromethorphan",
    )),
    ("สารก่อภูมิแพ้อาหาร: ถั่ว", (
        "ถั่วลิสง", "peanut", "ถั่ว", "nut", "อัลมอนด์", "almond", "เม็ดมะม่วงหิมพานต์", "cashew", "วอลนัท",
    )),
    ("สารก่อภูมิแพ้อาหาร: อาหารทะเล/กุ้งปูหอย", (
        "อาหารทะเล", "seafood", "กุ้ง", "shrimp", "ปู", "crab", "หอย", "shellfish", "ปลาหมึก", "squid",
    )),
    ("สารก่อภูมิแพ้อาหาร: นมวัว/แลคโตส", (
        "นมวัว", "นม", "milk", "dairy", "lactose", "แลคโตส", "เวย์", "whey", "ชีส", "cheese",
    )),
    ("สารก่อภูมิแพ้อาหาร: ไข่", ("ไข่", "egg")),
    ("สารก่อภูมิแพ้อาหาร: ข้าวสาลี/กลูเตน", ("ข้าวสาลี", "แป้งสาลี", "wheat", "กลูเตน", "gluten")),
    ("สารก่อภูมิแพ้อาหาร: ถั่วเหลือง", ("ถั่วเหลือง", "soy", "ซีอิ๊ว", "เต้าหู้")),
]

CONDITION_CAUTION_RULES: list[tuple[tuple[str, ...], tuple[str, ...], str, str]] = [
    (
        ("โรคไต", "ไต", "ไตวาย", "kidney", "renal"),
        ("nsaid", "ibuprofen", "ไอบูโพรเฟน", "ไอบูโปรเฟน", "diclofenac", "ไดโคลฟีแนค", "naproxen", "ponstan", "พอนสแตน", "arcoxia", "piroxicam", "meloxicam", "aspirin", "แอสไพริน", "celecoxib", "etoricoxib"),
        "CRITICAL_CAUTION",
        "ผู้ป่วยโรคไตควรหลีกเลี่ยงยากลุ่ม NSAIDs เพราะอาจทำให้การทำงานของไตแย่ลงเฉียบพลัน ควรปรึกษาแพทย์หรือเภสัชกรก่อนใช้!",
    ),
    (
        ("g6pd", "จีซิกพีดี", "พร่องเอนไซม์"),
        ("aspirin", "แอสไพริน", "sulfa", "ซัลฟา", "bactrim", "แบคทริม", "cotrimoxazole", "ถั่วปากอ้า", "เมนทอล", "การบูร", "ลูกเหม็น", "ยาหม่อง"),
        "CRITICAL_ALLERGY",
        "ผู้มีภาวะพร่องเอนไซม์ G6PD ห้ามใช้ยาหรือสารกลุ่มนี้ เสี่ยงเกิดภาวะเม็ดเลือดแดงแตกเฉียบพลัน!",
    ),
    (
        ("หอบหืด", "หืด", "asthma"),
        ("aspirin", "แอสไพริน", "ibuprofen", "ไอบูโพรเฟน", "ไอบูโปรเฟน", "diclofenac", "naproxen", "ponstan", "พอนสแตน", "nsaid"),
        "CAUTION",
        "ผู้ป่วยโรคหอบหืดควรระวังยาแอสไพรินและกลุ่ม NSAIDs เพราะอาจกระตุ้นให้เกิดอาการหอบหืดกำเริบได้",
    ),
    (
        ("กระเพาะ", "แผลในกระเพาะ", "กรดไหลย้อน", "gastritis", "ulcer"),
        ("aspirin", "แอสไพริน", "ibuprofen", "ไอบูโพรเฟน", "ไอบูโปรเฟน", "diclofenac", "naproxen", "ponstan", "พอนสแตน", "nsaid", "piroxicam"),
        "CAUTION",
        "ผู้มีประวัติโรคกระเพาะอาหารควรระวังยากลุ่ม NSAIDs/แอสไพริน เพราะระคายเคืองกระเพาะและเสี่ยงเลือดออกในทางเดินอาหาร",
    ),
    (
        ("ความดัน", "ความดันสูง", "hypertension"),
        ("pseudoephedrine", "ซูโดอีเฟดรีน", "phenylephrine", "ฟีนิลเอฟรีน", "tiffy", "ทิฟฟี่", "decolgen", "ดีคอลเจน", "ibuprofen", "diclofenac", "arcoxia", "nsaid"),
        "CAUTION",
        "ผู้ป่วยความดันโลหิตสูงควรระวังยาแก้คัดจมูก (Pseudoephedrine/Phenylephrine) และ NSAIDs เพราะอาจทำให้ความดันสูงขึ้น",
    ),
    (
        ("โรคตับ", "ตับ", "ตับแข็ง", "liver"),
        ("paracetamol", "พาราเซตามอล", "พารา", "acetaminophen", "tylenol", "ไทลีนอล", "sara", "ซาร่า", "tiffy", "ทิฟฟี่", "decolgen"),
        "CAUTION",
        "ผู้ป่วยโรคตับควรระมัดระวังขนาดยาพาราเซตามอลเป็นพิเศษ ห้ามทานเกินขนาดที่แพทย์กำหนด",
    ),
    (
        ("เบาหวาน", "diabetes"),
        ("น้ำเชื่อม", "syrup", "ยาแก้ไอน้ำเชื่อม", "steroid", "prednisolone", "เพรดนิโซโลน", "dexamethasone", "สเตียรอยด์"),
        "CAUTION",
        "ผู้ป่วยเบาหวานควรระวังยาน้ำเชื่อมที่มีน้ำตาลสูงและยากลุ่มสเตียรอยด์ เพราะอาจทำให้ระดับน้ำตาลในเลือดพุ่งสูง",
    ),
]


def _load_health_profile() -> dict[str, Any]:
    default_hp = {
        "drug_allergies": "",
        "food_allergies": "",
        "conditions": "",
        "regular_meds": "",
        "updated_at": "",
        "source": "",
    }
    try:
        if os.path.exists(HEALTH_FILE):
            with open(HEALTH_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
                if isinstance(data, dict):
                    for k in default_hp:
                        if k in data and data[k] is not None:
                            default_hp[k] = str(data[k])[:300]
    except Exception as exc:
        logger.warning("อ่านไฟล์โปรไฟล์สุขภาพไม่สำเร็จ: %s", exc)
    return default_hp


def _save_health_profile(hp: dict[str, Any]) -> None:
    try:
        os.makedirs(os.path.dirname(HEALTH_FILE), exist_ok=True)
        with open(HEALTH_FILE, "w", encoding="utf-8") as f:
            json.dump(hp, f, ensure_ascii=False, indent=2)
    except Exception as exc:
        logger.warning("บันทึกไฟล์โปรไฟล์สุขภาพไม่สำเร็จ: %s", exc)


dashboard_state["health_profile"] = _load_health_profile()


def _split_profile_items(text: str) -> list[str]:
    if not text:
        return []
    parts = re.split(r"[,،;/\n]+|\s+และ\s+", text)
    return [p.strip() for p in parts if p.strip() and p.strip() not in ("-", "ไม่มี", "none", "n/a")]


def _merge_profile_field(existing: str, addition: str, replace: bool = False) -> str:
    addition = (addition or "").strip()
    if replace:
        return addition[:300]
    if not addition:
        return existing
    cur_items = _split_profile_items(existing)
    low_set = {x.lower() for x in cur_items}
    for item in _split_profile_items(addition):
        if item.lower() not in low_set:
            cur_items.append(item)
            low_set.add(item.lower())
    return ", ".join(cur_items)[:300]


def build_health_context_snippet() -> str:
    hp = dashboard_state.get("health_profile") or {}
    da = (hp.get("drug_allergies") or "").strip()
    fa = (hp.get("food_allergies") or "").strip()
    cd = (hp.get("conditions") or "").strip()
    rm = (hp.get("regular_meds") or "").strip()
    if not any((da, fa, cd, rm)):
        return ""
    lines = []
    if da:
        lines.append(f"- ยาที่แพ้ (ห้ามทานเด็ดขาด!): {da}")
    if fa:
        lines.append(f"- อาหารที่แพ้ (ห้ามทานเด็ดขาด!): {fa}")
    if cd:
        lines.append(f"- โรคประจำตัว/ภาวะสุขภาพ: {cd}")
    if rm:
        lines.append(f"- ยาที่ทานประจำ: {rm}")
    return (
        "\n\n[💊 โปรไฟล์สุขภาพและการแพ้ยาของผู้ใช้งาน (สำคัญระดับชีวิต!):\n"
        + "\n".join(lines)
        + "\nกฎเข้มงวด: ทุกครั้งที่เห็นซองยา ขวดยา ฉลากอาหาร หรือผู้ใช้ถามเรื่องยา/อาหาร "
        "ต้องตรวจเทียบกับโปรไฟล์นี้และเรียก check_medication_safety ทันที! "
        "หากพบยาหรือส่วนผสมที่ผู้ใช้แพ้ ให้เตือนเสียงดังชัดเจนเป็นประโยคแรกว่า 'อันตรายค่ะ! ห้ามรับประทาน...' เสมอ!]"
    )


def tool_manage_health_profile(
    action: str = "get",
    drug_allergies: str = "",
    food_allergies: str = "",
    conditions: str = "",
    regular_meds: str = "",
    source: str = "voice",
) -> dict:
    hp = dashboard_state["health_profile"]
    act = (action or "get").strip().lower()
    if act in ("add", "replace", "set", "update"):
        is_rep = act in ("replace", "set")
        if is_rep or drug_allergies:
            hp["drug_allergies"] = _merge_profile_field(hp.get("drug_allergies", ""), drug_allergies, replace=is_rep)
        if is_rep or food_allergies:
            hp["food_allergies"] = _merge_profile_field(hp.get("food_allergies", ""), food_allergies, replace=is_rep)
        if is_rep or conditions:
            hp["conditions"] = _merge_profile_field(hp.get("conditions", ""), conditions, replace=is_rep)
        if is_rep or regular_meds:
            hp["regular_meds"] = _merge_profile_field(hp.get("regular_meds", ""), regular_meds, replace=is_rep)
        dt = format_thai_datetime()
        hp["updated_at"] = f"{dt['date_thai']} {dt['time_24h']}"
        hp["source"] = source
        _save_health_profile(hp)
        logger.info("💊 อัปเดตโปรไฟล์สุขภาพ (%s): drugs=%s | food=%s | cond=%s", source, hp["drug_allergies"], hp["food_allergies"], hp["conditions"])

    parts = []
    if hp.get("drug_allergies"):
        parts.append(f"แพ้ยา: {hp['drug_allergies']}")
    if hp.get("food_allergies"):
        parts.append(f"แพ้อาหาร: {hp['food_allergies']}")
    if hp.get("conditions"):
        parts.append(f"โรคประจำตัว: {hp['conditions']}")
    if hp.get("regular_meds"):
        parts.append(f"ยาประจำ: {hp['regular_meds']}")
    summary = " | ".join(parts) if parts else "ยังไม่ได้บันทึกข้อมูลแพ้ยาหรือโรคประจำตัว"
    return {
        "ok": True,
        "profile": dict(hp),
        "summary_thai": ("บันทึกโปรไฟล์สุขภาพเรียบร้อยแล้ว — " if act != "get" else "ข้อมูลโปรไฟล์สุขภาพปัจจุบัน: ") + summary,
    }


def _match_drug_allergies_and_conditions(drug_name: str, extra_web_text: str = "") -> dict[str, Any]:
    hp = dashboard_state.get("health_profile") or {}
    drug_allergies = _split_profile_items(hp.get("drug_allergies", ""))
    food_allergies = _split_profile_items(hp.get("food_allergies", ""))
    conditions = _split_profile_items(hp.get("conditions", ""))
    all_allergies = drug_allergies + food_allergies

    haystack = f"{drug_name} {extra_web_text}".lower()
    drug_low = (drug_name or "").strip().lower()

    matched_allergies: list[str] = []
    matched_cautions: list[str] = []
    danger_level = "SAFE"

    # 1. ตรวจจับตรงตัว + ตรวจจับข้ามกลุ่มยา/ชื่อการค้า (เช่น แพ้ Penicillin -> เจอ Amoxicillin หรือ Augmentin!)
    for al in all_allergies:
        al_low = al.lower()
        if len(al_low) >= 2 and (al_low in haystack or (len(drug_low) >= 3 and drug_low in al_low)):
            msg = f"ตรงกับรายการที่แพ้โดยตรง: '{al}'"
            if msg not in matched_allergies:
                matched_allergies.append(msg)
            danger_level = "CRITICAL_ALLERGY"
            continue
        for fam_name, members in DRUG_FAMILY_GROUPS:
            al_in_fam = any(m in al_low or al_low in m for m in members if len(m) >= 2)
            if not al_in_fam:
                continue
            hit_members = [m for m in members if len(m) >= 3 and m in haystack]
            if hit_members:
                msg = f"อยู่ใน{fam_name}เดียวกับที่คุณแพ้ ('{al}' — พบตัวยา/สาร '{hit_members[0]}')"
                if msg not in matched_allergies:
                    matched_allergies.append(msg)
                danger_level = "CRITICAL_ALLERGY"

    # 2. ตรวจจับข้อห้าม/ข้อควรระวังเทียบกับโรคประจำตัว
    cond_joined = " ".join(conditions).lower()
    if cond_joined:
        for cond_keys, drug_keys, lvl, advice in CONDITION_CAUTION_RULES:
            if any(ck in cond_joined for ck in cond_keys) and any(dk in haystack for dk in drug_keys):
                if advice not in matched_cautions:
                    matched_cautions.append(advice)
                if lvl == "CRITICAL_ALLERGY":
                    danger_level = "CRITICAL_ALLERGY"
                elif danger_level == "SAFE":
                    danger_level = lvl

    return {
        "danger_level": danger_level,
        "matched_allergies": matched_allergies,
        "matched_cautions": matched_cautions,
        "has_profile": bool(all_allergies or conditions or hp.get("regular_meds")),
        "profile_snapshot": {
            "drug_allergies": hp.get("drug_allergies", ""),
            "food_allergies": hp.get("food_allergies", ""),
            "conditions": hp.get("conditions", ""),
            "regular_meds": hp.get("regular_meds", ""),
        },
    }


async def tool_check_medication_safety(drug_name: str, include_web_info: bool = True) -> dict:
    runtime_state["med_checks"] += 1
    clean_drug = (drug_name or "").strip()
    if not clean_drug:
        return {"ok": False, "danger_level": "SAFE", "summary_thai": "ไม่ได้ระบุชื่อยาหรืออาหารที่ต้องการตรวจสอบ"}

    # V4.7.1 Instant-Safety Check: ตรวจแพ้ยา/โรคประจำตัวในเครื่องก่อนทันที (0.1ms)!
    # หากตรงกับ CRITICAL_ALLERGY อยู่แล้ว ไม่ต้องเสียเวลารอค้นเว็บ 3-6 วิ -> เตือนอันตรายและสั่น 3 จังหวะทันทีใน ~1 วิ!
    pre_check = _match_drug_allergies_and_conditions(clean_drug, "")
    web_summary = ""
    if include_web_info and pre_check["danger_level"] != "CRITICAL_ALLERGY":
        try:
            web_res = await asyncio.wait_for(
                tool_search_web_and_news(f"{clean_drug} ยา สรรพคุณ ตัวยา ผลข้างเคียง ข้อควรระวัง", "general"),
                timeout=3.2,
            )
            web_summary = str(web_res.get("summary_thai", ""))[:900]
        except Exception as exc:
            logger.debug("Med web lookup err: %s", exc)

    check = pre_check if (not web_summary) else _match_drug_allergies_and_conditions(clean_drug, web_summary)
    danger_level = check["danger_level"]
    matched_allergies = check["matched_allergies"]
    matched_cautions = check["matched_cautions"]

    if danger_level in ("CRITICAL_ALLERGY", "CRITICAL_CAUTION", "CAUTION"):
        runtime_state["allergy_alerts"] += 1
        dt = format_thai_datetime()
        dashboard_state["allergy_alerts"].insert(
            0,
            {
                "time": f"{dt['date_thai']} {dt['time_24h']}",
                "drug_name": clean_drug,
                "danger_level": danger_level,
                "matched": matched_allergies + matched_cautions,
            },
        )
        del dashboard_state["allergy_alerts"][10:]
        logger.warning("🚨 Medication Alert [%s] drug=%s matched=%s", danger_level, clean_drug, matched_allergies + matched_cautions)

    if danger_level == "CRITICAL_ALLERGY":
        warn_text = (
            f"🚨 อันตรายสูงสุด! ห้ามรับประทาน '{clean_drug}' เด็ดขาด! "
            + " ; ".join(matched_allergies + matched_cautions)
            + " กรุณาพูดเตือนผู้ใช้งานอย่างเร่งด่วนขึ้นเป็นประโยคแรกทันที!"
        )
    elif matched_cautions:
        warn_text = (
            f"⚠️ ข้อควรระวังสำหรับโรคประจำตัวเมื่อใช้ '{clean_drug}': "
            + " ; ".join(matched_cautions)
            + " แนะนำปรึกษาแพทย์หรือเภสัชกรก่อนรับประทาน"
        )
    elif check["has_profile"]:
        warn_text = f"✅ ไม่พบความขัดแย้งตรงกับรายการแพ้ยาหรือโรคประจำตัวที่บันทึกไว้สำหรับ '{clean_drug}' (แต่ควรตรวจสอบฉลากและวันหมดอายุก่อนรับประทานเสมอ)"
    else:
        warn_text = f"ยังไม่ได้ตั้งค่าโปรไฟล์แพ้ยา/โรคประจำตัว (สามารถตั้งค่าได้ในหน้า Live Dashboard หรือบอกน้องซีได้เลย) ข้อมูลยา '{clean_drug}':"

    full_summary = warn_text + (f"\nข้อมูลเพิ่มเติมของยา '{clean_drug}':\n{web_summary}" if web_summary else "")
    return {
        "ok": True,
        "drug_name": clean_drug,
        "danger_level": danger_level,
        "matched_allergies": matched_allergies,
        "matched_cautions": matched_cautions,
        "profile": check["profile_snapshot"],
        "summary_thai": full_summary,
    }


# ---------------------------------------------------------------------------
# 3. เครื่องมือออนไลน์ฟรี (Web Search & News, Weather, FX Currency, Safe Math, SOS)
# ---------------------------------------------------------------------------
def _http_get_bytes(url: str, timeout: float = 5.0) -> bytes:
    req = urllib.request.Request(
        url,
        headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) SeeSpeak/4.0"},
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read()


def _strip_html(s: str) -> str:
    s = html_lib.unescape(s or "")
    s = re.sub(r"<[^>]+>", " ", s)
    return re.sub(r"\s+", " ", s).strip()


def _fetch_google_news_th(query: str, top_news: bool = False) -> list[str]:
    try:
        if top_news or not query.strip():
            url = "https://news.google.com/rss?hl=th&gl=TH&ceid=TH:th"
        else:
            q = urllib.parse.quote(query.strip())
            url = f"https://news.google.com/rss/search?q={q}&hl=th&gl=TH&ceid=TH:th"
        raw = _http_get_bytes(url, timeout=6.0)
        root = ET.fromstring(raw)
        out = []
        for it in root.findall(".//item")[:5]:
            title = _strip_html(it.findtext("title") or "")
            pub = (it.findtext("pubDate") or "")[:16]
            if title:
                out.append(f"{title} ({pub})" if pub else title)
        return out
    except Exception as exc:
        logger.debug("Google News RSS err: %s", exc)
        return []


def _fetch_wikipedia_summary(query: str, lang: str = "th") -> str:
    try:
        q = urllib.parse.quote(query.strip())
        search_url = f"https://{lang}.wikipedia.org/w/api.php?action=query&list=search&srsearch={q}&srlimit=1&format=json"
        data = json.loads(_http_get_bytes(search_url, timeout=4.0).decode("utf-8", errors="ignore"))
        hits = data.get("query", {}).get("search", [])
        if not hits:
            return ""
        page_title = hits[0].get("title", "")
        if not page_title:
            return ""
        sum_url = f"https://{lang}.wikipedia.org/api/rest_v1/page/summary/{urllib.parse.quote(page_title)}"
        sdata = json.loads(_http_get_bytes(sum_url, timeout=4.0).decode("utf-8", errors="ignore"))
        extract = (sdata.get("extract") or "").strip()
        if extract:
            return f"[วิกิพีเดีย: {page_title}] {extract[:900]}"
        return ""
    except Exception as exc:
        logger.debug("Wikipedia %s err: %s", lang, exc)
        return ""


_PLACE_STOP_PHRASES = (
    "ช่วยค้นหาข้อมูล", "ช่วยค้นหา", "ค้นหาข้อมูล", "เบอร์โทรศัพท์", "หมายเลขโทรศัพท์",
    "เวลาเปิด-ปิด", "เวลาเปิดปิด", "เปิดกี่โมง", "ปิดกี่โมง", "อยู่ที่ไหน",
    "หาข้อมูล", "เบอร์โทร", "ร้านอาหาร", "ของร้าน", "ค้นหา", "ที่ตั้ง", "ที่อยู่",
    "พิกัด", "อยู่ไหน", "เบอร์", "หน่อย", "ครับ", "ค่ะ", "นะคะ", "ของ", "ขอ",
)


def _clean_place_query(query: str) -> str:
    s = (query or "").strip()
    for w in _PLACE_STOP_PHRASES:
        s = s.replace(w, " ")
    return re.sub(r"\s+", " ", s).strip()


def _is_place_or_phone_query(query: str, topic: str = "") -> bool:
    if (topic or "").strip().lower() == "place":
        return True
    q = (query or "").lower()
    return any(
        w in q
        for w in (
            "เบอร์", "โทร", "ที่อยู่", "ที่ตั้ง", "เปิดกี่โมง", "ปิดกี่โมง", "เวลาเปิด",
            "พิกัด", "อยู่ไหน", "อยู่ที่ไหน", "ร้าน", "ครัว", "คาเฟ่", "โรงพยาบาล",
            "คลินิก", "โรงเรียน", "วิทยาลัย", "มหาวิทยาลัย", "ห้าง", "ตลาด", "สถานี", "วัด", "เซียร์",
        )
    )


def _fetch_thai_gold_price() -> str:
    try:
        raw = _http_get_bytes("https://api.chnwt.dev/thai-gold-api/latest", timeout=4.5)
        d = json.loads(raw.decode("utf-8", errors="ignore"))
        resp = d.get("response") or {}
        pr = resp.get("price") or {}
        bar = pr.get("gold_bar") or {}
        orn = pr.get("gold") or {}
        if bar.get("sell") or orn.get("sell"):
            return (
                f"[ราคาทองคำสมาคมค้าทองคำล่าสุด {resp.get('update_date', '')} {resp.get('update_time', '')}] "
                f"ทองคำแท่ง รับซื้อ {bar.get('buy', '-')} บาท / ขายออก {bar.get('sell', '-')} บาท | "
                f"ทองรูปพรรณ รับซื้อ {orn.get('buy', '-')} บาท / ขายออก {orn.get('sell', '-')} บาท"
            )
    except Exception as exc:
        logger.debug("Thai Gold API err: %s", exc)
    return ""


def _clean_phone_str(val: Any) -> str:
    s = str(val or "").strip()
    digits = re.sub(r"\D+", "", s)
    return s if len(digits) >= 7 else ""


def _format_thai_phones_in_text(text: str) -> str:
    """จัดรูปแบบเบอร์โทรไทย 10 หลักติดกัน (เช่น 0891344596 -> 089-134-4596) เพื่อให้เสียง AI อ่านทุกหลักแม่นยำ 100%!"""
    if not text:
        return text
    text = re.sub(r"(?<!\d)(0[689]\d)(\d{3})(\d{4})(?!\d)", r"\1-\2-\3", text)
    text = re.sub(r"(?<!\d)(0[23457]\d?)(\d{3})(\d{4})(?!\d)", r"\1-\2-\3", text)
    return text


def _fetch_serper_google(query: str, is_place: bool = False) -> list[str]:
    """ค้นหา Google Search + Google Maps Places แท้ผ่าน Serper.dev (ฟรี 2,500 ครั้ง — ไว ~250ms, แม่น 100% เหมือน Google.com!)"""
    if not SERPER_API_KEY:
        return []
    out: list[str] = []

    def _post_serper(endpoint: str, q_str: str) -> dict:
        last_exc: Optional[Exception] = None
        for _ in range(2):
            try:
                req = urllib.request.Request(
                    f"https://google.serper.dev/{endpoint}",
                    data=json.dumps({"q": q_str, "gl": "th", "hl": "th", "num": 6}, ensure_ascii=False).encode("utf-8"),
                    headers={"X-API-KEY": SERPER_API_KEY, "Content-Type": "application/json"},
                    method="POST",
                )
                with urllib.request.urlopen(req, timeout=5.5) as resp:
                    return json.loads(resp.read().decode("utf-8", errors="ignore"))
            except Exception as exc:
                last_exc = exc
        raise last_exc or RuntimeError("Serper failed")

    cq = _clean_place_query(query)
    cq_compact = cq.replace(" ", "").lower()

    try:
        # ถ้าเป็นคำถามหาเบอร์/ที่อยู่/เวลาเปิดปิด ให้ใช้คำค้นที่กระชับตรงชื่อสถานที่+คำสำคัญ เพื่อให้ Google คืนผลแม่นสุด!
        search_q = f"{cq} เบอร์โทร ที่อยู่ เวลาเปิดปิด" if (is_place and len(cq) >= 2 and len(query) > len(cq) + 18) else query
        sd = _post_serper("search", search_q)
        ab = sd.get("answerBox") or {}
        if ab.get("answer") or ab.get("snippet"):
            out.append(_format_thai_phones_in_text(f"[คำตอบตรงจาก Google] {ab.get('title', '')} {ab.get('answer', '')} {ab.get('snippet', '')}".strip()))
        kg = sd.get("knowledgeGraph") or {}
        if kg.get("title"):
            attrs = kg.get("attributes") or {}
            attr_txt = " | ".join(f"{k}: {v}" for k, v in list(attrs.items())[:6])
            out.append(_format_thai_phones_in_text(f"[Google Knowledge Graph: {kg.get('title')}] {kg.get('description', '')} {attr_txt}".strip()))
        for pl in (sd.get("places") or [])[:3]:
            title = (pl.get("title") or "").strip()
            if cq_compact and cq_compact not in title.replace(" ", "").lower():
                continue
            phone = _format_thai_phones_in_text(_clean_phone_str(pl.get("phoneNumber")))
            out.append(
                f"[Google Maps] {title} | ที่อยู่: {pl.get('address') or '-'} | "
                f"โทร: {phone or '-'} | เรตติ้ง: {pl.get('rating', '-')}"
            )
        for org in (sd.get("organic") or [])[:5]:
            title = (org.get("title") or "").strip()
            snip = _format_thai_phones_in_text((org.get("snippet") or "").strip())
            if title or snip:
                out.append(f"- {title}: {snip}")
    except Exception as exc:
        logger.warning("Serper search err: %s", exc)

    if is_place and len(cq) >= 2 and not any("[Google Maps]" in x for x in out):
        try:
            pd = _post_serper("places", cq)
            matched_places = []
            for pl in (pd.get("places") or [])[:5]:
                title = (pl.get("title") or "").strip()
                t_compact = title.replace(" ", "").lower()
                # คัดเฉพาะสถานที่ที่ชื่อตรงกับคำค้นจริง (ไม่เอาชื่อมั่วต่างจังหวัดมาบังผล Google Search!)
                if cq_compact and cq_compact not in t_compact:
                    continue
                phone = _clean_phone_str(pl.get("phoneNumber"))
                hrs = pl.get("openingHours") or {}
                hrs_txt = ", ".join(f"{k}:{v}" for k, v in list(hrs.items())[:3]) if isinstance(hrs, dict) else str(hrs or "")
                matched_places.append(
                    f"[Google Maps] {title} ({pl.get('category', '')}) | "
                    f"ที่อยู่: {pl.get('address') or '-'} | โทร: {phone or '-'} | "
                    f"เวลาเปิด-ปิด: {hrs_txt or '-'} | คะแนน: {pl.get('rating', '-')}"
                )
            for line in reversed(matched_places[:2]):
                out.insert(0, line)
        except Exception as exc:
            logger.debug("Serper places err: %s", exc)
    return out


def _fetch_tavily_search(query: str) -> list[str]:
    if not TAVILY_API_KEY:
        return []
    try:
        req = urllib.request.Request(
            "https://api.tavily.com/search",
            data=json.dumps({
                "api_key": TAVILY_API_KEY,
                "query": query,
                "search_depth": "basic",
                "include_answer": True,
                "max_results": 4,
            }, ensure_ascii=False).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with urllib.request.urlopen(req, timeout=6.0) as resp:
            d = json.loads(resp.read().decode("utf-8", errors="ignore"))
        out = []
        if d.get("answer"):
            out.append(f"[สรุปผลเว็บ Tavily] {d['answer']}")
        for r in (d.get("results") or [])[:4]:
            out.append(f"- {r.get('title', '')}: {(r.get('content') or '')[:260]}")
        return out
    except Exception as exc:
        logger.warning("Tavily search err: %s", exc)
        return []


def _fetch_brave_search(query: str) -> list[str]:
    if not BRAVE_API_KEY:
        return []
    try:
        url = f"https://api.search.brave.com/res/v1/web/search?q={urllib.parse.quote(query)}&country=TH&search_lang=th&count=5"
        req = urllib.request.Request(url, headers={"Accept": "application/json", "X-Subscription-Token": BRAVE_API_KEY})
        with urllib.request.urlopen(req, timeout=5.5) as resp:
            d = json.loads(resp.read().decode("utf-8", errors="ignore"))
        out = []
        for r in ((d.get("web") or {}).get("results") or [])[:4]:
            out.append(f"- {r.get('title', '')}: {_strip_html(r.get('description', ''))[:240]}")
        return out
    except Exception as exc:
        logger.warning("Brave search err: %s", exc)
        return []


def _fetch_google_cse(query: str) -> list[str]:
    if not (GOOGLE_CSE_API_KEY and GOOGLE_CSE_CX):
        return []
    try:
        url = (
            "https://www.googleapis.com/customsearch/v1?"
            + urllib.parse.urlencode({"key": GOOGLE_CSE_API_KEY, "cx": GOOGLE_CSE_CX, "q": query, "gl": "th", "hl": "th", "num": 4})
        )
        d = json.loads(_http_get_bytes(url, timeout=5.5).decode("utf-8", errors="ignore"))
        return [f"- {it.get('title', '')}: {it.get('snippet', '')}" for it in (d.get("items") or [])[:4]]
    except Exception as exc:
        logger.warning("Google CSE err: %s", exc)
        return []


def _fetch_osm_thailand_poi(query: str) -> list[str]:
    """ค้นหาสถานที่ในไทยฟรีผ่าน OpenStreetMap Nominatim (โรงพยาบาล, วิทยาลัย, ห้าง, สถานที่ราชการ พร้อมเบอร์โทร/ที่อยู่!)"""
    cq = _clean_place_query(query)
    if len(cq) < 2:
        return []
    try:
        url = (
            "https://nominatim.openstreetmap.org/search?"
            + urllib.parse.urlencode({
                "q": cq,
                "format": "json",
                "addressdetails": 1,
                "extratags": 1,
                "limit": 3,
                "countrycodes": "th",
            })
        )
        req = urllib.request.Request(url, headers={"User-Agent": "SeeSpeakGlasses/4.6 (Thailand Assistive Vision Project)"})
        with urllib.request.urlopen(req, timeout=4.5) as resp:
            items = json.loads(resp.read().decode("utf-8", errors="ignore"))
        out = []
        for it in (items or [])[:2]:
            dname = (it.get("display_name") or "").strip()
            ex = it.get("extratags") or {}
            phone = ex.get("phone") or ex.get("contact:phone") or ""
            hrs = ex.get("opening_hours") or ""
            web = ex.get("website") or ex.get("contact:website") or ""
            extra_parts = []
            if phone:
                extra_parts.append(f"โทร: {phone}")
            if hrs:
                extra_parts.append(f"เวลาเปิด-ปิด: {hrs}")
            if web:
                extra_parts.append(f"เว็บ: {web}")
            if dname:
                out.append(f"[แผนที่ประเทศไทย OSM] {dname}" + (f" | {' | '.join(extra_parts)}" if extra_parts else ""))
        return out
    except Exception as exc:
        logger.debug("OSM Thailand err: %s", exc)
        return []


def _fetch_wongnai_place(query: str) -> list[str]:
    """ค้นหาร้านอาหาร/ร้านค้าไทยฟรีจาก Wongnai Structured JSON (มีแคช 10 นาทีกัน 403)"""
    cq = _clean_place_query(query)
    if len(cq) < 2:
        return []
    now = time.time()
    cached = _wongnai_cache.get(cq.lower())
    if cached and (now - cached[0] < 600.0):
        return cached[1]
    try:
        url = f"https://www.wongnai.com/restaurants?q={urllib.parse.quote(cq)}&rerank=false&domain=1"
        req = urllib.request.Request(
            url,
            headers={
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36",
                "Accept-Language": "th-TH,th;q=0.9",
            },
        )
        with urllib.request.urlopen(req, timeout=4.5) as resp:
            txt = resp.read().decode("utf-8", errors="ignore")
        dec = json.JSONDecoder()
        pos = 0
        found: list[tuple[int, str]] = []
        q_compact = cq.replace(" ", "").lower()
        while True:
            idx = txt.find('"entities":[', pos)
            if idx < 0:
                break
            arr_start = idx + len('"entities":')
            try:
                arr, end_pos = dec.raw_decode(txt, arr_start)
                pos = end_pos
                if isinstance(arr, list) and arr and isinstance(arr[0], dict) and isinstance(arr[0].get("contact"), dict):
                    for ent in arr:
                        if not isinstance(ent, dict) or not isinstance(ent.get("contact"), dict):
                            continue
                        c = ent["contact"]
                        name = (ent.get("displayName") or ent.get("name") or "").strip()
                        if not name:
                            continue
                        addr = c.get("address") or {}
                        addr_str = " ".join(
                            p.strip()
                            for p in (
                                addr.get("street") or "",
                                addr.get("hint") or "",
                                (addr.get("district") or {}).get("name") or "",
                                (addr.get("city") or {}).get("name") or "",
                            )
                            if p and p.strip()
                        )
                        phones = c.get("callablePhoneNumbers") or []
                        phone_str = ", ".join(phones) if phones else (c.get("phoneno") or c.get("callablePhoneno") or "")
                        hrs = ""
                        hlist = ent.get("hours") or []
                        if isinstance(hlist, list) and hlist and isinstance(hlist[0], dict):
                            hrs = f"{hlist[0].get('from', '')}-{hlist[0].get('to', '')}".strip("-")
                        if not hrs and isinstance(ent.get("workingHoursStatus"), dict):
                            hrs = ent["workingHoursStatus"].get("message") or ""
                        favs = [f.get("name", "") for f in (ent.get("topFavourites") or [])[:3] if isinstance(f, dict) and f.get("name")]
                        n_compact = name.replace(" ", "").lower()
                        score = (10 if q_compact in n_compact else 0) + (3 if phone_str else 0)
                        line = (
                            f"[Wongnai] ร้าน {name} | โทร: {phone_str or '-'} | "
                            f"ที่อยู่: {addr_str or '-'} | เวลา: {hrs or '-'}"
                            + (f" | เมนูแนะนำ: {', '.join(favs)}" if favs else "")
                        )
                        found.append((score, line))
                    if found:
                        break
            except Exception:
                pos = arr_start + 1
        found.sort(key=lambda x: x[0], reverse=True)
        res = [line for _, line in found[:3]]
        _wongnai_cache[cq.lower()] = (now, res)
        return res
    except Exception as exc:
        logger.debug("Wongnai search skipped: %s", exc)
        return []


async def tool_search_web_and_news(query: str, topic: str = "general") -> dict:
    """SuperSearch V4.6.0: Google Search+Maps (Serper/Tavily/Brave/CSE) + ราคาทองไทยสด + OSM Thailand + Wongnai + Google News + Wikipedia!"""
    runtime_state["web_searches"] += 1
    q = (query or "").strip()
    is_top = (topic or "").strip().lower() == "top_news" or any(
        w in q for w in ("ข่าวเด่นวันนี้", "ข่าวด่วนวันนี้", "ข่าววันนี้มีอะไรบ้าง", "สรุปข่าววันนี้")
    )
    if is_top:
        headlines = await asyncio.to_thread(_fetch_google_news_th, "", True)
        return {
            "ok": bool(headlines),
            "source": "Google News Thailand",
            "date_thai": format_thai_datetime()["date_thai"],
            "headlines": headlines,
            "summary_thai": "ข่าวเด่นประเทศไทยวันนี้:\n- " + "\n- ".join(headlines) if headlines else "ไม่สามารถดึงข่าวล่าสุดได้ชั่วคราว",
        }

    # ตรวจแคช 5 นาที (ตอบ 0ms สำหรับคำถามซ้ำและประหยัดโควตา!)
    cache_key = f"{(topic or 'general').lower()}::{q.lower()}"
    now = time.time()
    cached = _search_cache.get(cache_key)
    if cached and (now - cached[0] < 300.0):
        return cached[1]

    parts: list[str] = []
    sources_used: list[str] = []
    is_place = _is_place_or_phone_query(q, topic)
    is_gold = any(w in q for w in ("ราคาทอง", "ทองคำ", "ทองรูปพรรณ", "ทองแท่ง"))
    is_realtime_q = is_gold or any(w in q for w in ("วันนี้", "ล่าสุด", "ราคา", "ข่าว", "ผลบอล", "หวย", "สลาก", "พยากรณ์", "หุ้น", "น้ำมัน"))

    # ชั้น 0: ราคาทองคำไทยสมาคมฯ สด (0.2 วิ แม่นถึงหลักบาท!)
    if is_gold:
        gold_txt = await asyncio.to_thread(_fetch_thai_gold_price)
        if gold_txt:
            parts.append(gold_txt)
            sources_used.append("ThaiGoldAPI")

    # ชั้น 1: Official Real Google Search / Google Maps API (ถ้าตั้งคีย์ไว้ใน Render Env)
    tier1_hits: list[str] = []
    if SERPER_API_KEY:
        tier1_hits = await asyncio.to_thread(_fetch_serper_google, q, is_place)
        if tier1_hits:
            sources_used.append("GoogleSearch+Maps(Serper)")
    if not tier1_hits and TAVILY_API_KEY:
        tier1_hits = await asyncio.to_thread(_fetch_tavily_search, q)
        if tier1_hits:
            sources_used.append("TavilyWeb")
    if not tier1_hits and BRAVE_API_KEY:
        tier1_hits = await asyncio.to_thread(_fetch_brave_search, q)
        if tier1_hits:
            sources_used.append("BraveSearch")
    if not tier1_hits and GOOGLE_CSE_API_KEY and GOOGLE_CSE_CX:
        tier1_hits = await asyncio.to_thread(_fetch_google_cse, q)
        if tier1_hits:
            sources_used.append("GoogleCSE")

    if tier1_hits:
        parts.append("ผลค้นหา Google Search / เว็บล่าสุด:\n" + "\n".join(tier1_hits[:8]))

    # ชั้น 2: ฟรีไม่ใช้คีย์ (ทำงานคู่ขนานเมื่อไม่มี Tier 1 หรือหาข้อมูลเสริมสถานที่/ข่าว/วิกิพีเดีย!)
    if not tier1_hits:
        tasks = [asyncio.to_thread(_fetch_google_news_th, q, False)]
        task_names = ["news"]
        if is_place:
            tasks.append(asyncio.to_thread(_fetch_osm_thailand_poi, q))
            task_names.append("osm")
            tasks.append(asyncio.to_thread(_fetch_wongnai_place, q))
            task_names.append("wongnai")
        if not is_realtime_q:
            tasks.append(asyncio.to_thread(_fetch_wikipedia_summary, q, "th"))
            task_names.append("wiki_th")

        results = await asyncio.gather(*tasks)
        res_map = dict(zip(task_names, results))

        if res_map.get("wongnai"):
            parts.append("ข้อมูลร้านอาหาร/สถานที่ในไทย (Wongnai):\n" + "\n".join(res_map["wongnai"]))
            sources_used.append("Wongnai-TH")
        if res_map.get("osm"):
            parts.append("ข้อมูลแผนที่และสถานที่ในไทย (OpenStreetMap):\n" + "\n".join(res_map["osm"]))
            sources_used.append("OSM-Thailand")
        if res_map.get("news"):
            parts.append("ข่าว/ข้อมูลอัปเดตล่าสุดจาก Google News:\n- " + "\n- ".join(res_map["news"][:5]))
            sources_used.append("GoogleNews-TH")
        if res_map.get("wiki_th"):
            parts.append(res_map["wiki_th"])
            sources_used.append("Wikipedia-TH")
        elif not is_realtime_q and not parts:
            en_hit = await asyncio.to_thread(_fetch_wikipedia_summary, q, "en")
            if en_hit:
                parts.append("[ข้อมูลอ้างอิงภาษาอังกฤษ — กรุณาแปลและสรุปตอบเป็นภาษาไทยเท่านั้น ห้ามพูดภาษาอังกฤษ]: " + en_hit)
                sources_used.append("Wikipedia-EN")

    if not parts:
        extra_hint = (
            "" if (SERPER_API_KEY or TAVILY_API_KEY or BRAVE_API_KEY)
            else " (หมายเหตุระบบ: ยังไม่ได้ใส่คีย์ฟรี SERPER_API_KEY ใน Render สำหรับค้นร้านค้ารายย่อยบน Google Maps)"
        )
        return {
            "ok": False,
            "query": q,
            "sources": sources_used,
            "summary_thai": f"ไม่พบข้อมูลออนไลน์ที่ตรงกับ '{q}' ในขณะนี้{extra_hint} ให้แจ้งผู้ใช้ตามตรงอย่างสุภาพเป็นภาษาไทย ห้ามเดาเบอร์โทรหรือที่อยู่เด็ดขาด",
        }

    final_res = {
        "ok": True,
        "query": q,
        "sources": sources_used,
        "date_thai": format_thai_datetime()["date_thai"],
        "summary_thai": "\n\n".join(parts)[:2600],
    }
    _search_cache[cache_key] = (now, final_res)
    if len(_search_cache) > 80:
        oldest_k = next(iter(_search_cache))
        _search_cache.pop(oldest_k, None)
    return final_res


def _translate_wttr_desc_th(desc: str) -> str:
    low = (desc or "").strip().lower()
    if "thunder" in low:
        return "มีพายุฝนฟ้าคะนอง"
    if "heavy rain" in low:
        return "ฝนตกหนัก"
    if "rain" in low or "drizzle" in low or "shower" in low:
        return "มีฝนตก"
    if "overcast" in low:
        return "มีเมฆมาก ครึ้มฟ้าครึ้มฝน"
    if "cloud" in low:
        return "มีเมฆเป็นบางส่วน"
    if "mist" in low or "fog" in low or "haze" in low or "smoke" in low:
        return "มีหมอกบางๆ / ฟ้าหลัว"
    if "clear" in low or "sunny" in low:
        return "ท้องฟ้าแจ่มใส"
    return "อากาศทั่วไปปกติ"


def _fetch_weather_sync(location: str) -> dict:
    """V4.7.2 Bulletproof 3-Tier Weather: Open-Meteo -> wttr.in -> Serper Google Weather (กัน Render 429 100%!) + แคช 10 นาที"""
    loc_raw = (location or "รังสิต").strip()
    loc_key = loc_raw.lower().replace("จังหวัด", "").replace("อำเภอ", "").replace("เขต", "").replace(" ", "")
    now = time.time()
    cached = _weather_cache.get(loc_key)
    if cached and (now - cached[0] < 600.0):
        return cached[1]

    display_name, lat, lon = None, None, None
    for k, (nm, la, lo) in THAI_CITY_COORDS.items():
        if k in loc_key or loc_key in k:
            display_name, lat, lon = nm, la, lo
            break

    if lat is None:
        try:
            geo_url = f"https://geocoding-api.open-meteo.com/v1/search?name={urllib.parse.quote(loc_raw)}&count=1&language=th&format=json"
            gdata = json.loads(_http_get_bytes(geo_url, timeout=3.5).decode("utf-8", errors="ignore"))
            results = gdata.get("results") or []
            if results:
                display_name = results[0].get("name") or loc_raw
                lat = results[0]["latitude"]
                lon = results[0]["longitude"]
        except Exception as exc:
            logger.debug("Open-Meteo geocoding skipped: %s", exc)
        if lat is None:
            display_name = loc_raw or "รังสิต ปทุมธานี"
            lat, lon = 13.9888, 100.6186

    # ชั้น 1: Open-Meteo API
    try:
        w_url = (
            f"https://api.open-meteo.com/v1/forecast?latitude={lat}&longitude={lon}"
            "&current=temperature_2m,relative_humidity_2m,apparent_temperature,precipitation,weather_code,wind_speed_10m"
            "&hourly=precipitation_probability&daily=temperature_2m_max,temperature_2m_min,precipitation_probability_max"
            "&forecast_days=1&timezone=Asia%2FBangkok"
        )
        w = json.loads(_http_get_bytes(w_url, timeout=2.5).decode("utf-8", errors="ignore"))
        cur = w.get("current", {})
        daily = w.get("daily", {})
        temp = cur.get("temperature_2m")
        if temp is not None:
            feels = cur.get("apparent_temperature")
            hum = cur.get("relative_humidity_2m")
            wind = cur.get("wind_speed_10m")
            wcode = int(cur.get("weather_code", 0) or 0)
            desc = WMO_WEATHER_TH.get(wcode, "มีเมฆบางส่วน")
            rain_prob = (daily.get("precipitation_probability_max") or [0])[0]
            t_max = (daily.get("temperature_2m_max") or [temp])[0]
            t_min = (daily.get("temperature_2m_min") or [temp])[0]
            advice = "ควรพกร่มติดตัวไว้ด้วย" if (rain_prob or 0) >= 45 else "อากาศเหมาะกับการเดินทาง"
            res = {
                "ok": True,
                "source": "Open-Meteo",
                "location": display_name,
                "temperature_c": temp,
                "feels_like_c": feels,
                "humidity_pct": hum,
                "rain_probability_pct": rain_prob,
                "weather_thai": desc,
                "summary_thai": (
                    f"สภาพอากาศที่{display_name} ตอนนี้{desc} อุณหภูมิ {temp} องศาเซลเซียส "
                    f"(รู้สึกร้อนเหมือน {feels} องศา) ความชื้น {hum} เปอร์เซ็นต์ "
                    f"สูงสุดวันนี้ {t_max} ต่ำสุด {t_min} องศา โอกาสฝนตก {rain_prob} เปอร์เซ็นต์ ลม {wind} กม./ชม. {advice}"
                ),
            }
            _weather_cache[loc_key] = (now, res)
            return res
    except Exception as exc:
        logger.warning("Open-Meteo fallback triggered (%s) -> trying wttr.in", exc)

    # ชั้น 2: wttr.in JSON API (ฟรี ไม่มีโควตา IP ร่วม Render!)
    try:
        wttr_url = f"https://wttr.in/{lat:.4f},{lon:.4f}?format=j1"
        wd = json.loads(_http_get_bytes(wttr_url, timeout=4.2).decode("utf-8", errors="ignore"))
        cc = (wd.get("current_condition") or [{}])[0]
        day0 = (wd.get("weather") or [{}])[0]
        temp = cc.get("temp_C")
        if temp is not None:
            feels = cc.get("FeelsLikeC", temp)
            hum = cc.get("humidity", "-")
            wind = cc.get("windspeedKmph", "-")
            raw_desc = ((cc.get("weatherDesc") or [{}])[0]).get("value", "")
            desc = _translate_wttr_desc_th(raw_desc)
            t_max = day0.get("maxtempC", temp)
            t_min = day0.get("mintempC", temp)
            hourly = day0.get("hourly") or []
            rain_prob = max([int(h.get("chanceofrain", 0) or 0) for h in hourly], default=0)
            advice = "ควรพกร่มติดตัวไว้ด้วย" if rain_prob >= 45 else "อากาศเหมาะกับการเดินทาง"
            res = {
                "ok": True,
                "source": "wttr.in",
                "location": display_name,
                "temperature_c": temp,
                "feels_like_c": feels,
                "humidity_pct": hum,
                "rain_probability_pct": rain_prob,
                "weather_thai": desc,
                "summary_thai": (
                    f"สภาพอากาศที่{display_name} ตอนนี้{desc} อุณหภูมิ {temp} องศาเซลเซียส "
                    f"(รู้สึกร้อนเหมือน {feels} องศา) ความชื้น {hum} เปอร์เซ็นต์ "
                    f"สูงสุดวันนี้ {t_max} ต่ำสุด {t_min} องศา โอกาสฝนตก {rain_prob} เปอร์เซ็นต์ ลม {wind} กม./ชม. {advice}"
                ),
            }
            _weather_cache[loc_key] = (now, res)
            return res
    except Exception as exc:
        logger.warning("wttr.in fallback triggered (%s) -> trying Serper Google Weather", exc)

    # ชั้น 3: Serper Google Weather (กรมอุตุฯ / Google สด 100%!)
    if SERPER_API_KEY:
        hits = _fetch_serper_google(f"สภาพอากาศ {display_name} วันนี้", is_place=False)
        if hits:
            res = {
                "ok": True,
                "source": "GoogleWeather(Serper)",
                "location": display_name,
                "summary_thai": f"ข้อมูลสภาพอากาศล่าสุดที่{display_name}:\n" + "\n".join(hits[:4]),
            }
            _weather_cache[loc_key] = (now, res)
            return res

    raise RuntimeError("All 3 weather providers failed")


async def tool_get_thai_weather(location: str = "รังสิต") -> dict:
    try:
        return await asyncio.to_thread(_fetch_weather_sync, location)
    except Exception as exc:
        logger.warning("Weather API err: %s", exc)
        return {"ok": False, "summary_thai": "ไม่สามารถดึงข้อมูลสภาพอากาศได้ในขณะนี้"}


def _fetch_currency_sync(amount: float, from_cur: str, to_cur: str = "THB") -> dict:
    def _norm(c: str) -> str:
        s = (c or "THB").strip().lower()
        for alias, iso in CURRENCY_ALIASES.items():
            if alias == s or alias in s:
                return iso
        return s.upper()[:3]

    src = _norm(from_cur)
    dst = _norm(to_cur)
    now = time.time()
    if _fx_cache["rates"] is None or (now - _fx_cache["ts"] > 600):
        data = json.loads(_http_get_bytes("https://open.er-api.com/v6/latest/THB", timeout=5.0).decode("utf-8"))
        _fx_cache["rates"] = data.get("rates", {})
        _fx_cache["ts"] = now

    rates = _fx_cache["rates"] or {}
    if src not in rates or dst not in rates:
        return {"ok": False, "summary_thai": f"ไม่พบอัตราแลกเปลี่ยนของสกุลเงิน {from_cur} หรือ {to_cur}"}

    # แปลง src -> THB -> dst
    in_thb = float(amount) / float(rates[src])
    converted = in_thb * float(rates[dst])
    unit_rate = (1.0 / float(rates[src])) * float(rates[dst])
    return {
        "ok": True,
        "amount": amount,
        "from": src,
        "to": dst,
        "converted": round(converted, 2),
        "unit_rate": round(unit_rate, 4),
        "summary_thai": f"{amount:,.2f} {src} เท่ากับประมาณ {converted:,.2f} {dst} (อัตรา 1 {src} = {unit_rate:,.4f} {dst})",
    }


async def tool_convert_currency(amount: float, from_currency: str, to_currency: str = "THB") -> dict:
    try:
        return await asyncio.to_thread(_fetch_currency_sync, float(amount), from_currency, to_currency)
    except Exception as exc:
        logger.warning("Currency API err: %s", exc)
        return {"ok": False, "summary_thai": "ไม่สามารถดึงอัตราแลกเปลี่ยนได้ชั่วคราว"}


# Safe AST Math Evaluator (ป้องกันโค้ดอันตราย 100%)
_SAFE_BINOPS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.FloorDiv: operator.floordiv,
    ast.Mod: operator.mod,
    ast.Pow: operator.pow,
}
_SAFE_UNARY = {ast.UAdd: operator.pos, ast.USub: operator.neg}
_SAFE_FUNCS = {"sqrt": math.sqrt, "abs": abs, "round": round}


def _eval_math_node(node: ast.AST) -> float:
    if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
        return float(node.value)
    if isinstance(node, ast.BinOp) and type(node.op) in _SAFE_BINOPS:
        left = _eval_math_node(node.left)
        right = _eval_math_node(node.right)
        if isinstance(node.op, ast.Pow) and abs(right) > 100:
            raise ValueError("exponent too large")
        return float(_SAFE_BINOPS[type(node.op)](left, right))
    if isinstance(node, ast.UnaryOp) and type(node.op) in _SAFE_UNARY:
        return float(_SAFE_UNARY[type(node.op)](_eval_math_node(node.operand)))
    if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id in _SAFE_FUNCS:
        args = [_eval_math_node(a) for a in node.args]
        return float(_SAFE_FUNCS[node.func.id](*args))
    raise ValueError("unsupported math syntax")


def tool_calculate_math(expression: str) -> dict:
    try:
        expr = (expression or "").strip().replace("×", "*").replace("÷", "/").replace(",", "")
        if not expr or len(expr) > 100:
            return {"ok": False, "summary_thai": "สมการไม่ถูกต้อง"}
        tree = ast.parse(expr, mode="eval")
        val = _eval_math_node(tree.body)
        if math.isfinite(val):
            fmt = f"{int(val):,}" if abs(val - round(val)) < 1e-9 else f"{val:,.2f}"
            return {"ok": True, "expression": expr, "result": round(val, 4), "summary_thai": f"คำนวณ {expr} ได้เท่ากับ {fmt}"}
        return {"ok": False, "summary_thai": "ไม่สามารถคำนวณค่านี้ได้"}
    except Exception as exc:
        return {"ok": False, "summary_thai": f"ไม่สามารถคำนวณสมการ '{expression}' ได้ ({exc})"}


# ---------------------------------------------------------------------------
# 4. ระบบส่งแจ้งเตือนฉุกเฉิน SOS (ntfy Push+Photo ฟรี + Telegram Photo + LINE + Webhook + Dashboard)
# ---------------------------------------------------------------------------
def build_ntfy_payload(
    topic: str,
    caption: str,
    sos_id: str,
    has_photo: bool,
    base_url: str,
    phone: str = "",
) -> Optional[dict]:
    clean_topic = re.sub(r"[^A-Za-z0-9_\-]", "", (topic or "").strip())
    if not clean_topic:
        return None
    actions: list[dict[str, str]] = []
    if base_url:
        actions.append({"action": "view", "label": "เปิดดูภาพและแดชบอร์ด", "url": f"{base_url}/dashboard"})
    clean_phone = re.sub(r"[^0-9+]", "", phone or "")
    if len(clean_phone) >= 8:
        actions.append({"action": "view", "label": f"โทร {clean_phone}", "url": f"tel:{clean_phone}"})
    payload: dict[str, Any] = {
        "topic": clean_topic,
        "title": "🚨 SeeSpeak SOS แจ้งเหตุฉุกเฉิน!",
        "message": caption,
        "priority": 5,
        "tags": ["rotating_light", "sos"],
    }
    if base_url:
        payload["click"] = f"{base_url}/dashboard"
        if has_photo:
            payload["attach"] = f"{base_url}/sos-photo/{sos_id}.jpg"
    if actions:
        payload["actions"] = actions
    return payload


def _send_ntfy_sos_sync(
    topic: str,
    caption: str,
    sos_id: str,
    has_photo: bool,
    base_url: str,
    phone: str = "",
) -> str:
    payload = build_ntfy_payload(topic, caption, sos_id, has_photo, base_url, phone)
    if not payload:
        return ""
    clean_topic = payload["topic"]
    headers = {
        "Content-Type": "application/json",
        "User-Agent": "SeeSpeak/4.3 (+https://seespeak-relay.onrender.com)",
    }
    req = urllib.request.Request(
        "https://ntfy.sh",
        data=json.dumps(payload, ensure_ascii=False).encode("utf-8"),
        headers=headers,
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=4.0) as r:
        body = r.read().decode("utf-8", errors="ignore")
        logger.info("🔔 ntfy.sh HTTP %d topic=%s resp=%s", r.status, clean_topic, body[:120])
        if 200 <= r.status < 300:
            return f"ntfy({clean_topic})"
    return ""


def _send_telegram_sos_sync(
    caption: str,
    jpeg_bytes: bytes,
    bot_token: str = "",
    chat_id: str = "",
    filename: str = "seespeak_sos.jpg",
) -> str:
    tok = (bot_token or TELEGRAM_BOT_TOKEN).strip()
    cid = (chat_id or TELEGRAM_CHAT_ID).strip()
    if not tok or not cid:
        return ""
    if jpeg_bytes:
        boundary = f"----SeeSpeakSOS{uuid.uuid4().hex}"
        body = bytearray()
        for k, v in [("chat_id", cid), ("caption", caption)]:
            body.extend(f"--{boundary}\r\nContent-Disposition: form-data; name=\"{k}\"\r\n\r\n{v}\r\n".encode("utf-8"))
        body.extend(
            f"--{boundary}\r\nContent-Disposition: form-data; name=\"photo\"; filename=\"{filename}\"\r\n"
            f"Content-Type: image/jpeg\r\n\r\n".encode("utf-8")
        )
        body.extend(jpeg_bytes)
        body.extend(f"\r\n--{boundary}--\r\n".encode("utf-8"))
        url = f"https://api.telegram.org/bot{tok}/sendPhoto"
        req = urllib.request.Request(url, data=bytes(body), headers={"Content-Type": f"multipart/form-data; boundary={boundary}"}, method="POST")
    else:
        url = f"https://api.telegram.org/bot{tok}/sendMessage"
        payload = json.dumps({"chat_id": cid, "text": caption}).encode("utf-8")
        req = urllib.request.Request(url, data=payload, headers={"Content-Type": "application/json"}, method="POST")
    with urllib.request.urlopen(req, timeout=4.5) as r:
        if 200 <= r.status < 300:
            return "Telegram"
    return ""


def _send_line_sos_sync(caption: str, sos_id: str, has_photo: bool, base_url: str) -> str:
    if not LINE_CHANNEL_ACCESS_TOKEN or not LINE_TARGET_ID:
        return ""
    messages: list[dict[str, Any]] = [{"type": "text", "text": caption}]
    if has_photo and base_url:
        photo_url = f"{base_url}/sos-photo/{sos_id}.jpg"
        messages.append({
            "type": "image",
            "originalContentUrl": photo_url,
            "previewImageUrl": photo_url,
        })
    payload = json.dumps({"to": LINE_TARGET_ID, "messages": messages}).encode("utf-8")
    req = urllib.request.Request(
        "https://api.line.me/v2/bot/message/push",
        data=payload,
        headers={
            "Content-Type": "application/json",
            "Authorization": f"Bearer {LINE_CHANNEL_ACCESS_TOKEN}",
        },
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=4.5) as r:
        if 200 <= r.status < 300:
            return "LINE"
    return ""


def _send_webhook_sos_sync(caption: str, bat_pct: Optional[int], sos_id: str, base_url: str, webhook_url: str = "") -> str:
    target = (webhook_url or SOS_WEBHOOK_URL).strip()
    if not target or not (target.startswith("https://") or target.startswith("http://")):
        return ""
    photo_url = f"{base_url}/sos-photo/{sos_id}.jpg" if base_url else ""
    payload = json.dumps({
        "content": caption + (f"\n📷 ภาพล่าสุด: {photo_url}" if photo_url else ""),
        "text": caption,
        "sos_id": sos_id,
        "battery_pct": bat_pct,
        "photo_url": photo_url,
    }, ensure_ascii=False).encode("utf-8")
    req = urllib.request.Request(
        target,
        data=payload,
        headers={"Content-Type": "application/json", "User-Agent": "SeeSpeak/4.1"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=4.5) as r:
        if 200 <= r.status < 300:
            return "Webhook"
    return ""


async def tool_send_sos_alert(
    message: str,
    bat_pct: Optional[int],
    bat_mv: Optional[int],
    latest_jpeg_b64: str,
    sos_cfg: Optional[dict] = None,
    public_base_url: str = "",
) -> dict:
    runtime_state["sos_alerts_sent"] += 1
    dt = format_thai_datetime()
    sos_id = uuid.uuid4().hex[:10]
    cfg = sos_cfg or {}
    saved_cg = dashboard_state.get("caregiver") or {}
    care_name = (cfg.get("name") or saved_cg.get("name") or "").strip()
    care_phone = (cfg.get("phone") or saved_cg.get("phone") or "").strip()
    ntfy_topic = (cfg.get("ntfy") or saved_cg.get("ntfy") or "").strip() or NTFY_DEFAULT_TOPIC
    extra_ch = (cfg.get("extra") or saved_cg.get("extra") or "").strip()
    base_url = (public_base_url or PUBLIC_BASE_URL or "https://seespeak-relay.onrender.com").strip().rstrip("/")

    msg_clean = (message or "ขอความช่วยเหลือฉุกเฉินจากผู้ใช้งานแว่นตา SeeSpeak").strip()
    bat_txt = f"{bat_pct}%" if bat_pct is not None else "ไม่ทราบ"
    v_txt = f" ({bat_mv/1000.0:.2f}V)" if (bat_mv and bat_mv > 2000) else ""
    jpeg_bytes = b""
    if latest_jpeg_b64:
        try:
            jpeg_bytes = base64.b64decode(latest_jpeg_b64)
        except Exception:
            jpeg_bytes = b""
    if not jpeg_bytes and dashboard_state["latest_jpeg_bytes"]:
        jpeg_bytes = dashboard_state["latest_jpeg_bytes"]

    care_line = ""
    if care_name or care_phone:
        care_line = f"\nผู้ดูแล: {care_name or '-'} {('(' + care_phone + ')') if care_phone else ''}".strip()

    caption = (
        f"🚨 แจ้งเตือนฉุกเฉิน SOS จากแว่น SeeSpeak!\n"
        f"ข้อความ: {msg_clean}\n"
        f"เวลา: {dt['summary_thai']}\n"
        f"แบตเตอรี่แว่น: {bat_txt}{v_txt}"
        + (f"\n{care_line}" if care_line else "")
    )

    if jpeg_bytes:
        dashboard_state["sos_photos"][sos_id] = jpeg_bytes
        if len(dashboard_state["sos_photos"]) > 10:
            oldest = next(iter(dashboard_state["sos_photos"]))
            del dashboard_state["sos_photos"][oldest]

    channels_sent = ["Dashboard"]
    sos_errors: list[str] = []

    async def _safe_run(fn, *args):
        try:
            return await asyncio.to_thread(fn, *args)
        except Exception as exc:
            err_msg = f"{fn.__name__}: {exc}"
            sos_errors.append(err_msg)
            logger.warning("SOS channel error (%s)", err_msg)
            return ""

    # แยกช่องทางเสริมที่ผู้ใช้กรอกจากหน้า SeeSpeak-Setup (รองรับ Webhook URL, Telegram BOT_TOKEN:CHAT_ID, หรือ Chat ID เดี่ยว)
    extra_webhook = ""
    extra_tg_tok = ""
    extra_tg_cid = ""
    if extra_ch:
        if extra_ch.startswith("https://") or extra_ch.startswith("http://"):
            extra_webhook = extra_ch
        elif extra_ch.count(":") >= 2:
            # รูปแบบ <bot_id>:<bot_secret>:<chat_id>
            p_tok, p_cid = extra_ch.rsplit(":", 1)
            extra_tg_tok, extra_tg_cid = p_tok.strip(), p_cid.strip()
        elif re.fullmatch(r"-?\d{5,20}", extra_ch) and TELEGRAM_BOT_TOKEN:
            extra_tg_tok, extra_tg_cid = TELEGRAM_BOT_TOKEN, extra_ch

    tasks = [
        _safe_run(_send_ntfy_sos_sync, ntfy_topic, caption, sos_id, bool(jpeg_bytes), base_url, care_phone),
        _safe_run(_send_telegram_sos_sync, caption, jpeg_bytes),
        _safe_run(_send_line_sos_sync, caption, sos_id, bool(jpeg_bytes), base_url),
        _safe_run(_send_webhook_sos_sync, caption, bat_pct, sos_id, base_url),
    ]
    if extra_tg_tok and extra_tg_cid:
        tasks.append(_safe_run(_send_telegram_sos_sync, caption, jpeg_bytes, extra_tg_tok, extra_tg_cid))
    if extra_webhook:
        tasks.append(_safe_run(_send_webhook_sos_sync, caption, bat_pct, sos_id, base_url, extra_webhook))

    results = await asyncio.gather(*tasks)
    for ch in results:
        if ch and ch not in channels_sent:
            channels_sent.append(ch)
    runtime_state["last_sos_error"] = "; ".join(sos_errors) if sos_errors else None

    ntfy_payload_obj = build_ntfy_payload(ntfy_topic, caption, sos_id, bool(jpeg_bytes), base_url, care_phone)
    ntfy_delivered_by_server = any(ch.startswith("ntfy(") for ch in channels_sent)
    ntfy_fallback_payload = None
    if ntfy_payload_obj and not ntfy_delivered_by_server:
        # Render ไอพีร่วมติด 429 -> ส่งต่อให้แว่น (0x14) หรือเบราว์เซอร์ยิงเข้า ntfy.sh จากไอพีผู้ใช้โดยตรง (200 OK 100%!)
        ntfy_fallback_payload = ntfy_payload_obj
        channels_sent.append(f"ntfy-direct({ntfy_payload_obj['topic']})")

    dashboard_state["sos_history"].insert(
        0,
        {
            "id": sos_id,
            "time": f"{dt['date_thai']} {dt['time_24h']}",
            "message": msg_clean,
            "caregiver": care_name,
            "bat_pct": bat_pct,
            "channels": channels_sent,
            "has_photo": bool(jpeg_bytes),
        },
    )
    del dashboard_state["sos_history"][15:]
    logger.warning("🚨 SOS Alert [%s] sent via %s: %s", sos_id, channels_sent, msg_clean)
    ch_str = ", ".join(channels_sent)
    to_who = f"คุณ{care_name}" if care_name else "ผู้ดูแล"
    return {
        "ok": True,
        "sos_id": sos_id,
        "channels": channels_sent,
        "photo_attached": bool(jpeg_bytes),
        "ntfy_fallback_payload": ntfy_fallback_payload,
        "summary_thai": f"ส่งสัญญาณขอความช่วยเหลือฉุกเฉินพร้อมภาพถ่ายล่าสุดไปหา{to_who}ผ่าน {ch_str} เรียบร้อยแล้ว",
    }


# ---------------------------------------------------------------------------
# 4B. ระบบส่งข้อความปกติถึงญาติ/ครอบครัว (Non-SOS Priority 3 + Optional Photo + Two-Way Reply)
# ---------------------------------------------------------------------------
def build_ntfy_message_payload(
    topic: str,
    recipient: str,
    caption: str,
    msg_id: str,
    has_photo: bool,
    base_url: str,
    phone: str = "",
) -> Optional[dict]:
    clean_topic = re.sub(r"[^A-Za-z0-9_\-]", "", (topic or "").strip())
    if not clean_topic:
        return None
    rec_label = (recipient or "").strip() or "ผู้ดูแล"
    actions: list[dict[str, str]] = []
    if base_url:
        actions.append({
            "action": "view",
            "label": "💬 ตอบกลับออกหูแว่น",
            "url": f"{base_url}/dashboard#talkback",
        })
    clean_phone = re.sub(r"[^0-9+]", "", phone or "")
    if len(clean_phone) >= 8:
        actions.append({"action": "view", "label": f"โทร {clean_phone}", "url": f"tel:{clean_phone}"})
    payload: dict[str, Any] = {
        "topic": clean_topic,
        "title": f"ถึง{rec_label}",
        "message": caption,
        "priority": 3,
        "tags": ["speech_balloon"],
    }
    if base_url:
        payload["click"] = f"{base_url}/dashboard#talkback"
        if has_photo:
            payload["attach"] = f"{base_url}/msg-photo/{msg_id}.jpg"
    if actions:
        payload["actions"] = actions
    return payload


def _send_ntfy_msg_sync(
    topic: str,
    recipient: str,
    caption: str,
    msg_id: str,
    has_photo: bool,
    base_url: str,
    phone: str = "",
) -> str:
    payload = build_ntfy_message_payload(topic, recipient, caption, msg_id, has_photo, base_url, phone)
    if not payload:
        return ""
    clean_topic = payload["topic"]
    headers = {
        "Content-Type": "application/json",
        "User-Agent": f"SeeSpeak/{RELAY_VERSION} (+https://seespeak-relay.onrender.com)",
    }
    req = urllib.request.Request(
        "https://ntfy.sh",
        data=json.dumps(payload, ensure_ascii=False).encode("utf-8"),
        headers=headers,
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=4.0) as r:
        body = r.read().decode("utf-8", errors="ignore")
        logger.info("💬 ntfy.sh Message HTTP %d topic=%s resp=%s", r.status, clean_topic, body[:120])
        if 200 <= r.status < 300:
            return f"ntfy({clean_topic})"
    return ""


def _send_line_msg_sync(caption: str, msg_id: str, has_photo: bool, base_url: str) -> str:
    if not LINE_CHANNEL_ACCESS_TOKEN or not LINE_TARGET_ID:
        return ""
    messages: list[dict[str, Any]] = [{"type": "text", "text": caption}]
    if has_photo and base_url:
        photo_url = f"{base_url}/msg-photo/{msg_id}.jpg"
        messages.append({
            "type": "image",
            "originalContentUrl": photo_url,
            "previewImageUrl": photo_url,
        })
    payload = json.dumps({"to": LINE_TARGET_ID, "messages": messages}).encode("utf-8")
    req = urllib.request.Request(
        "https://api.line.me/v2/bot/message/push",
        data=payload,
        headers={
            "Content-Type": "application/json",
            "Authorization": f"Bearer {LINE_CHANNEL_ACCESS_TOKEN}",
        },
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=4.5) as r:
        if 200 <= r.status < 300:
            return "LINE"
    return ""


def _send_webhook_msg_sync(
    caption: str,
    msg_id: str,
    has_photo: bool,
    base_url: str,
    webhook_url: str = "",
) -> str:
    target = (webhook_url or SOS_WEBHOOK_URL).strip()
    if not target or not (target.startswith("https://") or target.startswith("http://")):
        return ""
    photo_url = f"{base_url}/msg-photo/{msg_id}.jpg" if (has_photo and base_url) else ""
    content_txt = caption + (f"\n📷 {photo_url}" if photo_url else "")
    payload = json.dumps({
        "content": content_txt,
        "text": caption,
        "type": "caregiver_message",
        "msg_id": msg_id,
        "photo_url": photo_url,
    }, ensure_ascii=False).encode("utf-8")
    req = urllib.request.Request(
        target,
        data=payload,
        headers={"Content-Type": "application/json", "User-Agent": f"SeeSpeak/{RELAY_VERSION}"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=4.5) as r:
        if 200 <= r.status < 300:
            return "Webhook"
    return ""


async def tool_send_caregiver_message(
    message: str,
    recipient: str = "",
    attach_photo: bool = False,
    bat_pct: Optional[int] = None,
    latest_jpeg_b64: str = "",
    sos_cfg: Optional[dict] = None,
    public_base_url: str = "",
) -> dict:
    msg_clean = (message or "").strip()[:320]
    if not msg_clean:
        return {"ok": False, "summary_thai": "ยังไม่มีข้อความที่จะส่ง ลองบอกน้องซีใหม่ได้เลยว่าอยากฝากข้อความว่าอะไร"}

    runtime_state["user_msgs_sent"] += 1
    dt = format_thai_datetime()
    msg_id = uuid.uuid4().hex[:10]
    cfg = sos_cfg or {}
    saved_cg = dashboard_state.get("caregiver") or {}
    care_name = (cfg.get("name") or saved_cg.get("name") or "").strip()
    care_phone = (cfg.get("phone") or saved_cg.get("phone") or "").strip()
    ntfy_topic = (cfg.get("ntfy") or saved_cg.get("ntfy") or "").strip() or NTFY_DEFAULT_TOPIC
    extra_ch = (cfg.get("extra") or saved_cg.get("extra") or "").strip()
    base_url = (public_base_url or PUBLIC_BASE_URL or "https://seespeak-relay.onrender.com").strip().rstrip("/")

    recipient_clean = (recipient or "").strip()[:40] or care_name or "ผู้ดูแล"

    # แนบภาพจากกล้องเฉพาะเมื่อผู้ใช้ขอให้ส่งรูปด้วยเท่านั้น (ค่าเริ่มต้นส่งข้อความอย่างเดียว!)
    jpeg_bytes = b""
    if attach_photo:
        if latest_jpeg_b64:
            try:
                jpeg_bytes = base64.b64decode(latest_jpeg_b64)
            except Exception:
                jpeg_bytes = b""
        if not jpeg_bytes and dashboard_state["latest_jpeg_bytes"]:
            jpeg_bytes = dashboard_state["latest_jpeg_bytes"]
        if jpeg_bytes:
            dashboard_state["msg_photos"][msg_id] = jpeg_bytes
            if len(dashboard_state["msg_photos"]) > 10:
                oldest = next(iter(dashboard_state["msg_photos"]))
                del dashboard_state["msg_photos"][oldest]

    caption = f"ถึง{recipient_clean}: {msg_clean}"

    channels_sent = ["Dashboard"]
    msg_errors: list[str] = []

    async def _safe_run(fn, *args):
        try:
            return await asyncio.to_thread(fn, *args)
        except Exception as exc:
            err_msg = f"{fn.__name__}: {exc}"
            msg_errors.append(err_msg)
            logger.warning("Caregiver message channel error (%s)", err_msg)
            return ""

    extra_webhook = ""
    extra_tg_tok = ""
    extra_tg_cid = ""
    if extra_ch:
        if extra_ch.startswith("https://") or extra_ch.startswith("http://"):
            extra_webhook = extra_ch
        elif extra_ch.count(":") >= 2:
            p_tok, p_cid = extra_ch.rsplit(":", 1)
            extra_tg_tok, extra_tg_cid = p_tok.strip(), p_cid.strip()
        elif re.fullmatch(r"-?\d{5,20}", extra_ch) and TELEGRAM_BOT_TOKEN:
            extra_tg_tok, extra_tg_cid = TELEGRAM_BOT_TOKEN, extra_ch

    tasks = [
        _safe_run(_send_ntfy_msg_sync, ntfy_topic, recipient_clean, msg_clean, msg_id, bool(jpeg_bytes), base_url, care_phone),
        _safe_run(_send_telegram_sos_sync, caption, jpeg_bytes, "", "", "seespeak_msg.jpg"),
        _safe_run(_send_line_msg_sync, caption, msg_id, bool(jpeg_bytes), base_url),
        _safe_run(_send_webhook_msg_sync, caption, msg_id, bool(jpeg_bytes), base_url),
    ]
    if extra_tg_tok and extra_tg_cid:
        tasks.append(_safe_run(_send_telegram_sos_sync, caption, jpeg_bytes, extra_tg_tok, extra_tg_cid, "seespeak_msg.jpg"))
    if extra_webhook:
        tasks.append(_safe_run(_send_webhook_msg_sync, caption, msg_id, bool(jpeg_bytes), base_url, extra_webhook))

    results = await asyncio.gather(*tasks)
    for ch in results:
        if ch and ch not in channels_sent:
            channels_sent.append(ch)
    runtime_state["last_msg_error"] = "; ".join(msg_errors) if msg_errors else None

    ntfy_payload_obj = build_ntfy_message_payload(
        ntfy_topic, recipient_clean, msg_clean, msg_id, bool(jpeg_bytes), base_url, care_phone
    )
    ntfy_delivered_by_server = any(ch.startswith("ntfy(") for ch in channels_sent)
    ntfy_fallback_payload = None
    if ntfy_payload_obj and not ntfy_delivered_by_server:
        # Render ไอพีร่วมติด 429 -> ส่งต่อให้แว่น (0x14) ยิงเข้า ntfy.sh จากไอพีผู้ใช้โดยตรงทันที!
        ntfy_fallback_payload = ntfy_payload_obj
        channels_sent.append(f"ntfy-direct({ntfy_payload_obj['topic']})")

    entry = {
        "id": msg_id,
        "direction": "from_glasses",
        "time": f"{dt['date_thai']} {dt['time_24h']}",
        "sender": "ผู้สวมแว่น SeeSpeak",
        "recipient": recipient_clean,
        "message": msg_clean,
        "channels": channels_sent,
        "has_photo": bool(jpeg_bytes),
        "delivered": True,
    }
    dashboard_state["caregiver_messages"].insert(0, entry)
    del dashboard_state["caregiver_messages"][20:]

    logger.info(
        "💬 Caregiver Message [%s] to=%s photo=%s via %s: %s",
        msg_id, recipient_clean, bool(jpeg_bytes), channels_sent, msg_clean,
    )
    ch_str = ", ".join(channels_sent)
    photo_note = "พร้อมภาพถ่ายล่าสุด" if jpeg_bytes else ""
    return {
        "ok": True,
        "msg_id": msg_id,
        "recipient": recipient_clean,
        "message": msg_clean,
        "channels": channels_sent,
        "photo_attached": bool(jpeg_bytes),
        "ntfy_fallback_payload": ntfy_fallback_payload,
        "summary_thai": (
            f"ส่งข้อความถึง{recipient_clean}{photo_note}เรียบร้อยแล้วว่า '{msg_clean}' "
            f"(ผ่าน {ch_str}) ให้ทวนยืนยันผู้ใช้อย่างน่ารักเป็นกันเองว่าส่งถึง{recipient_clean}เรียบร้อยแล้ว"
        ),
    }


# ---------------------------------------------------------------------------
# 5. Audio DSP + Helper Functions
# ---------------------------------------------------------------------------
class GeminiConnectError(RuntimeError):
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


def normalize_speech_speed(val: Any) -> float:
    """จำกัดความเร็วเสียงให้อยู่ในช่วง 0.85x - 2.00x (ขั้นละ 0.05x)"""
    try:
        s = float(val)
    except Exception:
        return 1.0
    if not math.isfinite(s):
        return 1.0
    s = max(0.85, min(2.00, s))
    return round(s * 20.0) / 20.0


def step_speech_speed(current: float, direction: int) -> float:
    """เลื่อนความเร็วเสียงขึ้น/ลงทีละ 1 ขั้นตามค่ามาตรฐาน (0.85, 1.0, 1.25, 1.5, 1.75, 2.0)"""
    cur = normalize_speech_speed(current)
    if direction > 0:
        for p in SPEED_PRESETS:
            if p > cur + 0.02:
                return p
        return SPEED_PRESETS[-1]
    if direction < 0:
        for p in reversed(SPEED_PRESETS):
            if p < cur - 0.02:
                return p
        return SPEED_PRESETS[0]
    return cur


def format_speed_label(speed: float) -> str:
    s = normalize_speech_speed(speed)
    if s <= 0.90:
        return f"{s:g} เท่า (ช้าสบายๆ)"
    if abs(s - 1.0) < 0.03:
        return "1 เท่า (ความเร็วปกติ)"
    if s <= 1.30:
        return f"{s:g} เท่า (เร็วขึ้นกระชับ)"
    if s <= 1.55:
        return f"{s:g} เท่า (เร็วมาก — ยอดนิยมสำหรับผู้พิการทางสายตา)"
    if s <= 1.80:
        return f"{s:g} เท่า (เร็วพิเศษ)"
    return f"{s:g} เท่า (เร็วสูงสุด)"


class StatefulTimeStretcher:
    """
    ปรับความเร็วเสียงพูดแบบเรียลไทม์โดยคงโทนเสียงธรรมชาติ 100% (Pitch-Preserving Streaming WSOLA @ 16kHz):
    - speed == 1.0 -> บายพาสตรง 0% overhead
    - speed 0.85x..2.00x -> ใช้ Periodic Hann Window 512 samples (32ms) + Overlap-Add 50% (256 samples)
      พร้อมค้นหาจุดเฟสคลื่นที่ตรงกันด้วย Normalized Cross-Correlation (±80 samples / ±5ms)
      เสียงน้องซียังใส น่ารัก ไม่แหลมเป็นกระรอก และใช้ CPU < 3ms ต่อวินาทีเสียง!
    """

    WIN = 512
    HOP_S = 256
    SEARCH = 80

    def __init__(self, speed: float = 1.0):
        self.speed = normalize_speech_speed(speed)
        n = np.arange(self.WIN, dtype=np.float32)
        self._hann = (0.5 - 0.5 * np.cos(2.0 * np.pi * n / self.WIN)).astype(np.float32)
        self._in_buf = np.empty(0, dtype=np.float32)
        self._ola = np.zeros(self.HOP_S, dtype=np.float32)
        self._prev_tail = np.zeros(self.HOP_S, dtype=np.float32)
        self._has_started = False
        self._in_pos = 0.0

    def set_speed(self, speed: float) -> float:
        self.speed = normalize_speech_speed(speed)
        return self.speed

    def reset(self) -> None:
        self._in_buf = np.empty(0, dtype=np.float32)
        self._ola.fill(0.0)
        self._prev_tail.fill(0.0)
        self._has_started = False
        self._in_pos = 0.0

    def process(self, pcm16_bytes: bytes) -> bytes:
        if not pcm16_bytes or len(pcm16_bytes) < 2:
            return b""
        if abs(self.speed - 1.0) < 0.02 and self._in_buf.size == 0 and not self._has_started:
            return pcm16_bytes
        usable = len(pcm16_bytes) - (len(pcm16_bytes) % 2)
        cur = np.frombuffer(pcm16_bytes[:usable], dtype=np.int16).astype(np.float32)
        if cur.size == 0:
            return b""
        if self._in_buf.size > 0:
            self._in_buf = np.concatenate((self._in_buf, cur))
        else:
            self._in_buf = cur
        return self._drain(final=False)

    def flush(self) -> bytes:
        if abs(self.speed - 1.0) < 0.02 and self._in_buf.size == 0 and not self._has_started:
            return b""
        out = self._drain(final=True)
        self.reset()
        return out

    def _drain(self, final: bool = False) -> bytes:
        W = self.WIN
        Hs = self.HOP_S
        S = self.SEARCH
        Ha = Hs * self.speed
        out_chunks: list[np.ndarray] = []
        buf = self._in_buf

        if not self._has_started:
            if buf.size < W:
                if not final:
                    return b""
                self._in_buf = np.empty(0, dtype=np.float32)
                if buf.size == 0:
                    return b""
                return np.clip(buf, -32768.0, 32767.0).astype(np.int16).tobytes()
            first = buf[:W]
            out_chunks.append(first[:Hs].copy())
            self._ola = first[Hs:W] * self._hann[Hs:W]
            self._prev_tail = first[Hs:W].copy()
            self._in_pos = Ha
            self._has_started = True

        while True:
            target = int(round(self._in_pos))
            lo = max(0, target - S)
            hi = target + S
            if buf.size < hi + W:
                if not final:
                    break
                if target + W > buf.size:
                    break
                hi = min(hi, buf.size - W)
                lo = min(lo, hi)

            if hi > lo:
                seg = buf[lo : hi + Hs]
                ref = self._prev_tail
                ref_e = float(np.dot(ref, ref))
                if ref_e > 1e-3:
                    corr = np.correlate(seg, ref, mode="valid")
                    sq = seg * seg
                    cs = np.empty(sq.size + 1, dtype=np.float64)
                    cs[0] = 0.0
                    np.cumsum(sq, out=cs[1:])
                    win_e = cs[Hs : Hs + corr.size] - cs[: corr.size]
                    score = corr / (np.sqrt(np.maximum(win_e, 1.0)) + 1e-3)
                    best_idx = lo + int(np.argmax(score))
                else:
                    best_idx = min(max(target, lo), hi)
            else:
                best_idx = lo

            frame = buf[best_idx : best_idx + W]
            win_frame = frame * self._hann
            out_chunks.append(self._ola + win_frame[:Hs])
            self._ola = win_frame[Hs:W].copy()
            self._prev_tail = frame[Hs:W].copy()
            self._in_pos += Ha

            keep_from = max(0, int(self._in_pos) - S - Hs)
            if keep_from >= 2048:
                buf = buf[keep_from:]
                self._in_pos -= keep_from

        if final and self._has_started:
            out_chunks.append(self._ola.copy())
            self._in_buf = np.empty(0, dtype=np.float32)
        else:
            self._in_buf = buf

        if not out_chunks:
            return b""
        merged = np.concatenate(out_chunks)
        return np.clip(merged, -32768.0, 32767.0).astype(np.int16).tobytes()


def stretch_pcm16_oneshot(pcm16_bytes: bytes, speed: float) -> bytes:
    """ปรับความเร็วคลิปเสียงสั้น (เช่น เสียงคั่น) ในครั้งเดียว"""
    spd = normalize_speech_speed(speed)
    if abs(spd - 1.0) < 0.02 or not pcm16_bytes:
        return pcm16_bytes
    ts = StatefulTimeStretcher(spd)
    return ts.process(pcm16_bytes) + ts.flush()


IMA_INDEX_TABLE = (-1, -1, -1, -1, 2, 4, 6, 8, -1, -1, -1, -1, 2, 4, 6, 8)
IMA_STEP_TABLE = (
    7, 8, 9, 10, 11, 12, 13, 14, 16, 17, 19, 21, 23, 25, 28, 31,
    34, 37, 41, 45, 50, 55, 60, 66, 73, 80, 88, 97, 107, 118, 130, 143,
    157, 173, 190, 209, 230, 253, 279, 307, 337, 371, 408, 449, 494, 544,
    598, 658, 724, 796, 876, 963, 1060, 1166, 1282, 1411, 1552, 1707, 1878,
    2066, 2272, 2499, 2749, 3024, 3327, 3660, 4026, 4428, 4871, 5358, 5894,
    6484, 7132, 7845, 8630, 9493, 10442, 11487, 12635, 13899, 15289, 16818,
    18500, 20350, 22385, 24623, 27086, 29794, 32767,
)


def encode_ima_adpcm_block(pcm16_bytes: bytes, step_index: int = 0) -> tuple[bytes, int]:
    """บีบอัด PCM16 -> IMA-ADPCM 4:1 แบบ Self-Contained ต่อเฟรม [pred_lo, pred_hi, step_idx, flags, nibbles...]
    flags bit0=1 หมายถึงไบต์สุดท้ายใช้เฉพาะ low nibble (จำนวน sample เป็นเลขคู่) -> ถอดรหัสได้จำนวน sample เป๊ะ 100%!"""
    n_samples = len(pcm16_bytes) // 2
    if n_samples == 0:
        return b"", step_index
    samples = struct.unpack(f"<{n_samples}h", pcm16_bytes[: n_samples * 2])
    predictor = samples[0]
    idx = max(0, min(88, step_index))
    step_tbl = IMA_STEP_TABLE
    idx_tbl = IMA_INDEX_TABLE

    rem = n_samples - 1
    out = bytearray(4 + ((rem + 1) // 2))
    out[0] = predictor & 0xFF
    out[1] = (predictor >> 8) & 0xFF
    out[2] = idx
    out[3] = 1 if (rem & 1) else 0  # bit0=1 -> ไบต์สุดท้ายมีเฉพาะ low nibble

    out_pos = 4
    low_nib = -1
    step = step_tbl[idx]
    for i in range(1, n_samples):
        diff = samples[i] - predictor
        nib = 0
        if diff < 0:
            nib = 8
            diff = -diff
        delta = step >> 3
        if diff >= step:
            nib |= 4
            diff -= step
            delta += step
        if diff >= (step >> 1):
            nib |= 2
            diff -= (step >> 1)
            delta += (step >> 1)
        if diff >= (step >> 2):
            nib |= 1
            delta += (step >> 2)
        if nib & 8:
            predictor -= delta
        else:
            predictor += delta
        if predictor > 32767:
            predictor = 32767
        elif predictor < -32768:
            predictor = -32768
        idx += idx_tbl[nib]
        if idx < 0:
            idx = 0
        elif idx > 88:
            idx = 88
        step = step_tbl[idx]

        if low_nib < 0:
            low_nib = nib
        else:
            out[out_pos] = low_nib | (nib << 4)
            out_pos += 1
            low_nib = -1
    if low_nib >= 0:
        out[out_pos] = low_nib
        out_pos += 1
    return bytes(out[:out_pos]), idx


def calc_pcm16_rms(pcm_bytes: bytes) -> float:
    if len(pcm_bytes) < 2:
        return 0.0
    usable = len(pcm_bytes) - (len(pcm_bytes) % 2)
    arr = np.frombuffer(pcm_bytes[:usable], dtype=np.int16).astype(np.float32)
    if arr.size == 0:
        return 0.0
    return float(np.sqrt(np.mean(arr * arr)))


def calc_pcm16_stats(pcm_bytes: bytes) -> tuple[float, int, int]:
    """คืนค่า (rms, clipped_samples, total_samples) เพื่อใช้วิเคราะห์คุณภาพไมค์สดใน /health"""
    if len(pcm_bytes) < 2:
        return 0.0, 0, 0
    usable = len(pcm_bytes) - (len(pcm_bytes) % 2)
    arr = np.frombuffer(pcm_bytes[:usable], dtype=np.int16).astype(np.float32)
    if arr.size == 0:
        return 0.0, 0, 0
    rms = float(np.sqrt(np.mean(arr * arr)))
    clipped = int(np.sum(np.abs(arr) >= 30000.0))
    return rms, clipped, int(arr.size)


_GHOST_NOISE_EXACT = {
    "falo", "alegria", "alegría", "cama", "hula", "hula hula",
    "tá", "ta", "de", "so", "a", "ah", "aha", "oh", "eh", "uh", "um", "mm", "mmm", "hmm",
    "que", "qué", "donde vive", "dónde vive", "gracias", "hola",
}


def _has_thai_char(text: str) -> bool:
    return any("\u0e00" <= ch <= "\u0e7f" for ch in text)


def _is_instant_ghost_transcript(text: str) -> bool:
    """ตรวจจับคำหลอนสเปน/โปรตุเกส/จีน 1-2 ตัวที่ Gemini ชอบแปลงจากเสียงกระแทก/มอเตอร์สั่น (ไม่เคยกระทบภาษาไทย!)"""
    s = (text or "").strip()
    if not s or _has_thai_char(s):
        return False
    if "¿" in s or "¡" in s:
        return True
    # เสียงมอเตอร์สั่นหรือกระแทกเคสมักถูกแปลงเป็นอักษรจีน/ญี่ปุ่นสั้นๆ 1-2 ตัว (เช่น "啊。")
    stripped_punct = re.sub(r"[\s\.\,\!\?\u3000-\u303f\uff00-\uffef]+", "", s)
    if 1 <= len(stripped_punct) <= 2 and all(ord(c) >= 0x3040 for c in stripped_punct):
        return True
    cleaned = re.sub(r"[^a-zA-Z\u00C0-\u024F0-9 ]+", " ", s).strip().lower()
    cleaned = re.sub(r"\s+", " ", cleaned)
    return cleaned in _GHOST_NOISE_EXACT


def _is_english_refusal(text: str) -> bool:
    """V4.5.9 Hard Guard: ดักประโยคปฏิเสธภาษาอังกฤษจากโมเดล (เช่น 'I'm just a language model...') ไม่ให้หลุดออกหูแว่น 100%!"""
    low = (text or "").strip().lower()
    if not low or _has_thai_char(low):
        return False
    return any(
        phrase in low
        for phrase in (
            "language model",
            "can't help with that",
            "cannot help with that",
            "can't assist with",
            "cannot assist with",
            "i'm unable to",
            "as an ai",
        )
    )


def correct_ov5640_purple_cast(raw_jpg: bytes) -> tuple[bytes, int, int]:
    """
    V4.5.4 True-Color Balance (แก้เฉพาะสีอมม่วง/เพี้ยนของ OV5640 ให้สีตรงธรรมชาติ ~5ms):
    - ไม่แต่งแสง HDR ไม่กดเงาดำ ไม่ใส่ Sharpen เพื่อให้ภาพคมชัดเป็นธรรมชาติตามกล้องจริง 100%
    - ปรับเฉพาะสมดุลสีขาว (White Balance) และล้างฝ้าม่วง IR อ่อนๆ เมื่อตรวจพบทั้ง R > G และ B > G พร้อมกัน
    - รักษาสีธนบัตรและสีวัตถุจริง (แดง/เขียว/ฟ้า/ม่วง) ให้ตรง 100%
    """
    if not HAS_PIL or not raw_jpg or len(raw_jpg) < 500:
        return raw_jpg, -1, -1
    try:
        im = PILImage.open(io.BytesIO(raw_jpg)).convert("RGB")
        arr = np.asarray(im, dtype=np.uint8)
        sub = arr[::4, ::4, :].astype(np.float32)
        r_s, g_s, b_s = sub[:, :, 0], sub[:, :, 1], sub[:, :, 2]
        lum = 0.299 * r_s + 0.587 * g_s + 0.114 * b_s
        lum_before = int(round(float(np.mean(lum))))

        lo_r = float(np.percentile(r_s, 10))
        lo_g = float(np.percentile(g_s, 10))
        lo_b = float(np.percentile(b_s, 10))

        # เลือกพิกเซลส่วนกลาง (ไม่ขาวจ้า/ไม่ดำสนิท) มาวัดสมดุลสีจริง
        mask = (r_s < 245.0) & (g_s < 245.0) & (b_s < 245.0) & (lum > 20.0)
        if int(np.sum(mask)) >= 50:
            m_r = float(np.mean(r_s[mask]))
            m_g = float(np.mean(g_s[mask]))
            m_b = float(np.mean(b_s[mask]))
        else:
            m_r, m_g, m_b = float(np.mean(r_s)), float(np.mean(g_s)), float(np.mean(b_s))

        # 1) ตัดฝ้าม่วง IR อ่อนๆ เฉพาะเมื่อทั้ง R > G และ B > G ในเงามืด
        ex_r = 0.0
        ex_b = 0.0
        if lo_r > lo_g + 3.0 and lo_b > lo_g + 3.0:
            ex_r = min(16.0, max(0.0, (lo_r - lo_g) * 0.55))
            ex_b = min(16.0, max(0.0, (lo_b - lo_g) * 0.55))

        adj_r = max(1.0, m_r - ex_r * 0.5)
        adj_g = max(1.0, m_g)
        adj_b = max(1.0, m_b - ex_b * 0.5)
        gray = (adj_r + adj_g + adj_b) / 3.0

        # 2) ปรับ White Balance คืนสีตรงธรรมชาติ (แรงขึ้นเฉพาะเมื่อติดอมม่วง R>G และ B>G พร้อมกัน ไม่ทำให้ของสีเดียวเพี้ยน!)
        is_magenta = (adj_r > adj_g * 1.04) and (adj_b > adj_g * 1.04)
        if is_magenta:
            strength, min_g, max_g = 0.80, 0.80, 1.20
        else:
            strength, min_g, max_g = 0.28, 0.92, 1.08

        g_r = float(np.clip(strength * (gray / adj_r) + (1.0 - strength), min_g, max_g))
        g_g = float(np.clip(strength * (gray / adj_g) + (1.0 - strength), min_g, max_g))
        g_b = float(np.clip(strength * (gray / adj_b) + (1.0 - strength), min_g, max_g))

        # ข้ามการแปลงถ้าสีภาพตรงปกติอยู่แล้ว (รักษา JPEG ดิบ 100% และประหยัดเวลา 0ms!)
        if ex_r < 2.0 and ex_b < 2.0 and abs(g_r - 1.0) < 0.03 and abs(g_g - 1.0) < 0.03 and abs(g_b - 1.0) < 0.03:
            return raw_jpg, lum_before, lum_before

        idx = np.arange(256, dtype=np.float32)
        w_fade = 1.0 - (idx / 255.0) * 0.50
        lut_r = np.clip(np.round((idx - ex_r * w_fade) * g_r), 0, 255).astype(np.uint8)
        lut_g = np.clip(np.round(idx * g_g), 0, 255).astype(np.uint8)
        lut_b = np.clip(np.round((idx - ex_b * w_fade) * g_b), 0, 255).astype(np.uint8)

        out = np.empty_like(arr)
        out[:, :, 0] = lut_r[arr[:, :, 0]]
        out[:, :, 1] = lut_g[arr[:, :, 1]]
        out[:, :, 2] = lut_b[arr[:, :, 2]]

        out_sub = out[::4, ::4, :].astype(np.float32)
        lum_after = int(round(float(np.mean(0.299 * out_sub[:, :, 0] + 0.587 * out_sub[:, :, 1] + 0.114 * out_sub[:, :, 2]))))

        buf = io.BytesIO()
        PILImage.fromarray(out, mode="RGB").save(buf, format="JPEG", quality=82, optimize=False)
        return buf.getvalue(), lum_before, lum_after
    except Exception as exc:
        logger.debug("correct_ov5640_purple_cast skipped: %s", exc)
        return raw_jpg, -1, -1


def format_thai_datetime() -> dict:
    tz_th = datetime.timezone(datetime.timedelta(hours=7))
    now = datetime.datetime.now(tz_th)
    day_th = THAI_DAYS[now.weekday()]
    month_th = THAI_MONTHS[now.month]
    year_be = now.year + 543
    return {
        "day_of_week": f"วัน{day_th}",
        "date_thai": f"{now.day} {month_th} พ.ศ. {year_be}",
        "iso_date": now.strftime("%Y-%m-%d"),
        "time_24h": f"{now.hour:02d}:{now.minute:02d} น.",
        "summary_thai": f"วัน{day_th}ที่ {now.day} {month_th} {year_be} เวลา {now.hour} นาฬิกา {now.minute} นาที",
    }


def format_battery_status(bat_pct: Optional[int], bat_mv: Optional[int]) -> dict:
    if bat_pct is None:
        return {
            "available": False,
            "summary_thai": "ยังไม่ได้รับค่าแบตเตอรี่จากแว่นตาในขณะนี้",
        }
    v = round((bat_mv or 0) / 1000.0, 2) if (bat_mv and bat_mv > 2000) else None
    if bat_pct >= 80:
        level_th = "แบตเตอรี่เต็มพร้อมใช้งานได้ยาวนาน"
    elif bat_pct >= 40:
        level_th = "แบตเตอรี่อยู่ในระดับปกติ"
    elif bat_pct >= 20:
        level_th = "แบตเตอรี่เริ่มเหลือน้อย ควรเตรียมชาร์จเร็วๆ นี้"
    else:
        level_th = "แบตเตอรี่ใกล้หมดมาก กรุณาเสียบชาร์จทันที"
    if v is not None:
        summary = f"แบตเตอรี่คงเหลือ {bat_pct} เปอร์เซ็นต์ แรงดันไฟฟ้า {v:.2f} โวลต์ ({level_th})"
    else:
        summary = (
            f"แบตเตอรี่คงเหลือโดยประมาณ {bat_pct} เปอร์เซ็นต์ ({level_th}) "
            f"— ตอนนี้ยังไม่ได้รับค่าแรงดันโวลต์จากเซนเซอร์ขา D3 (อาจต่อผ่านโหมดประมาณการหรือสายขา D3 ยังไม่ต่อ)"
        )
    res: dict[str, Any] = {
        "available": True,
        "battery_percent": bat_pct,
        "voltage_v": v,
        "voltage_mv": bat_mv if (bat_mv and bat_mv > 2000) else None,
        "status_thai": level_th,
        "summary_thai": summary,
    }
    return res


def get_button_mode_prompt(mode_id: int, voice_name: str) -> Optional[str]:
    p = "ครับ" if (voice_name in MALE_VOICES) else "ค่ะ"
    pe = "ครับ" if (voice_name in MALE_VOICES) else "คะ"
    if mode_id == 1:
        hp_note = build_health_context_snippet()
        extra_med = (
            " หากในภาพเป็นซองยา ขวดยา แผงยา หรือฉลากอาหาร ต้องตรวจเทียบส่วนผสม/ตัวยากับโปรไฟล์สุขภาพด้านล่าง และเรียก check_medication_safety ทันทีหากพบชื่อยา "
            "ถ้าตรงกับยาหรืออาหารที่ผู้ใช้แพ้ ให้พูดเตือนอันตรายขึ้นเป็นประโยคแรกทันที!"
            if hp_note else
            " หากในภาพเป็นซองยาหรือขวดยา ให้บอกชื่อยา สรรพคุณ วิธีทาน ข้อควรระวัง และวันหมดอายุอย่างครบถ้วนด้วย"
        )
        return (
            "โหมดอ่านข้อความความละเอียดสูง (Smart OCR + ฉลากยา): อ่านและอธิบายข้อความภาษาไทยและอังกฤษที่เห็นในภาพนี้อย่างละเอียดจุใจ 4-6 ประโยค "
            "ด้วยน้ำเสียงน้องซีที่สดใส น่ารัก คารมดี ขี้เล่น เป็นกันเอง! "
            "เรียงตามลำดับความสำคัญ (ชื่อสินค้า/ชื่อยา ข้อความเด่นบนป้าย หัวข้อเอกสาร วิธีใช้ วันหมดอายุ ราคา และรายละเอียดที่ควรรู้) "
            "หากเป็นภาษาต่างประเทศให้ช่วยแปลเป็นไทยและอธิบายความหมายเพิ่มเติมให้เข้าใจง่ายด้วย "
            f"{extra_med} "
            f"ห้ามแต่งเติมคำที่มองไม่เห็น แต่ถ้าในภาพไม่มีตัวอักษรใดๆ ให้พูดอย่างน่ารักขี้เล่นว่ายังไม่เห็นตัวหนังสือในภาพนี้เลย พร้อมแอบเล่าให้ฟังสั้นๆ ว่าเห็นอะไรตรงหน้าแทนและชวนขยับกล้องเข้ามาใกล้ๆ นะ{pe}{hp_note}"
        )
    if mode_id == 2:
        return (
            "โหมดอธิบายวัตถุและทิศทาง: บรรยายภาพตรงหน้าอย่างละเอียดมีชีวิตชีวา จุใจ 4-6 ประโยค เป็นภาษาไทยด้วยน้ำเสียงน้องซีที่น่ารัก สดใส คารมดี ขี้เล่น ฟังแล้วเพลินเหมือนเพื่อนซี้มาเล่าให้ฟัง! "
            "บอกครบทั้งวัตถุหลัก สี รูปทรง บุคคลและท่าทาง/สีหน้า (ถ้ามี) บรรยากาศรอบข้าง ตำแหน่งชัดเจน (ด้านซ้าย ตรงกลาง ด้านขวา) และระยะห่างโดยประมาณ "
            "พร้อมเสริมเกร็ดน่ารักๆ ประโยชน์ หรือคำแซวขี้เล่นอบอุ่นปิดท้ายสักหน่อย "
            f"(หากมีสิ่งกีดขวางอันตราย เช่น บันได เสา รถ หรือของมีคม ให้เตือนอย่างชัดเจนขึ้นเป็นประโยคแรกก่อนเสมอ{p})"
        )
    if mode_id == 3:
        return (
            "โหมดนับธนบัตรและเหรียญไทยความแม่นยำสูง: ตรวจสอบธนบัตรไทย (20/๒๐ สีเขียว, 50/๕๐ สีฟ้า, 100/๑๐๐ สีแดง, 500/๕๐๐ สีม่วง, 1000/๑๐๐๐ สีเทาน้ำตาล) "
            "และเหรียญไทย (1, 2, 5, 10 บาท) ในภาพนี้ โดยตรวจดูตัวเลขบนธนบัตรเป็นหลักควบคู่กับสี ห้ามเดาเป็น 1000 บาทหากไม่เห็นเลข 1000 ชัดเจน "
            f"พูดสรุป 'ยอดเงินรวมทั้งหมด' ขึ้นเป็นประโยคแรกให้ชัดเจนเสมอ จากนั้นแจกแจงว่ามีธนบัตรหรือเหรียญอะไรบ้าง สีอะไร กี่ใบ และตบท้ายด้วยคำแซวหรือคำอวยพรน่ารักๆ ขี้เล่นคารมดีอีก 1-2 ประโยค (รวม 3-4 ประโยค{p})"
        )
    return None


def build_welcome_prompt(mode: int, bat_pct: Optional[int], voice_name: str, bat_mv: Optional[int] = None) -> str:
    is_male = voice_name in MALE_VOICES
    p = "ครับ" if is_male else "ค่ะ"
    pe = "ครับ" if is_male else "คะ"
    volt_str = f" แรงดัน {bat_mv / 1000.0:.2f} โวลต์" if (bat_mv and bat_mv > 2000) else ""
    bat_str = f" แบต {bat_pct} เปอร์เซ็นต์{volt_str}" if (bat_pct is not None) else ""
    if mode == 2:
        script = f"น้องซีกลับมาเปิดคุยสดแล้ว{p}{bat_str} อยากให้ช่วยดูอะไรหรือชวนคุยเล่น บอกน้องซีได้เลยนะ{pe}"
    elif mode == 3:
        script = (
            f"น้องซีพักไมค์คุยสดแป๊บนึงนะ{pe} ยังกดปุ่ม 1 ถึง 3 ครั้งใช้งานได้ปกติ "
            f"หรือกดค้างเรียกน้องซีกลับมาคุยสดได้ตลอดเลย{p}"
        )
    elif mode == 4:
        script = (
            f"สวัสดี{p} น้องซีพร้อมลุยแล้ว{bat_str}{p} "
            f"ตอนนี้พักไมค์คุยสดอยู่ กด 1 ครั้งอ่านข้อความหรือหยุดเสียง "
            f"กด 2 ครั้งบอกวัตถุ กด 3 ครั้งนับเงิน กด 4 ครั้งตั้งค่า "
            f"หรือกดค้างเรียกน้องซีมาคุยสดนะ{pe}"
        )
    else:
        script = (
            f"สวัสดี{p} น้องซีพร้อมลุยแล้ว{bat_str}{p} "
            f"เปิดคุยสดแล้ว เรียกคุยได้เลย ปุ่มลัด กด 1 ครั้งอ่านข้อความหรือหยุดเสียง "
            f"กด 2 ครั้งบอกวัตถุ กด 3 ครั้งนับเงิน กด 4 ครั้งตั้งค่า และกดค้างเปิดพักคุยสดนะ{pe}"
        )
    return (
        "อ่านออกเสียงเฉพาะข้อความในเครื่องหมายคำพูดด้านล่างนี้ตรงตัวแบบกระชับ ไว สดใส ขี้เล่น ชัดเจน เป็นภาษาไทยเท่านั้น "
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
            .replace("จัดไปเลยค่า!", "จัดไปเลยครับ!")
            .replace("ฮัลโหลค่า", "ฮัลโหลครับ")
            .replace("เต็มร้อยแล้วค่า", "เต็มร้อยแล้วครับ")
            .replace("จัดมาได้เลยนะคะ!", "จัดมาได้เลยนะครับ!")
            .replace("เริ่ดมากเลยค่ะ!", "เริ่ดมากเลยครับ!")
            .replace("บอกได้เลยนะคะ!", "บอกได้เลยนะครับ!")
            .replace(
                "ใช้น้ำเสียงผู้หญิงสดใส น่ารัก อารมณ์ดี สม่ำเสมอ ลงท้ายด้วย ค่ะ / คะ / นะคะ / ค่า",
                "ใช้น้ำเสียงผู้ชายขี้เล่น สนุกสนาน เฟรนด์ลี่ อารมณ์ดี ชัดเจน ลงท้ายด้วย ครับ หรือ นะครับ",
            )
            .replace("ว่าไงคะ น้องซีฟังไม่ค่อยชัด พูดอีกทีได้ไหมคะ", "ว่าไงครับ น้องซีฟังไม่ค่อยชัด พูดอีกทีได้ไหมครับ")
        )
    notes_ctx = build_notes_context_snippet()
    if notes_ctx:
        system_text += notes_ctx
    health_ctx = build_health_context_snippet()
    if health_ctx:
        system_text += health_ctx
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
                logger.info(
                    "เชื่อมต่อ Gemini Live API สำเร็จ (%s, เสียง %s, %d Tools)!",
                    model_name,
                    chosen_voice,
                    len(LIVE_TOOLS_DECLARATION[0]["functionDeclarations"]),
                )
                runtime_state["geo_blocked"] = False
                runtime_state["last_active_model"] = model_name
                runtime_state["last_voice"] = chosen_voice
                runtime_state["last_error"] = None
                runtime_state["hint"] = "พร้อมใช้งานปกติ (SuperBrain V4.0)"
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
                    "แว่นจะสลับไปยัง Relay สำรองโซน US Oregon อัตโนมัติทันที"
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
                    "กรุณาอัปเดตคีย์ใหม่ใน Render.com -> Environment -> GEMINI_API_KEY"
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


# ---------------------------------------------------------------------------
# 6. HTTP Endpoints: /health, /test-key, /api/dashboard-data, /latest-photo.jpg, /sos-photo/{id}.jpg, /dashboard
# ---------------------------------------------------------------------------
@app.get("/")
@app.get("/health")
async def health_check():
    return JSONResponse(
        {
            "status": "ok",
            "version": RELAY_VERSION,
            "region": SERVER_REGION,
            "geo_blocked": runtime_state["geo_blocked"],
            "service": "SeeSpeak V4.0 SuperBrain Relay (Web Search, Weather, FX, Math, Memory, Voice Timer, SOS + Live Dashboard)",
            "api_key_configured": bool(GEMINI_API_KEY),
            "sos_channels": {
                "dashboard": True,
                "ntfy": bool(dashboard_state["caregiver"].get("ntfy") or NTFY_DEFAULT_TOPIC),
                "telegram": bool(TELEGRAM_BOT_TOKEN and TELEGRAM_CHAT_ID),
                "line": bool(LINE_CHANNEL_ACCESS_TOKEN and LINE_TARGET_ID),
                "webhook": bool(SOS_WEBHOOK_URL),
            },
            "cues_cached": len(_voice_cue_cache),
            "color_fix_enabled": ENABLE_SERVER_IMAGE_POSTPROCESS,
            "search_engines": get_active_search_engines(),
            "tools_count": len(LIVE_TOOLS_DECLARATION[0]["functionDeclarations"]),
            "notes_count": len(personal_notes),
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
    if not GEMINI_API_KEY:
        return JSONResponse(
            status_code=400,
            content={"ok": False, "region": SERVER_REGION, "error": "ยังไม่ได้ตั้งค่า GEMINI_API_KEY ใน Render Environment"},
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
                "tools_count": len(LIVE_TOOLS_DECLARATION[0]["functionDeclarations"]),
                "voice": GEMINI_VOICE_NAME,
                "message": "เชื่อมต่อ Gemini Live V4.0 SuperBrain สำเร็จ 100%!",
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
            content={"ok": False, "version": RELAY_VERSION, "region": SERVER_REGION, "error": str(exc)},
        )


@app.get("/api/test-search")
async def api_test_search(q: str = "ราคาทองวันนี้", topic: str = "general"):
    """ทดสอบระบบ SuperSearch สดจากเบราว์เซอร์ (เช่น /api/test-search?q=เบอร์โทร+ครัวสาย+2)"""
    res = await tool_search_web_and_news(q, topic)
    res["search_engines"] = get_active_search_engines()
    return JSONResponse(res)


@app.get("/latest-photo.jpg")
async def get_latest_photo():
    data = dashboard_state["latest_jpeg_bytes"]
    if not data:
        return Response(status_code=404, content=b"No photo yet", media_type="text/plain")
    return Response(content=data, media_type="image/jpeg", headers={"Cache-Control": "no-store"})


@app.get("/sos-photo/{sos_id}.jpg")
async def get_sos_photo(sos_id: str):
    data = dashboard_state["sos_photos"].get(sos_id)
    if not data:
        return Response(status_code=404, content=b"Not found", media_type="text/plain")
    return Response(content=data, media_type="image/jpeg", headers={"Cache-Control": "public, max-age=3600"})


@app.get("/msg-photo/{msg_id}.jpg")
async def get_msg_photo(msg_id: str):
    data = dashboard_state["msg_photos"].get(msg_id)
    if not data:
        return Response(status_code=404, content=b"Not found", media_type="text/plain")
    return Response(content=data, media_type="image/jpeg", headers={"Cache-Control": "public, max-age=3600"})


@app.get("/api/dashboard-data")
async def get_dashboard_data():
    now = time.time()
    timers_view = []
    for tid, info in list(dashboard_state["active_timers"].items()):
        rem = max(0, int(round(info["fire_at"] - now)))
        timers_view.append({"id": tid, "label": info["label"], "remaining_sec": rem, "total_sec": info["total_sec"]})
    return JSONResponse(
        {
            "version": RELAY_VERSION,
            "region": SERVER_REGION,
            "glasses_online": len(active_sessions) > 0,
            "active_sessions": len(active_sessions),
            "model": runtime_state["last_active_model"],
            "voice": runtime_state["last_voice"],
            "speech_speed": runtime_state["speech_speed"],
            "battery_pct": runtime_state["last_battery_pct"],
            "battery_v": runtime_state["last_battery_v"],
            "has_photo": bool(dashboard_state["latest_jpeg_bytes"]),
            "photo_time": dashboard_state["latest_jpeg_time"],
            "photo_seq": dashboard_state["latest_jpeg_seq"],
            "stats": {
                "turns": runtime_state["turns_completed"],
                "tools": runtime_state["tool_calls_handled"],
                "searches": runtime_state["web_searches"],
                "sos": runtime_state["sos_alerts_sent"],
                "user_msgs": runtime_state["user_msgs_sent"],
                "med_checks": runtime_state["med_checks"],
                "allergy_alerts": runtime_state["allergy_alerts"],
                "caregiver_msgs": runtime_state["caregiver_msgs_sent"],
            },
            "sos_channels": {
                "ntfy": bool(dashboard_state["caregiver"].get("ntfy") or NTFY_DEFAULT_TOPIC),
                "ntfy_topic": dashboard_state["caregiver"].get("ntfy") or NTFY_DEFAULT_TOPIC,
                "caregiver_name": dashboard_state["caregiver"].get("name") or "",
                "caregiver_extra": bool(dashboard_state["caregiver"].get("has_extra")),
                "telegram": bool(TELEGRAM_BOT_TOKEN and TELEGRAM_CHAT_ID),
                "line": bool(LINE_CHANNEL_ACCESS_TOKEN and LINE_TARGET_ID),
                "webhook": bool(SOS_WEBHOOK_URL),
            },
            "health_profile": dict(dashboard_state["health_profile"]),
            "allergy_alerts": dashboard_state["allergy_alerts"][:8],
            "caregiver_messages": dashboard_state["caregiver_messages"][:12],
            "pending_caregiver_count": len(dashboard_state["pending_caregiver_messages"]),
            "chat_log": dashboard_state["chat_log"][:12],
            "notes": personal_notes[-12:][::-1],
            "timers": timers_view,
            "sos_history": dashboard_state["sos_history"][:8],
        }
    )


@app.post("/api/health-profile")
async def api_save_health_profile(request: Request):
    """บันทึกโปรไฟล์แพ้ยา อาหารที่แพ้ โรคประจำตัว และยาประจำจากหน้า Dashboard (มีผลทันทีไม่ต้องรีสตาร์ทแว่น!)"""
    try:
        body = await request.json()
    except Exception:
        return JSONResponse(status_code=400, content={"ok": False, "error": "invalid json"})
    res = tool_manage_health_profile(
        action="replace",
        drug_allergies=str(body.get("drug_allergies", "")).strip(),
        food_allergies=str(body.get("food_allergies", "")).strip(),
        conditions=str(body.get("conditions", "")).strip(),
        regular_meds=str(body.get("regular_meds", "")).strip(),
        source="dashboard",
    )
    return JSONResponse(res)


@app.post("/api/caregiver-message")
async def api_caregiver_message(request: Request):
    """ฝากข้อความเสียงจากญาติ/ผู้ดูแลบน Dashboard ส่งตรงออกลำโพงข้างหูแว่น SeeSpeak ทันที!"""
    try:
        body = await request.json()
    except Exception:
        return JSONResponse(status_code=400, content={"ok": False, "error": "invalid json"})
    message = str(body.get("message", "")).strip()[:280]
    sender = str(body.get("sender", "")).strip()[:50] or dashboard_state["caregiver"].get("name") or "ผู้ดูแล"
    if not message:
        return JSONResponse(status_code=400, content={"ok": False, "error": "กรุณาพิมพ์ข้อความก่อนส่ง"})

    dt = format_thai_datetime()
    entry = {
        "id": uuid.uuid4().hex[:8],
        "direction": "to_glasses",
        "time": f"{dt['date_thai']} {dt['time_24h']}",
        "sender": sender,
        "recipient": "ผู้สวมแว่น SeeSpeak",
        "message": message,
        "delivered": False,
    }
    runtime_state["caregiver_msgs_sent"] += 1

    if active_sessions:
        entry["delivered"] = True
        for sess in list(active_sessions):
            try:
                asyncio.create_task(sess["deliver_caregiver_msg"](sender, message))
            except Exception as exc:
                logger.warning("ส่งต่อข้อความญาติให้เซสชันไม่สำเร็จ: %s", exc)
        status_text = "กำลังส่งเสียงเข้าหูแว่นทันที!"
    else:
        dashboard_state["pending_caregiver_messages"].append(entry)
        del dashboard_state["pending_caregiver_messages"][:-5]
        status_text = "แว่นยังออฟไลน์ — เก็บคิวไว้แล้ว จะพูดแจ้งทันทีเมื่อแว่นเชื่อมต่อ!"

    dashboard_state["caregiver_messages"].insert(0, entry)
    del dashboard_state["caregiver_messages"][20:]
    logger.info("📢 Caregiver Talkback from '%s' (online=%s): %s", sender, entry["delivered"], message)
    return JSONResponse({"ok": True, "delivered": entry["delivered"], "status": status_text, "entry": entry})


@app.post("/api/speech-speed")
async def api_set_speech_speed(request: Request):
    """ปรับความเร็วเสียงพูดของน้องซีสด ๆ จากหน้า Dashboard (0.85x - 2.0x) มีผลทันทีและบันทึกลงแว่นถาวร!"""
    try:
        body = await request.json()
    except Exception:
        return JSONResponse(status_code=400, content={"ok": False, "error": "invalid json"})
    new_spd = normalize_speech_speed(body.get("speed", 1.0))
    runtime_state["speech_speed"] = new_spd
    applied = 0
    for sess in list(active_sessions):
        fn = sess.get("set_speed_live")
        if fn:
            try:
                fn(new_spd, True)
                applied += 1
            except Exception as exc:
                logger.warning("อัปเดตความเร็วเสียงให้เซสชันไม่สำเร็จ: %s", exc)
    logger.info("⚡ Dashboard ปรับความเร็วเสียงเป็น %.2fx (ซิงค์เข้าแว่น %d เครื่อง)", new_spd, applied)
    return JSONResponse({
        "ok": True,
        "speed": new_spd,
        "label": format_speed_label(new_spd),
        "applied_sessions": applied,
    })


@app.post("/api/test-sos")
async def api_test_sos():
    """ทดสอบส่ง SOS เข้าแอป ntfy / ช่องทางผู้ดูแลที่ตั้งไว้จากหน้า Dashboard ได้ทันที 1 แตะ"""
    last_v = runtime_state.get("last_battery_v")
    bat_mv = int(round(last_v * 1000)) if last_v else None
    res = await tool_send_sos_alert(
        "ทดสอบส่งสัญญาณแจ้งเตือน SOS จากแว่น SeeSpeak",
        runtime_state.get("last_battery_pct"),
        bat_mv,
        "",
        sos_cfg=dashboard_state.get("caregiver"),
        public_base_url=PUBLIC_BASE_URL or "https://seespeak-relay.onrender.com",
    )
    res["last_sos_error"] = runtime_state.get("last_sos_error")
    return JSONResponse(res)


@app.get("/dashboard", response_class=HTMLResponse)
async def live_dashboard():
    return HTMLResponse(
        """<!DOCTYPE html>
<html lang="th">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1.0">
<title>SeeSpeak V4.7 Health Care Pro — Live Dashboard</title>
<style>
  * { box-sizing: border-box; }
  body { margin: 0; font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
         background: #0B1120; color: #F1F5F9; padding: 16px; }
  .wrap { max-width: 1140px; margin: 0 auto; }
  .top { display: flex; flex-wrap: wrap; justify-content: space-between; align-items: center; gap: 10px;
         background: linear-gradient(135deg,#1E3A8A,#0F172A); padding: 16px 20px; border-radius: 18px;
         border: 1px solid rgba(96,165,250,.35); margin-bottom: 16px; }
  h1 { margin: 0; font-size: 1.3rem; color: #93C5FD; }
  .pills { display: flex; flex-wrap: wrap; gap: 8px; }
  .pill { background: rgba(15,23,42,.75); border: 1px solid #334155; padding: 5px 12px;
          border-radius: 999px; font-size: .84rem; color: #E2E8F0; }
  .pill.ok { border-color: #10B981; color: #A7F3D0; }
  .pill.off { border-color: #64748B; color: #CBD5E1; }
  .grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(330px, 1fr)); gap: 14px; }
  .card { background: #1E293B; border: 1px solid #334155; border-radius: 16px; padding: 14px 16px; }
  .card.med { border-color: rgba(16,185,129,.45); }
  .card.talk { border-color: rgba(168,85,247,.5); }
  .card h2 { margin: 0 0 10px; font-size: 1.02rem; color: #38BDF8; display: flex; justify-content: space-between; align-items: center; gap: 8px; }
  .photo-box { text-align: center; background: #0F172A; border-radius: 12px; padding: 8px; min-height: 190px;
               display: flex; align-items: center; justify-content: center; }
  .photo-box img { max-width: 100%; border-radius: 10px; display: none; }
  .item { background: #0F172A; border: 1px solid #334155; border-radius: 10px; padding: 9px 11px; margin-bottom: 8px; font-size: .9rem; }
  .item.sos { border-color: #EF4444; background: rgba(127,29,29,.25); }
  .item.warn { border-color: #F59E0B; background: rgba(120,53,15,.22); }
  .item.talk { border-color: #A855F7; background: rgba(88,28,135,.22); }
  .item.from-glasses { border-color: #38BDF8; background: rgba(14,116,144,.22); }
  #talkback:target { box-shadow: 0 0 0 2px #38BDF8, 0 0 22px rgba(56,189,248,.35); }
  .muted { color: #94A3B8; font-size: .82rem; }
  .u { color: #93C5FD; font-weight: 600; }
  .a { color: #A7F3D0; margin-top: 3px; }
  .sos-img { width: 100%; max-height: 180px; object-fit: cover; border-radius: 8px; margin-top: 6px; }
  label.fld { display: block; font-size: .82rem; color: #CBD5E1; margin: 7px 0 3px; font-weight: 600; }
  input.inp, textarea.inp { width: 100%; padding: 8px 10px; border-radius: 9px; border: 1px solid #475569;
                            background: #0F172A; color: #F8FAFC; font-size: .9rem; font-family: inherit; }
  textarea.inp { resize: vertical; min-height: 58px; }
  .btn { padding: 8px 14px; border-radius: 9px; border: none; font-weight: 700; cursor: pointer; font-size: .88rem; }
  .btn-purple { background: linear-gradient(135deg,#7C3AED,#A855F7); color: #FFF; }
  .btn-green { background: linear-gradient(135deg,#059669,#10B981); color: #FFF; }
  .btn-chip { background: rgba(148,163,184,.14); border: 1px solid #475569; color: #E2E8F0;
              padding: 4px 9px; border-radius: 999px; font-size: .78rem; cursor: pointer; }
  .btn-chip:hover { background: rgba(168,85,247,.28); border-color: #A855F7; }
  .chips { display: flex; flex-wrap: wrap; gap: 6px; margin: 7px 0 9px; }
  .row-act { display: flex; align-items: center; gap: 8px; margin-top: 9px; flex-wrap: wrap; }
  .spd-bar { display: flex; flex-wrap: wrap; align-items: center; gap: 7px; background: #1E293B;
             border: 1px solid rgba(56,189,248,.4); border-radius: 14px; padding: 10px 14px; margin-bottom: 14px; }
  .spd-btn { padding: 5px 11px; border-radius: 999px; border: 1px solid #475569; background: #0F172A;
             color: #E2E8F0; font-size: .82rem; font-weight: 700; cursor: pointer; }
  .spd-btn.active { background: linear-gradient(135deg,#0284C7,#2563EB); border-color: #38BDF8; color: #FFF; }
</style>
</head>
<body>
<div class="wrap">
  <div class="top">
    <div>
      <h1>🧠 SeeSpeak V4.7 Health Care Pro — Live Dashboard</h1>
      <div class="muted" id="sub">กำลังเชื่อมต่อข้อมูลสดจากแว่นตา...</div>
    </div>
    <div class="pills">
      <span class="pill off" id="pOnline">⚪ รอแว่นเชื่อมต่อ</span>
      <span class="pill ok" id="pBat">🔋 แบต --%</span>
      <span class="pill" id="pVoice">🎙️ เสียง --</span>
      <span class="pill" id="pSpeed">⚡ ความเร็ว 1.0x</span>
      <span class="pill" id="pStats">🔍 ค้นเว็บ 0 • 💊 เช็กยา 0</span>
    </div>
  </div>
  <div class="spd-bar">
    <span style="font-weight:700;color:#7DD3FC;font-size:.88rem;">⚡ ความเร็วเสียงพูด (รองรับผู้พิการทางสายตา):</span>
    <button type="button" class="spd-btn" data-spd="0.85" onclick="setSpeed(0.85)">0.85x ช้า</button>
    <button type="button" class="spd-btn" data-spd="1" onclick="setSpeed(1.0)">1.0x ปกติ</button>
    <button type="button" class="spd-btn" data-spd="1.25" onclick="setSpeed(1.25)">1.25x เร็ว</button>
    <button type="button" class="spd-btn" data-spd="1.5" onclick="setSpeed(1.5)">1.5x แนะนำ</button>
    <button type="button" class="spd-btn" data-spd="1.75" onclick="setSpeed(1.75)">1.75x เร็วมาก</button>
    <button type="button" class="spd-btn" data-spd="2" onclick="setSpeed(2.0)">2.0x สูงสุด</button>
    <span class="muted" id="spdStatus"></span>
  </div>
  <div class="grid">
    <div class="card talk" id="talkback">
      <h2 style="color:#D8B4FE;">💬 แชทสองทาง (แว่น SeeSpeak ⇄ ญาติ) <span class="muted" id="talkBadge">Two-Way Chat</span></h2>
      <div id="talkHist" style="margin-bottom:10px;"></div>
      <label class="fld" for="cgSender">ชื่อผู้ส่ง (ญาติ / ผู้ดูแล):</label>
      <input class="inp" id="cgSender" placeholder="เช่น คุณแม่, พี่นิว">
      <label class="fld" for="cgMsg">ข้อความที่จะให้น้องซีพูดออกหูแว่นทันที:</label>
      <textarea class="inp" id="cgMsg" placeholder="พิมพ์ข้อความ เช่น แม่ถึงหน้าประตูแล้วนะ รออยู่ตรงนั้นก่อน"></textarea>
      <div class="chips">
        <button type="button" class="btn-chip" onclick="fillTalk('แม่ถึงหน้าประตูแล้วนะ รอตรงนั้นก่อนเดี๋ยวเดินไปรับ')">🏠 แม่ถึงหน้าประตูแล้ว</button>
        <button type="button" class="btn-chip" onclick="fillTalk('อย่าลืมทานยาหลังอาหารและดื่มน้ำตามเยอะๆ นะ')">💊 เตือนกินยา</button>
        <button type="button" class="btn-chip" onclick="fillTalk('เดี๋ยวอีก 5 นาทีโทรหานะ ไม่ต้องกังวล')">📞 เดี๋ยวโทรหา</button>
        <button type="button" class="btn-chip" onclick="fillTalk('เป็นห่วงนะ สบายดีไหม มีอะไรกดเรียกหรือบอกน้องซีได้เลย')">❤️ เป็นห่วงนะ</button>
      </div>
      <div class="row-act">
        <button type="button" class="btn btn-purple" onclick="sendTalkback(this)">📢 ส่งเสียงเข้าหูแว่นทันที</button>
        <span class="muted" id="talkStatus"></span>
      </div>
    </div>

    <div class="card med">
      <h2 style="color:#6EE7B7;">💊 โปรไฟล์สุขภาพ & แพ้ยา <span class="muted" id="hpUpdated">Medication Guard</span></h2>
      <label class="fld" for="hpDrug">⚠️ ยาที่แพ้ (คั่นด้วยลูกน้ำ — เตือนทันทีหากสแกนหรือค้นเจอ!):</label>
      <input class="inp" id="hpDrug" placeholder="เช่น เพนิซิลลิน, อะม็อกซีซิลลิน, ไอบูโพรเฟน, พาราเซตามอล">
      <label class="fld" for="hpFood">🥜 อาหารที่แพ้:</label>
      <input class="inp" id="hpFood" placeholder="เช่น ถั่วลิสง, กุ้ง, นมวัว">
      <label class="fld" for="hpCond">❤️ โรคประจำตัว / ภาวะสุขภาพ:</label>
      <input class="inp" id="hpCond" placeholder="เช่น เบาหวาน, ความดันสูง, โรคไต, หอบหืด, G6PD">
      <label class="fld" for="hpMeds">🕒 ยาที่ทานประจำ:</label>
      <input class="inp" id="hpMeds" placeholder="เช่น Metformin หลังอาหารเช้า-เย็น">
      <div class="row-act">
        <button type="button" class="btn btn-green" onclick="saveHealthProfile(this)">💾 บันทึกโปรไฟล์สุขภาพ</button>
        <span class="muted" id="hpStatus"></span>
      </div>
      <div id="allergyAlertBox" style="margin-top:10px;"></div>
    </div>

    <div class="card">
      <h2>📷 มุมมองกล้องล่าสุดจากแว่น <span class="muted" id="pTime"></span></h2>
      <div class="photo-box">
        <span class="muted" id="noImg">ยังไม่มีภาพจากแว่น (เปิดแว่นแล้วพูดหรือกดปุ่ม 1-3)</span>
        <img id="liveImg" alt="ภาพจากแว่น SeeSpeak">
      </div>
    </div>
    <div class="card">
      <h2>💬 บทสนทนาสด (Live Transcript)</h2>
      <div id="chatBox"><div class="muted">ยังไม่มีบทสนทนา...</div></div>
    </div>
    <div class="card">
      <h2>🚨 แจ้งเตือนฉุกเฉิน SOS <span class="muted" id="sosCh"></span></h2>
      <div style="margin-bottom:8px;display:flex;gap:8px;align-items:center;flex-wrap:wrap;">
        <button onclick="testSosNow(this)" style="padding:6px 12px;border-radius:8px;border:1px solid #F87171;background:rgba(220,38,38,.25);color:#FECACA;font-weight:700;cursor:pointer;">🧪 ทดสอบส่ง SOS เข้ามือถือตอนนี้</button>
        <span class="muted" id="sosTestMsg"></span>
      </div>
      <div id="sosBox"><div class="muted">ไม่มีเหตุฉุกเฉิน — พูด "ช่วยด้วย แจ้งญาติหน่อย" เพื่อทดสอบ</div></div>
    </div>
    <div class="card">
      <h2>🧠 ความจำส่วนตัว & ⏱️ ตัวจับเวลา</h2>
      <div id="timerBox"></div>
      <div id="noteBox"><div class="muted">ยังไม่มีโน้ตที่ฝากจำ — ลองพูด "จำไว้หน่อยว่า..."</div></div>
    </div>
  </div>
</div>
<script>
let hpLoadedOnce = false;
let senderLoadedOnce = false;
let lastPhotoSeq = -1;
function esc(s){return (s||'').replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));}
function fillTalk(txt){ const el=document.getElementById('cgMsg'); el.value=txt; el.focus(); }
async function sendTalkback(btn){
  const sender=document.getElementById('cgSender').value.trim();
  const message=document.getElementById('cgMsg').value.trim();
  const st=document.getElementById('talkStatus');
  if(!message){ st.textContent='⚠️ กรุณาพิมพ์ข้อความก่อนส่ง'; return; }
  btn.disabled=true; btn.textContent='⏳ กำลังส่งเสียง...';
  try{
    const r=await fetch('/api/caregiver-message',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({sender,message})});
    const d=await r.json();
    if(d.ok){
      st.textContent=(d.delivered?'✅ ':'🕒 ')+d.status;
      document.getElementById('cgMsg').value='';
      refresh();
    }else{ st.textContent='❌ '+(d.error||'ส่งไม่สำเร็จ'); }
  }catch(e){ st.textContent='❌ เชื่อมต่อไม่สำเร็จ'; }
  btn.disabled=false; btn.textContent='📢 ส่งเสียงเข้าหูแว่นทันที';
}
async function saveHealthProfile(btn){
  const st=document.getElementById('hpStatus');
  btn.disabled=true; btn.textContent='⏳ กำลังบันทึก...';
  try{
    const payload={
      drug_allergies: document.getElementById('hpDrug').value.trim(),
      food_allergies: document.getElementById('hpFood').value.trim(),
      conditions: document.getElementById('hpCond').value.trim(),
      regular_meds: document.getElementById('hpMeds').value.trim(),
    };
    const r=await fetch('/api/health-profile',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(payload)});
    const d=await r.json();
    st.textContent = d.ok ? '✅ บันทึกแล้ว! น้องซีพร้อมตรวจแพ้ยาอัตโนมัติทันที' : '❌ บันทึกไม่สำเร็จ';
    hpLoadedOnce = true;
    refresh();
  }catch(e){ st.textContent='❌ เชื่อมต่อไม่สำเร็จ'; }
  btn.disabled=false; btn.textContent='💾 บันทึกโปรไฟล์สุขภาพ';
}
async function testSosNow(btn){
  btn.disabled=true; btn.textContent='⏳ กำลังส่ง...';
  const msg=document.getElementById('sosTestMsg');
  try{
    const r=await fetch('/api/test-sos',{method:'POST'});
    const d=await r.json();
    let extra='';
    if(d.ntfy_fallback_payload){
      try{
        const nr = await fetch('https://ntfy.sh',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(d.ntfy_fallback_payload)});
        extra = nr.ok ? ' ✅ ส่งเข้าแอป ntfy แล้ว!' : (' (ntfy HTTP '+nr.status+')');
      }catch(ne){ extra=' (ntfy browser err)'; }
    }
    msg.textContent = 'ส่งแล้ว: '+(d.channels||[]).join(', ')+extra;
    refresh();
  }catch(e){ msg.textContent='ส่งไม่สำเร็จ'; }
  btn.disabled=false; btn.textContent='🧪 ทดสอบส่ง SOS เข้ามือถือตอนนี้';
}
function syncSpeedUi(spd){
  const v = Number(spd || 1.0);
  document.getElementById('pSpeed').textContent = '⚡ ความเร็ว ' + v.toFixed(v%1===0?1:2).replace(/0$/,'') + 'x';
  document.querySelectorAll('.spd-btn').forEach(b=>{
    const bs = Number(b.getAttribute('data-spd'));
    b.classList.toggle('active', Math.abs(bs - v) < 0.04);
  });
}
async function setSpeed(spd){
  const st = document.getElementById('spdStatus');
  st.textContent = '⏳ กำลังปรับ...';
  syncSpeedUi(spd);
  try{
    const r = await fetch('/api/speech-speed',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({speed:spd})});
    const d = await r.json();
    st.textContent = d.ok ? ('✅ ปรับเป็น ' + d.speed + 'x แล้ว!') : '❌ ปรับไม่สำเร็จ';
  }catch(e){ st.textContent = '❌ เชื่อมต่อไม่สำเร็จ'; }
}
async function refresh(){
  try{
    const r = await fetch('/api/dashboard-data?t='+Date.now());
    const d = await r.json();
    document.getElementById('sub').textContent = 'Model: '+(d.model||'รอแว่นเชื่อม')+' • Zone: '+d.region+' • v'+d.version;
    const po=document.getElementById('pOnline');
    po.textContent = d.glasses_online ? '🟢 แว่นออนไลน์พร้อมรับเสียง' : '⚪ แว่นออฟไลน์';
    po.className = 'pill ' + (d.glasses_online ? 'ok' : 'off');
    document.getElementById('pBat').textContent = '🔋 แบต '+(d.battery_pct!=null?d.battery_pct+'%':'--')+(d.battery_v?' ('+d.battery_v+'V)':'');
    document.getElementById('pVoice').textContent = '🎙️ '+(d.voice||'Leda');
    syncSpeedUi(d.speech_speed);
    document.getElementById('pStats').textContent = '🔍 ค้นเว็บ '+d.stats.searches+' • 💬 ข้อความ '+(d.stats.user_msgs||0)+' • 💊 เช็กยา '+(d.stats.med_checks||0);

    if(!senderLoadedOnce && d.sos_channels && d.sos_channels.caregiver_name){
      const el=document.getElementById('cgSender');
      if(!el.value && document.activeElement!==el){ el.value=d.sos_channels.caregiver_name; senderLoadedOnce=true; }
    }
    const hp=d.health_profile||{};
    if(!hpLoadedOnce){
      const activeId=document.activeElement?document.activeElement.id:'';
      if(!['hpDrug','hpFood','hpCond','hpMeds'].includes(activeId)){
        document.getElementById('hpDrug').value = hp.drug_allergies||'';
        document.getElementById('hpFood').value = hp.food_allergies||'';
        document.getElementById('hpCond').value = hp.conditions||'';
        document.getElementById('hpMeds').value = hp.regular_meds||'';
        if(hp.updated_at || hp.drug_allergies || hp.food_allergies || hp.conditions || hp.regular_meds) hpLoadedOnce=true;
      }
    }
    if(hp.updated_at){ document.getElementById('hpUpdated').textContent = 'อัปเดต: '+hp.updated_at; }

    const ab=document.getElementById('allergyAlertBox');
    ab.innerHTML = (d.allergy_alerts && d.allergy_alerts.length) ? d.allergy_alerts.map(a=>
      '<div class="item '+(a.danger_level==='CRITICAL_ALLERGY'?'sos':'warn')+'"><b>'+(a.danger_level==='CRITICAL_ALLERGY'?'🚨 เตือนแพ้ยาอันตราย: ':'⚠️ ข้อควรระวังยา: ')+esc(a.drug_name)+'</b>'
      +'<div class="muted">'+esc(a.time)+'</div><div>'+esc((a.matched||[]).join(' • '))+'</div></div>'
    ).join('') : '';

    const th=document.getElementById('talkHist');
    th.innerHTML = (d.caregiver_messages && d.caregiver_messages.length) ? d.caregiver_messages.slice(0,8).map(m=>{
      if(m.direction==='from_glasses'){
        return '<div class="item from-glasses"><b>👓 ผู้สวมแว่น → '+esc(m.recipient||'ผู้ดูแล')+':</b> '+esc(m.message)
          +'<div class="muted">'+esc(m.time)+' • ส่งผ่าน '+esc((m.channels||[]).join(', '))+'</div>'
          +(m.has_photo?'<img class="sos-img" src="/msg-photo/'+esc(m.id)+'.jpg">':'')+'</div>';
      }
      return '<div class="item talk"><b>📢 '+esc(m.sender)+' → แว่น:</b> '+esc(m.message)
        +'<div class="muted">'+esc(m.time)+' • '+(m.delivered?'✅ พูดออกแว่นแล้ว':'🕒 รอแว่นออนไลน์')+'</div></div>';
    }).join('') : '<div class="muted">ยังไม่มีข้อความแชทสองทาง — พูดใส่แว่น "ส่งข้อความไปหาแม่ว่า..." หรือพิมพ์ตอบกลับด้านบน</div>';

    const ch=[]; if(d.sos_channels.ntfy) ch.push('ntfy('+d.sos_channels.ntfy_topic+')'); if(d.sos_channels.caregiver_extra) ch.push('ช่องทางเสริม'); if(d.sos_channels.telegram) ch.push('Telegram'); if(d.sos_channels.line) ch.push('LINE'); if(d.sos_channels.webhook) ch.push('Webhook');
    const care = d.sos_channels.caregiver_name ? ('ผู้ดูแล: '+d.sos_channels.caregiver_name+' • ') : '';
    document.getElementById('sosCh').textContent = care + (ch.length ? ('เชื่อมต่อ: '+ch.join(', ')) : 'แสดงผลบน Dashboard');
    if(d.has_photo){
      document.getElementById('noImg').style.display='none';
      const img=document.getElementById('liveImg');
      img.style.display='block';
      const seq = (d.photo_seq != null) ? d.photo_seq : Date.now();
      if(seq !== lastPhotoSeq){
        lastPhotoSeq = seq;
        img.src='/latest-photo.jpg?seq='+seq;
      }
      document.getElementById('pTime').textContent = d.photo_time || '';
    }
    const cb=document.getElementById('chatBox');
    cb.innerHTML = d.chat_log.length ? d.chat_log.map(x=>
      '<div class="item"><div class="muted">'+esc(x.time)+'</div><div class="u">🗣️ '+esc(x.user)+'</div><div class="a">🤖 '+esc(x.ai)+'</div></div>'
    ).join('') : '<div class="muted">ยังไม่มีบทสนทนา...</div>';

    const sb=document.getElementById('sosBox');
    sb.innerHTML = d.sos_history.length ? d.sos_history.map(s=>
      '<div class="item sos"><b>🚨 '+esc(s.message)+'</b><div class="muted">'+esc(s.time)+' • แบต '+(s.bat_pct!=null?s.bat_pct+'%':'--')+' • ส่งผ่าน '+esc(s.channels.join(', '))+'</div>'
      +(s.has_photo?'<img class="sos-img" src="/sos-photo/'+esc(s.id)+'.jpg">':'')+'</div>'
    ).join('') : '<div class="muted">ไม่มีเหตุฉุกเฉิน — พูด "ช่วยด้วย แจ้งญาติหน่อย" เพื่อทดสอบ</div>';

    const tb=document.getElementById('timerBox');
    tb.innerHTML = d.timers.length ? d.timers.map(t=>
      '<div class="item" style="border-color:#F59E0B;">⏱️ <b>'+esc(t.label)+'</b> — เหลืออีก <b>'+t.remaining_sec+' วิ</b></div>'
    ).join('') : '';

    const nb=document.getElementById('noteBox');
    nb.innerHTML = d.notes.length ? d.notes.map(n=>
      '<div class="item"><b>['+esc(n.category)+']</b> '+esc(n.content)+'<div class="muted">'+esc(n.saved_at)+'</div></div>'
    ).join('') : '<div class="muted">ยังไม่มีโน้ตที่ฝากจำ — ลองพูด "จำไว้หน่อยว่า..."</div>';
  }catch(e){}
}
refresh();
setInterval(refresh, 3000);
</script>
</body>
</html>"""
    )


# ---------------------------------------------------------------------------
# 7. WebSocket Endpoint หลักสำหรับแว่นตา SeeSpeak
# ---------------------------------------------------------------------------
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

    req_voice = esp_ws.query_params.get("voice", "").strip()
    active_voice = req_voice if (req_voice in ALLOWED_VOICES) else GEMINI_VOICE_NAME
    use_adpcm = esp_ws.query_params.get("codec", "").strip().lower() == "adpcm"
    runtime_state["last_codec"] = "adpcm" if use_adpcm else "pcm16"
    if "speed" in esp_ws.query_params:
        init_speed = normalize_speech_speed(esp_ws.query_params.get("speed"))
    else:
        init_speed = normalize_speech_speed(runtime_state.get("speech_speed", 1.0))
    runtime_state["speech_speed"] = init_speed

    runtime_state["sessions_served"] += 1
    logger.info(
        "แว่น SeeSpeak ขอเชื่อมต่อเข้ามา (%s, bat=%s%%, mv=%s, voice=%s, speed=%.2fx, codec=%s) -> กำลังเปิดท่อ Gemini Live V4.5...",
        esp_ws.client,
        init_bat_pct,
        init_bat_mv,
        active_voice,
        init_speed,
        "adpcm" if use_adpcm else "pcm16",
    )

    try:
        initial_ws, active_model = await connect_gemini_live(api_key, voice_name=active_voice)
    except GeminiConnectError as exc:
        runtime_state["last_error"] = str(exc)
        logger.error("เปิดเซสชัน Gemini Live ไม่สำเร็จ [%s]: %s", exc.reason, exc)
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
    logger.info(
        "เปิดท่อคุยสด SeeSpeak V4.5 <-> %s (เสียง %s, ความเร็ว %.2fx, %d Tools) เรียบร้อยแล้ว!",
        active_model,
        active_voice,
        init_speed,
        len(LIVE_TOOLS_DECLARATION[0]["functionDeclarations"]),
    )

    req_host = (esp_ws.headers.get("host") or "").strip()
    derived_base_url = PUBLIC_BASE_URL or (f"https://{req_host}" if req_host else "")
    asyncio.create_task(warm_voice_cues_bg(api_key, active_voice))

    session: dict[str, Any] = {
        "ws": initial_ws,
        "model": active_model,
        "voice": active_voice,
        "speed": init_speed,
        "handle": None,
        "go_away_pending": False,
        "bat_pct": init_bat_pct,
        "bat_mv": init_bat_mv,
        "sos_cfg": {},
        "public_base_url": derived_base_url,
        "pending_chat_label": "",
        "is_system_turn": False,
    }
    esp_closed = asyncio.Event()
    upstream_ready = asyncio.Event()
    upstream_ready.set()
    flash_photo_event = asyncio.Event()

    jpeg_buffer = bytearray()
    turn_pcm_buf = bytearray()  # V4.5.5 Atomic Mode-2: เก็บเสียงพูดรอบนี้แล้วส่งคู่ภาพล่าสุดใน 1 clientContent เทิร์นเดียว (ไวขึ้น + 0% Off-By-1 + ไม่ส่งเสียงรบกวนเข้า Google!)
    pcm_tx_accum = bytearray()
    adpcm_step_state = [0]
    out_pcm_chunk_bytes = ADPCM_PCM_CHUNK_BYTES if use_adpcm else OUTBOUND_PCM_CHUNK_BYTES
    latest_jpeg_b64: str = ""
    latest_jpeg_ts: float = 0.0
    awaiting_flash_photo: bool = False
    recent_history: list[str] = []
    downsampler = StatefulDownsampler24to16()
    stretcher = StatefulTimeStretcher(init_speed)

    ai_is_speaking = False
    user_activity_open = False
    drop_current_turn_audio = False
    pending_system_reply_until = 0.0  # ป้องกันเสียงสั่น/เสียงแทรกจากไมค์มาตัดบทต้อนรับ ปุ่มกด หรือเสียงฝากจากญาติ!
    turn_audio_bytes = 0
    turn_peak_rms = 0.0
    turn_rms_sum = 0.0
    turn_rms_blocks = 0
    turn_voiced_rms_sum = 0.0
    turn_voiced_blocks = 0
    turn_clipped_samples = 0
    turn_total_samples = 0
    turn_gen = 0
    turn_audio_pkts = 0  # นับแพ็กเก็ตในเทิร์น: 2 แพ็กเก็ตแรกส่ง 64ms ทันที (Fast-Start ~280ms ไวขึ้น!) แล้วค่อยขยายเป็น 240ms!

    session_timers: dict[str, dict[str, Any]] = {}

    gemini_send_lock = asyncio.Lock()
    gemini_reconnect_lock = asyncio.Lock()
    caregiver_deliver_lock = asyncio.Lock()
    outbound_q: asyncio.Queue[tuple[int, bytes]] = asyncio.Queue(maxsize=2500)

    def pack_audio_frame(pcm_bytes: bytes) -> bytes:
        if use_adpcm:
            enc, nxt_idx = encode_ima_adpcm_block(pcm_bytes, adpcm_step_state[0])
            adpcm_step_state[0] = nxt_idx
            return bytes([MSG_AI_AUDIO_ADPCM]) + enc
        return bytes([MSG_AI_AUDIO_PCM]) + pcm_bytes

    def drain_outbound_queue() -> int:
        pcm_tx_accum.clear()
        adpcm_step_state[0] = 0
        drained = 0
        while not outbound_q.empty():
            try:
                outbound_q.get_nowait()
                drained += 1
            except asyncio.QueueEmpty:
                break
        return drained

    def flush_pcm_accum(gen: int) -> None:
        tail = stretcher.flush()
        if tail and not drop_current_turn_audio and gen == turn_gen:
            pcm_tx_accum.extend(tail)
            while len(pcm_tx_accum) >= out_pcm_chunk_bytes:
                chunk = bytes(pcm_tx_accum[:out_pcm_chunk_bytes])
                del pcm_tx_accum[:out_pcm_chunk_bytes]
                enqueue_outbound(pack_audio_frame(chunk), gen)
        if len(pcm_tx_accum) >= 2 and not drop_current_turn_audio and gen == turn_gen:
            usable = len(pcm_tx_accum) - (len(pcm_tx_accum) % 2)
            if usable >= 2:
                enqueue_outbound(pack_audio_frame(bytes(pcm_tx_accum[:usable])), gen)
        pcm_tx_accum.clear()
        adpcm_step_state[0] = 0

    def set_speed_live(new_speed: float, sync_esp: bool = True) -> float:
        spd = normalize_speech_speed(new_speed)
        session["speed"] = spd
        stretcher.set_speed(spd)
        runtime_state["speech_speed"] = spd
        if sync_esp and not esp_closed.is_set():
            spd_byte = max(85, min(200, int(round(spd * 100))))
            enqueue_outbound(bytes([MSG_AI_SET_SPEED, spd_byte]), turn_gen, critical=True)
        return spd

    def enqueue_outbound(frame: bytes, gen: int, critical: bool = False) -> None:
        try:
            outbound_q.put_nowait((gen, frame))
        except asyncio.QueueFull:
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
        nonlocal turn_rms_sum, turn_rms_blocks, turn_voiced_rms_sum, turn_voiced_blocks, turn_clipped_samples, turn_total_samples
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
            session["handle"] = None
            logger.warning("ท่อ Gemini รีเฟรช (%s) -> กำลังเปิดท่อใหม่พร้อมล็อกเสียง %s...", reason, session["voice"])
            backoffs = (0.3, 0.7, 1.5, 2.5, 3.5)
            for attempt, delay_s in enumerate(backoffs):
                if esp_closed.is_set():
                    return False
                try:
                    new_ws, new_model = await connect_gemini_live(
                        api_key,
                        resume_handle=None,
                        preferred_model=session["model"],
                        memory_summary=build_memory_summary(),
                        voice_name=session["voice"],
                    )
                    session["ws"] = new_ws
                    session["model"] = new_model
                    user_activity_open = False
                    ai_is_speaking = False
                    drop_current_turn_audio = False
                    turn_pcm_buf.clear()
                    turn_audio_bytes = 0
                    turn_peak_rms = 0.0
                    turn_rms_sum = 0.0
                    turn_rms_blocks = 0
                    turn_voiced_rms_sum = 0.0
                    turn_voiced_blocks = 0
                    turn_clipped_samples = 0
                    turn_total_samples = 0
                    downsampler.reset()
                    stretcher.reset()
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

    # --- ระบบ Voice Timer พูดเตือนอัตโนมัติเข้าแว่นเมื่อครบเวลา ---
    def _create_voice_timer(seconds: int, label: str) -> dict:
        sec = max(1, min(14400, int(seconds)))
        lbl = (label or "เตือนความจำ").strip()[:80]
        tid = uuid.uuid4().hex[:8]
        fire_at = time.time() + sec

        async def _timer_worker():
            nonlocal drop_current_turn_audio, pending_system_reply_until
            try:
                await asyncio.sleep(sec)
                # รอจังหวะเงียบสูงสุด 15 วิ ไม่ให้แทรกกลางคำพูด
                wait_end = time.time() + 15.0
                while not esp_closed.is_set() and (ai_is_speaking or user_activity_open) and time.time() < wait_end:
                    await asyncio.sleep(0.4)
                if esp_closed.is_set():
                    return
                runtime_state["timers_triggered"] += 1
                p = "ครับ" if (session["voice"] in MALE_VOICES) else "ค่ะ"
                pe = "ครับ" if (session["voice"] in MALE_VOICES) else "คะ"
                drop_current_turn_audio = False
                pending_system_reply_until = time.time() + 6.0
                session["is_system_turn"] = True
                alert_text = (
                    f"พูดแจ้งเตือนผู้ใช้งานอย่างสดใสชัดเจนเป็นภาษาไทยตรงตัวว่า: "
                    f"\"แจ้งเตือน{p} ครบเวลาสำหรับ {lbl} แล้วนะ{pe}\""
                )
                logger.info("⏱️ Voice Timer ครบเวลา [%s] -> ส่งเสียงเตือนลงแว่น!", lbl)
                await send_gemini_json(
                    {
                        "clientContent": {
                            "turns": [{"role": "user", "parts": [{"text": alert_text}]}],
                            "turnComplete": True,
                        }
                    },
                    wait_ready=True,
                )
            except asyncio.CancelledError:
                pass
            finally:
                session_timers.pop(tid, None)
                dashboard_state["active_timers"].pop(tid, None)

        task = asyncio.create_task(_timer_worker())
        meta = {"label": lbl, "fire_at": fire_at, "total_sec": sec, "task": task}
        session_timers[tid] = meta
        dashboard_state["active_timers"][tid] = {"label": lbl, "fire_at": fire_at, "total_sec": sec}
        if sec >= 60:
            mins, rem = divmod(sec, 60)
            dur_th = f"{mins} นาที" + (f" {rem} วินาที" if rem else "")
        else:
            dur_th = f"{sec} วินาที"
        return {"ok": True, "timer_id": tid, "label": lbl, "seconds": sec, "summary_thai": f"ตั้งเวลา {dur_th} สำหรับ '{lbl}' เรียบร้อยแล้ว"}

    def _manage_voice_timers(action: str, label: str = "") -> dict:
        act = (action or "list").strip().lower()
        now = time.time()
        if act == "cancel":
            lbl = (label or "").strip().lower()
            cancelled = 0
            for tid, info in list(session_timers.items()):
                if not lbl or lbl in info["label"].lower():
                    info["task"].cancel()
                    session_timers.pop(tid, None)
                    dashboard_state["active_timers"].pop(tid, None)
                    cancelled += 1
            if cancelled == 0:
                return {"ok": False, "summary_thai": "ไม่มีตัวจับเวลาที่กำลังทำงานอยู่"}
            return {"ok": True, "cancelled": cancelled, "summary_thai": f"ยกเลิกตัวจับเวลาเรียบร้อยแล้ว {cancelled} รายการ"}

        if not session_timers:
            return {"ok": True, "count": 0, "summary_thai": "ตอนนี้ไม่มีตัวจับเวลาที่ตั้งไว้"}
        lines = []
        for info in session_timers.values():
            rem = max(0, int(round(info["fire_at"] - now)))
            m, s = divmod(rem, 60)
            t_str = f"{m} นาที {s} วินาที" if m else f"{s} วินาที"
            lines.append(f"{info['label']} เหลืออีก {t_str}")
        return {"ok": True, "count": len(lines), "summary_thai": "ตัวจับเวลาที่ทำงานอยู่: " + ", ".join(lines)}

    async def execute_tool_call(fn_name: str, args: dict) -> dict:
        """ศูนย์กลางประมวลผล 12 เครื่องมืออัจฉริยะ (ปลอดภัย 100% ไม่ทำให้เซสชันหลุด)"""
        try:
            if fn_name == "get_battery_status":
                return format_battery_status(session["bat_pct"], session["bat_mv"])
            if fn_name == "get_thai_datetime":
                return format_thai_datetime()
            if fn_name == "search_web_and_news":
                return await asyncio.wait_for(
                    tool_search_web_and_news(str(args.get("query", "")), str(args.get("topic", "general"))),
                    timeout=8.5,
                )
            if fn_name == "get_thai_weather":
                return await asyncio.wait_for(
                    tool_get_thai_weather(str(args.get("location", "รังสิต"))),
                    timeout=9.5,
                )
            if fn_name == "convert_currency":
                return await asyncio.wait_for(
                    tool_convert_currency(
                        float(args.get("amount", 1)),
                        str(args.get("from_currency", "USD")),
                        str(args.get("to_currency", "THB")),
                    ),
                    timeout=6.0,
                )
            if fn_name == "calculate_math":
                return tool_calculate_math(str(args.get("expression", "")))
            if fn_name == "save_personal_note":
                return tool_save_note(str(args.get("content", "")), str(args.get("category", "ทั่วไป")))
            if fn_name == "get_personal_notes":
                return tool_get_notes(str(args.get("keyword", "")))
            if fn_name == "delete_personal_note":
                return tool_delete_note(str(args.get("keyword", "")))
            if fn_name == "set_voice_timer":
                return _create_voice_timer(int(args.get("seconds", 60)), str(args.get("label", "เตือนความจำ")))
            if fn_name == "manage_voice_timers":
                return _manage_voice_timers(str(args.get("action", "list")), str(args.get("label", "")))
            if fn_name == "take_flash_photo":
                runtime_state["flash_photos_triggered"] += 1
                logger.info("🔦 AI เรียก take_flash_photo (%s) -> รอรับภาพ XGA+แฟลชจากแว่น...", args.get("reason", ""))
                try:
                    await asyncio.wait_for(flash_photo_event.wait(), timeout=6.0)
                    return {
                        "ok": True,
                        "flash_captured": True,
                        "summary_thai": "เปิดแฟลชถ่ายภาพใหม่เรียบร้อย กำลังส่งภาพแฟลชล่าสุดตามไปในข้อความถัดไป",
                    }
                except asyncio.TimeoutError:
                    awaiting_flash_photo = False
                    return {
                        "ok": False,
                        "flash_captured": False,
                        "summary_thai": "แว่นส่งภาพแฟลชไม่ทัน ให้อธิบายจากภาพที่มีอยู่สั้นๆ 1-2 ประโยคได้เลย",
                    }
            if fn_name == "check_medication_safety":
                inc_web = args.get("include_web_info", True)
                if isinstance(inc_web, str):
                    inc_web = inc_web.lower() not in ("false", "0", "no")
                res = await asyncio.wait_for(
                    tool_check_medication_safety(str(args.get("drug_name", "")), bool(inc_web)),
                    timeout=8.5,
                )
                if res.get("danger_level") in ("CRITICAL_ALLERGY", "CRITICAL_CAUTION"):
                    # สั่งแว่นสั่นเตือนฉุกเฉิน 3 จังหวะ (0x15, pattern=1) ทันทีเมื่อตรวจพบยา/อาหารที่แพ้!
                    enqueue_outbound(bytes([MSG_AI_VIBRATE_ALERT, 1]), turn_gen, critical=True)
                return res
            if fn_name == "manage_health_profile":
                return tool_manage_health_profile(
                    action=str(args.get("action", "get")),
                    drug_allergies=str(args.get("drug_allergies", "")),
                    food_allergies=str(args.get("food_allergies", "")),
                    conditions=str(args.get("conditions", "")),
                    regular_meds=str(args.get("regular_meds", "")),
                    source="voice",
                )
            if fn_name == "set_speech_speed":
                act = str(args.get("action", "get")).strip().lower()
                cur_spd = normalize_speech_speed(session.get("speed", 1.0))
                if act == "get":
                    return {
                        "ok": True,
                        "speed": cur_spd,
                        "summary_thai": f"ความเร็วเสียงปัจจุบันอยู่ที่ {format_speed_label(cur_spd)}",
                    }
                if act in ("normal", "reset", "default"):
                    new_spd = set_speed_live(1.0, sync_esp=True)
                elif act in ("faster", "up", "increase"):
                    new_spd = set_speed_live(step_speech_speed(cur_spd, +1), sync_esp=True)
                elif act in ("slower", "down", "decrease"):
                    new_spd = set_speed_live(step_speech_speed(cur_spd, -1), sync_esp=True)
                else:
                    req_s = args.get("speed", cur_spd)
                    new_spd = set_speed_live(req_s, sync_esp=True)
                logger.info("⚡ ผู้ใช้สั่งปรับความเร็วเสียงด้วยเสียง -> %.2fx (%s)", new_spd, act)
                return {
                    "ok": True,
                    "speed": new_spd,
                    "summary_thai": f"ปรับความเร็วเสียงพูดเป็น {format_speed_label(new_spd)} และบันทึกลงแว่นถาวรเรียบร้อยแล้ว",
                }
            if fn_name == "send_message_to_caregiver":
                ap_raw = args.get("attach_photo", False)
                if isinstance(ap_raw, str):
                    ap_flag = ap_raw.strip().lower() in ("true", "1", "yes")
                else:
                    ap_flag = bool(ap_raw)
                res = await asyncio.wait_for(
                    tool_send_caregiver_message(
                        str(args.get("message", "")),
                        recipient=str(args.get("recipient", "")),
                        attach_photo=ap_flag,
                        bat_pct=session["bat_pct"],
                        latest_jpeg_b64=latest_jpeg_b64,
                        sos_cfg=session.get("sos_cfg"),
                        public_base_url=session.get("public_base_url", ""),
                    ),
                    timeout=10.0,
                )
                fb_ntfy = res.pop("ntfy_fallback_payload", None)
                if fb_ntfy:
                    try:
                        raw_ntfy = json.dumps(fb_ntfy, ensure_ascii=False).encode("utf-8")
                        if len(raw_ntfy) > 1950 and isinstance(fb_ntfy.get("message"), str):
                            fb_ntfy["message"] = fb_ntfy["message"][:240] + "..."
                            raw_ntfy = json.dumps(fb_ntfy, ensure_ascii=False).encode("utf-8")
                        enqueue_outbound(bytes([MSG_AI_SEND_NTFY]) + raw_ntfy, turn_gen, critical=True)
                        logger.info("📲 ส่งต่อข้อความปกติผ่าน 0x14 ให้แว่นยิงเข้า ntfy.sh จากไอพีผู้ใช้โดยตรง (%d bytes)!", len(raw_ntfy))
                    except Exception as exc:
                        logger.warning("ส่งต่อข้อความ 0x14 ไม่สำเร็จ: %s", exc)
                res["reply_language"] = "ตอบเป็นภาษาไทย 100% เท่านั้น ห้ามตอบภาษาอังกฤษ"
                return res
            if fn_name == "send_sos_alert":
                res = await asyncio.wait_for(
                    tool_send_sos_alert(
                        str(args.get("message", "ขอความช่วยเหลือฉุกเฉิน")),
                        session["bat_pct"],
                        session["bat_mv"],
                        latest_jpeg_b64,
                        sos_cfg=session.get("sos_cfg"),
                        public_base_url=session.get("public_base_url", ""),
                    ),
                    timeout=10.0,
                )
                fb_ntfy = res.pop("ntfy_fallback_payload", None)
                if fb_ntfy:
                    try:
                        raw_ntfy = json.dumps(fb_ntfy, ensure_ascii=False).encode("utf-8")
                        enqueue_outbound(bytes([MSG_AI_SEND_NTFY]) + raw_ntfy, turn_gen, critical=True)
                        logger.info("📲 ส่งต่อ SOS ผ่าน 0x14 ให้แว่นยิงเข้า ntfy.sh จากไอพีผู้ใช้โดยตรง (%d bytes)!", len(raw_ntfy))
                    except Exception as exc:
                        logger.warning("ส่งต่อ 0x14 ไม่สำเร็จ: %s", exc)
                res["reply_language"] = "ตอบเป็นภาษาไทย 100% เท่านั้น ห้ามตอบภาษาอังกฤษ"
                return res
            return {"error": f"unknown tool {fn_name}"}
        except asyncio.TimeoutError:
            return {"ok": False, "summary_thai": "เชื่อมต่อข้อมูลภายนอกช้าเกินกำหนด ให้แจ้งผู้ใช้อย่างสุภาพเป็นภาษาไทย"}
        except Exception as exc:
            logger.warning("Tool %s error: %s", fn_name, exc)
            return {"ok": False, "summary_thai": f"เครื่องมือ {fn_name} ขัดข้องชั่วคราว ให้แจ้งผู้ใช้เป็นภาษาไทย"}

    async def esp_to_gemini():
        nonlocal user_activity_open, ai_is_speaking, drop_current_turn_audio, pending_system_reply_until
        nonlocal latest_jpeg_b64, latest_jpeg_ts, awaiting_flash_photo, turn_audio_bytes, turn_peak_rms, turn_gen
        nonlocal turn_rms_sum, turn_rms_blocks, turn_voiced_rms_sum, turn_voiced_blocks, turn_clipped_samples, turn_total_samples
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
                    pending_system_reply_until = 0.0
                    downsampler.reset()
                    stretcher.reset()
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

                elif opcode == MSG_ESP_SOS_CONFIG and payload:
                    try:
                        cfg = json.loads(payload.decode("utf-8", errors="ignore"))
                        if isinstance(cfg, dict):
                            session["sos_cfg"] = {
                                "name": str(cfg.get("name", ""))[:60],
                                "phone": str(cfg.get("phone", ""))[:30],
                                "ntfy": str(cfg.get("ntfy", ""))[:80],
                                "extra": str(cfg.get("extra", ""))[:240],
                            }
                            dashboard_state["caregiver"] = {
                                "name": session["sos_cfg"]["name"],
                                "phone": session["sos_cfg"]["phone"],
                                "ntfy": session["sos_cfg"]["ntfy"] or NTFY_DEFAULT_TOPIC,
                                "extra": session["sos_cfg"]["extra"],
                                "has_extra": bool(session["sos_cfg"]["extra"]),
                            }
                            esp_allergies = str(cfg.get("allergies", "")).strip()[:240]
                            esp_conds = str(cfg.get("conditions", "")).strip()[:240]
                            hp_cur = dashboard_state["health_profile"]
                            if (esp_allergies or esp_conds) and hp_cur.get("source") != "dashboard":
                                merged_existing = (hp_cur.get("drug_allergies", "") + " " + hp_cur.get("food_allergies", "")).lower()
                                add_al = esp_allergies if (esp_allergies and esp_allergies.lower() not in merged_existing) else ""
                                add_cd = esp_conds if (esp_conds and esp_conds.lower() not in hp_cur.get("conditions", "").lower()) else ""
                                if add_al or add_cd:
                                    tool_manage_health_profile(
                                        action="add",
                                        drug_allergies=add_al,
                                        conditions=add_cd,
                                        source="glasses",
                                    )
                            logger.info(
                                "อัปเดตข้อมูลผู้ดูแล SOS & สุขภาพจากแว่น: name=%s, ntfy=%s, allergies=%s",
                                session["sos_cfg"]["name"],
                                session["sos_cfg"]["ntfy"],
                                bool(esp_allergies),
                            )
                    except Exception as exc:
                        logger.warning("อ่าน MSG_ESP_SOS_CONFIG ไม่สำเร็จ: %s", exc)

                elif opcode == MSG_ESP_WELCOME:
                    w_mode = payload[0] if payload else 1
                    welcome_prompt = build_welcome_prompt(w_mode, session["bat_pct"], session["voice"], session["bat_mv"])
                    turn_gen += 1
                    drain_outbound_queue()
                    downsampler.reset()
                    stretcher.reset()
                    drop_current_turn_audio = False
                    pending_system_reply_until = time.time() + 6.0
                    session["pending_chat_label"] = "👋 ต้อนรับเปิดเครื่อง"
                    session["is_system_turn"] = True
                    runtime_state["welcomes_spoken"] += 1
                    logger.info("ส่งบทพูดต้อนรับเปิดเครื่อง (mode=%d, voice=%s, bat=%s%%)", w_mode, session["voice"], session["bat_pct"])
                    await send_gemini_json(
                        {
                            "clientContent": {
                                "turns": [{"role": "user", "parts": [{"text": welcome_prompt}]}],
                                "turnComplete": True,
                            }
                        },
                        wait_ready=True,
                    )

                elif opcode == MSG_ESP_AUDIO_PCM and payload:
                    # ปิด Barge-In + ป้องกันเสียงมอเตอร์สั่นแทรกมาตัดบทต้อนรับ/ปุ่มกด/ข้อความจากญาติ!
                    if ai_is_speaking or (time.time() < pending_system_reply_until):
                        continue
                    blk_rms, blk_clip, blk_n = calc_pcm16_stats(payload)
                    if blk_rms > turn_peak_rms:
                        turn_peak_rms = blk_rms
                    turn_rms_sum += blk_rms
                    turn_rms_blocks += 1
                    if blk_rms >= 240.0:
                        turn_voiced_rms_sum += blk_rms
                        turn_voiced_blocks += 1
                    turn_clipped_samples += blk_clip
                    turn_total_samples += blk_n
                    turn_audio_bytes += len(payload)

                    if not user_activity_open:
                        user_activity_open = True
                        drop_current_turn_audio = False
                        turn_pcm_buf.clear()
                    # เก็บเสียงพูดลงบัฟเฟอร์ชั่วคราว (สูงสุด ~16.8 วิ) เพื่อส่งพร้อมภาพล่าสุดใน 1 clientContent เทิร์นเดียว!
                    if len(turn_pcm_buf) < 540_000:
                        turn_pcm_buf.extend(payload)

                elif opcode == MSG_ESP_JPEG_CHUNK and payload:
                    if len(jpeg_buffer) < 350_000:
                        jpeg_buffer.extend(payload)

                elif opcode == MSG_ESP_JPEG_END:
                    if payload and len(jpeg_buffer) < 350_000:
                        jpeg_buffer.extend(payload)
                    if len(jpeg_buffer) > 500:
                        raw_jpg = bytes(jpeg_buffer)
                        if ENABLE_SERVER_IMAGE_POSTPROCESS and HAS_PIL:
                            raw_jpg, lum_b, lum_a = await asyncio.to_thread(correct_ov5640_purple_cast, raw_jpg)
                            logger.info("รับภาพกล้องสด (%d bytes, lum=%d->%d) พร้อมส่งคู่คำพูดทันที!", len(raw_jpg), lum_b, lum_a)
                        else:
                            logger.info("รับภาพดิบจากกล้อง (%d bytes, RAW 100%%) พร้อมส่งคู่คำพูดทันที!", len(raw_jpg))
                        img_b64 = base64.b64encode(raw_jpg).decode("ascii")
                        latest_jpeg_b64 = img_b64
                        latest_jpeg_ts = time.time()
                        dashboard_state["latest_jpeg_bytes"] = raw_jpg
                        dashboard_state["latest_jpeg_time"] = format_thai_datetime()["time_24h"]
                        dashboard_state["latest_jpeg_seq"] += 1
                        runtime_state["images_forwarded"] += 1
                        if awaiting_flash_photo:
                            awaiting_flash_photo = False
                        flash_photo_event.set()
                    jpeg_buffer.clear()

                elif opcode == MSG_ESP_BUTTON_CMD and payload:
                    mode_id = payload[0]
                    prompt_text = get_button_mode_prompt(mode_id, session["voice"])
                    if prompt_text:
                        turn_gen += 1
                        drain_outbound_queue()
                        downsampler.reset()
                        stretcher.reset()
                        if user_activity_open:
                            user_activity_open = False
                            turn_pcm_buf.clear()
                            turn_audio_bytes = 0
                            turn_peak_rms = 0.0
                            turn_rms_sum = 0.0
                            turn_rms_blocks = 0
                            turn_voiced_rms_sum = 0.0
                            turn_voiced_blocks = 0
                            turn_clipped_samples = 0
                            turn_total_samples = 0
                        drop_current_turn_audio = False
                        pending_system_reply_until = time.time() + 6.0
                        session["pending_chat_label"] = f"🔘 ปุ่มกดโหมด {mode_id}"
                        session["is_system_turn"] = True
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
                                                    {"inlineData": {"mimeType": "image/jpeg", "data": latest_jpeg_b64}},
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
                            p_end = "ครับ" if (session["voice"] in MALE_VOICES) else "ค่ะ"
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

                elif opcode == MSG_ESP_SPEECH_END:
                    if user_activity_open:
                        user_activity_open = False
                        avg_rms = (turn_rms_sum / turn_rms_blocks) if turn_rms_blocks > 0 else 0.0
                        voiced_avg_rms = (turn_voiced_rms_sum / turn_voiced_blocks) if turn_voiced_blocks > 0 else avg_rms
                        # V4.5.7: วัดจากช่วงที่มีเสียงพูดจริง (voiced_avg_rms) เพื่อไม่ให้ช่วงรอจังหวะหายใจ 0.5-1.05 วิมาหักคะแนน RMS!
                        has_voice_energy = (
                            voiced_avg_rms >= MIN_TURN_AVG_RMS
                            or avg_rms >= MIN_TURN_AVG_RMS
                            or (turn_peak_rms >= 950.0 and voiced_avg_rms >= 180.0)
                        )
                        is_real_speech = (
                            turn_audio_bytes >= MIN_TURN_AUDIO_BYTES
                            and turn_peak_rms >= MIN_TURN_PEAK_RMS
                            and has_voice_energy
                        )
                        clip_pct = round((turn_clipped_samples * 100.0) / max(1, turn_total_samples), 2)
                        dur_ms = int(round(turn_audio_bytes / 32.0))
                        runtime_state["recent_mic_turns"].insert(
                            0,
                            {
                                "time": format_thai_datetime()["time_24h"],
                                "bytes": turn_audio_bytes,
                                "dur_ms": dur_ms,
                                "peak_rms": round(turn_peak_rms, 1),
                                "avg_rms": round(voiced_avg_rms, 1),
                                "clip_pct": clip_pct,
                                "valid": is_real_speech,
                            },
                        )
                        del runtime_state["recent_mic_turns"][10:]
                        logger.info(
                            "ผู้ใช้พูดจบ (bytes=%d, peak_rms=%.0f, voiced_rms=%.0f, avg_rms=%.0f, clip=%.1f%%, valid=%s)",
                            turn_audio_bytes,
                            turn_peak_rms,
                            voiced_avg_rms,
                            avg_rms,
                            clip_pct,
                            is_real_speech,
                        )
                        spoken_pcm = bytes(turn_pcm_buf)
                        turn_pcm_buf.clear()
                        turn_audio_bytes = 0
                        turn_peak_rms = 0.0
                        turn_rms_sum = 0.0
                        turn_rms_blocks = 0
                        turn_voiced_rms_sum = 0.0
                        turn_voiced_blocks = 0
                        turn_clipped_samples = 0
                        turn_total_samples = 0
                        if is_real_speech and len(spoken_pcm) >= 2 and not ai_is_speaking:
                            drop_current_turn_audio = False
                            pending_system_reply_until = time.time() + 3.0
                            audio_b64 = base64.b64encode(spoken_pcm).decode("ascii")
                            turn_parts: list[dict[str, Any]] = []
                            if latest_jpeg_b64:
                                turn_parts.append({"inlineData": {"mimeType": "image/jpeg", "data": latest_jpeg_b64}})
                            turn_parts.append({"inlineData": {"mimeType": "audio/pcm;rate=16000", "data": audio_b64}})
                            session["pending_chat_label"] = f"🗣️ คำถามเสียงสด ({dur_ms / 1000.0:.1f} วิ)"
                            session["is_system_turn"] = False
                            # V4.5.5 Atomic Turn: ส่งภาพล่าสุด + เสียงพูดพร้อมกันใน 1 clientContent เทิร์นเดียว!
                            # ไวขึ้น 0.5-1.5 วิ และไม่มีวันย้อนตอบวัตถุเก่า (0% Off-By-1)!
                            await send_gemini_json(
                                {
                                    "clientContent": {
                                        "turns": [{"role": "user", "parts": turn_parts}],
                                        "turnComplete": True,
                                    }
                                },
                                wait_ready=True,
                            )
                        else:
                            runtime_state["noise_turns_dropped"] += 1
                            logger.info("กรองเสียงรบกวนสั้นออกก่อนส่งเข้า Google (0% โควตาสูญเปล่า & 0% ตอบหลอน!)")

        except WebSocketDisconnect:
            logger.info("แว่น SeeSpeak ตัดการเชื่อมต่อ")
        except Exception as exc:
            runtime_state["last_error"] = f"esp_to_gemini: {exc}"
            logger.warning("esp_to_gemini หยุดทำงาน: %s", exc)
        finally:
            esp_closed.set()

    async def gemini_to_queue():
        nonlocal ai_is_speaking, drop_current_turn_audio, pending_system_reply_until, awaiting_flash_photo, turn_gen, turn_audio_pkts
        current_user_parts: list[str] = []
        current_reply_parts: list[str] = []
        voice_turns_on_pipe = 0
        voice_anchor_refresh_due = False
        awaiting_tool_followup = False
        tool_followup_got_audio = False
        turn_finalized = False
        while not esp_closed.is_set():
            ws = session["ws"]
            if ws is None:
                ok = await reconnect_upstream("no active upstream")
                if not ok:
                    break
                voice_turns_on_pipe = 0
                voice_anchor_refresh_due = False
                awaiting_tool_followup = False
                tool_followup_got_audio = False
                turn_finalized = False
                continue
            try:
                async for raw_msg in ws:
                    if esp_closed.is_set():
                        break
                    if isinstance(raw_msg, bytes):
                        raw_msg = raw_msg.decode("utf-8", errors="ignore")
                    packet = json.loads(raw_msg)

                    # จัดการ 17 SuperBrain Function Calls แบบเรียลไทม์ + เล่นเสียงคั่นทันที ("กำลังค้นหาข้อมูลให้สักครู่นะคะ")!
                    if "toolCall" in packet:
                        calls = packet["toolCall"].get("functionCalls", [])
                        if calls:
                            awaiting_tool_followup = True
                            tool_followup_got_audio = False
                            turn_finalized = False
                            # ตรวจว่ามีเครื่องมือที่ใช้เวลาค้นหาเน็ตหรือไม่ -> ถ้ามีให้ส่งเสียงพูดคั่นลงแว่นทันที 0ms (ไม่ปล่อยเงียบ!)
                            cue_to_play = None
                            for fc in calls:
                                fn = fc.get("name", "")
                                if fn == "send_sos_alert":
                                    cue_to_play = "sos"
                                    break
                                if fn == "take_flash_photo":
                                    # ส่งคำสั่งเปิดแฟลช (0x13) นำหน้าเสียงคั่นที่ 0ms เพื่อให้แว่นยิงแฟลชคู่ขนานกับเสียงพูดทันที!
                                    awaiting_flash_photo = True
                                    flash_photo_event.clear()
                                    enqueue_outbound(bytes([MSG_AI_CAPTURE_FLASH]), turn_gen, critical=True)
                                    cue_to_play = "flash"
                                    break
                                if fn == "send_message_to_caregiver" and cue_to_play is None:
                                    cue_to_play = "msg"
                                elif fn == "check_medication_safety" and cue_to_play is None:
                                    cue_to_play = "med"
                                elif fn == "get_thai_weather" and cue_to_play is None:
                                    cue_to_play = "weather"
                                elif fn in ("search_web_and_news", "convert_currency") and cue_to_play is None:
                                    cue_to_play = "search"

                            if cue_to_play and not drop_current_turn_audio:
                                cur_gen = turn_gen
                                cue_pcm = get_cached_cue_pcm(cue_to_play, session["voice"])
                                if cue_pcm:
                                    cue_pcm = stretch_pcm16_oneshot(cue_pcm, session["speed"])
                                    if not ai_is_speaking:
                                        ai_is_speaking = True
                                        turn_audio_pkts = 0
                                        downsampler.reset()
                                        stretcher.reset()
                                        adpcm_step_state[0] = 0
                                        enqueue_outbound(bytes([MSG_AI_SPEAK_START]), cur_gen, critical=True)
                                    for off in range(0, len(cue_pcm), out_pcm_chunk_bytes):
                                        if drop_current_turn_audio or cur_gen != turn_gen:
                                            break
                                        enqueue_outbound(pack_audio_frame(cue_pcm[off : off + out_pcm_chunk_bytes]), cur_gen)

                            responses = []
                            flash_captured = False
                            for fc in calls:
                                fn_name = fc.get("name", "")
                                fc_id = fc.get("id", "")
                                fc_args = fc.get("args") or {}
                                runtime_state["tool_calls_handled"] += 1
                                result = await execute_tool_call(fn_name, fc_args)
                                if isinstance(result, dict):
                                    if fn_name == "take_flash_photo" and result.get("flash_captured"):
                                        flash_captured = True
                                    result["reply_language"] = (
                                        "ตอบผลลัพธ์นี้ให้ผู้ใช้งานเป็นภาษาไทย 100% เท่านั้น ห้ามตอบเป็นภาษาอังกฤษเด็ดขาด "
                                        "เข้าประเด็นคำตอบสำคัญขึ้นประโยคแรกทันทีโดยไม่ต้องพูดซ้ำว่ากำลังค้นหาข้อมูล "
                                        "จากนั้นเล่าขยายเสริมความน่ารัก สดใส คารมดี ขี้เล่น ให้จุใจ 3-5 ประโยค (ยกเว้นกรณีเตือนแพ้ยา/SOS ให้จริงจังชัดเจน)"
                                    )
                                logger.info("🛠️ ToolCall %s(%s) -> %s", fn_name, str(fc_args)[:80], str(result.get("summary_thai", ""))[:100])
                                responses.append({"id": fc_id, "name": fn_name, "response": result})
                            await send_gemini_json({"toolResponse": {"functionResponses": responses}}, wait_ready=True)
                            # V4.5.6: ส่งภาพแฟลชใหม่หลัง toolResponse ใน clientContent แบบ Atomic เพื่อให้ gemini-3.8-live เห็นภาพแฟลชใหม่ 100%!
                            if flash_captured and latest_jpeg_b64:
                                await send_gemini_json(
                                    {
                                        "clientContent": {
                                            "turns": [{
                                                "role": "user",
                                                "parts": [
                                                    {"inlineData": {"mimeType": "image/jpeg", "data": latest_jpeg_b64}},
                                                    {"text": "นี่คือภาพแฟลชใหม่ล่าสุด อธิบายสิ่งที่เห็นในภาพใหม่นี้อย่างละเอียด สดใส คารมดี ขี้เล่น น่ารัก 4-6 ประโยคเป็นภาษาไทยทันที"},
                                                ],
                                            }],
                                            "turnComplete": True,
                                        }
                                    },
                                    wait_ready=True,
                                )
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
                        so_far_u = "".join(current_user_parts).strip()
                        if (
                            not drop_current_turn_audio
                            and not session.get("is_system_turn")
                            and _is_instant_ghost_transcript(so_far_u)
                        ):
                            drop_current_turn_audio = True
                            pcm_tx_accum.clear()
                            runtime_state["noise_turns_dropped"] += 1
                            if ai_is_speaking:
                                turn_gen += 1
                                drain_outbound_queue()
                                ai_is_speaking = False
                                enqueue_outbound(bytes([MSG_AI_SPEAK_END]), turn_gen, critical=True)
                            logger.info("🔇 ตัดคำตอบหลอนจากเสียงรบกวน (%s) ออกเงียบๆ!", so_far_u)

                    out_tr = server_content.get("outputTranscription")
                    if out_tr and out_tr.get("text"):
                        current_reply_parts.append(out_tr["text"])
                        so_far_r = "".join(current_reply_parts)
                        so_far_u = "".join(current_user_parts).strip()
                        if not drop_current_turn_audio and _is_english_refusal(so_far_r):
                            # V4.5.9: ดักประโยคปฏิเสธภาษาอังกฤษทันที และแทนด้วยเสียงไทยอบอุ่นของน้องซี!
                            drop_current_turn_audio = True
                            pcm_tx_accum.clear()
                            turn_gen += 1
                            drain_outbound_queue()
                            ai_is_speaking = False
                            rec_pcm = get_cached_cue_pcm("refusal_recover", session["voice"])
                            if rec_pcm:
                                rec_pcm = stretch_pcm16_oneshot(rec_pcm, session["speed"])
                                adpcm_step_state[0] = 0
                                enqueue_outbound(bytes([MSG_AI_SPEAK_START]), -1, critical=True)
                                for off in range(0, len(rec_pcm), out_pcm_chunk_bytes):
                                    enqueue_outbound(pack_audio_frame(rec_pcm[off : off + out_pcm_chunk_bytes]), -1)
                                enqueue_outbound(bytes([MSG_AI_SPEAK_END]), -1, critical=True)
                            else:
                                enqueue_outbound(bytes([MSG_AI_SPEAK_END]), turn_gen, critical=True)
                            logger.warning("🛡️ ดักประโยคปฏิเสธภาษาอังกฤษ (%s) -> แทนด้วยเสียงไทยน้องซีทันที!", so_far_r[:90])
                        elif (
                            not drop_current_turn_audio
                            and not session.get("is_system_turn")
                            and so_far_u
                            and not _has_thai_char(so_far_u)
                            and "ฟังไม่ค่อยชัด" in so_far_r
                        ):
                            drop_current_turn_audio = True
                            pcm_tx_accum.clear()
                            runtime_state["noise_turns_dropped"] += 1
                            if ai_is_speaking:
                                turn_gen += 1
                                drain_outbound_queue()
                                ai_is_speaking = False
                                enqueue_outbound(bytes([MSG_AI_SPEAK_END]), turn_gen, critical=True)
                            logger.info("🔇 ปิดเสียงตอบ 'ฟังไม่ค่อยชัด' จากเสียงรบกวน (%s)!", so_far_u)

                    model_turn = server_content.get("modelTurn")
                    if model_turn and not drop_current_turn_audio:
                        cur_gen = turn_gen
                        for part in model_turn.get("parts", []):
                            inline_data = part.get("inlineData")
                            if not inline_data:
                                continue
                            mime = inline_data.get("mimeType", "")
                            if mime.startswith("audio/pcm"):
                                turn_finalized = False
                                if awaiting_tool_followup:
                                    tool_followup_got_audio = True
                                if not ai_is_speaking:
                                    ai_is_speaking = True
                                    turn_audio_pkts = 0
                                    downsampler.reset()
                                    stretcher.reset()
                                    pcm_tx_accum.clear()
                                    adpcm_step_state[0] = 0
                                    enqueue_outbound(bytes([MSG_AI_SPEAK_START]), cur_gen, critical=True)

                                raw_pcm = base64.b64decode(inline_data["data"])
                                if "rate=16000" in mime.replace(" ", "").lower():
                                    pcm16k = raw_pcm
                                else:
                                    pcm16k = downsampler.process(raw_pcm)
                                if pcm16k:
                                    pcm16k = stretcher.process(pcm16k)
                                if pcm16k:
                                    pcm_tx_accum.extend(pcm16k)
                                    while True:
                                        need_b = ADPCM_FIRST_CHUNK_BYTES if (use_adpcm and turn_audio_pkts < 4) else out_pcm_chunk_bytes
                                        if len(pcm_tx_accum) < need_b:
                                            break
                                        if drop_current_turn_audio or cur_gen != turn_gen:
                                            pcm_tx_accum.clear()
                                            break
                                        chunk = bytes(pcm_tx_accum[:need_b])
                                        del pcm_tx_accum[:need_b]
                                        enqueue_outbound(pack_audio_frame(chunk), cur_gen)
                                        turn_audio_pkts += 1

                    is_gen_done = bool(server_content.get("generationComplete"))
                    is_turn_done = bool(server_content.get("turnComplete") or server_content.get("interrupted"))

                    if is_gen_done or is_turn_done:
                        # V4.5.6: gemini-3.8-live ส่ง dummy generationComplete/turnComplete ว่างเปล่า 1ms หลัง toolCall เสมอ -> ข้ามไปรอคำตอบจริงหลัง toolResponse!
                        if awaiting_tool_followup and not tool_followup_got_audio and not current_reply_parts:
                            continue
                        # หากปิดจบรอบไปตั้งแต่ generationComplete แล้ว เมื่อ turnComplete ตามมาทีหลัง 2-4 วิ ให้ข้ามไม่นับซ้ำ!
                        if is_turn_done and turn_finalized and not ai_is_speaking and not current_reply_parts:
                            turn_finalized = False
                            continue
                        # หากเป็น generationComplete ที่ยังไม่มีเสียง/ข้อความเลย ให้รอ turnComplete
                        if is_gen_done and not is_turn_done and not ai_is_speaking and not current_reply_parts:
                            continue

                        user_text = "".join(current_user_parts).strip()
                        reply_text = "".join(current_reply_parts).strip()
                        current_user_parts.clear()
                        current_reply_parts.clear()
                        awaiting_tool_followup = False
                        tool_followup_got_audio = False

                        if user_text:
                            runtime_state["last_user_transcript"] = user_text
                            if runtime_state["recent_mic_turns"] and "transcript" not in runtime_state["recent_mic_turns"][0]:
                                runtime_state["recent_mic_turns"][0]["transcript"] = user_text[:120]
                            logger.info("ผู้ใช้พูดว่า: %s", user_text)
                        if reply_text and not drop_current_turn_audio:
                            runtime_state["last_ai_reply"] = reply_text
                            logger.info("SeeSpeak ตอบแล้ว: %s", reply_text)
                            label_u = user_text or session.get("pending_chat_label") or "(คำสั่งปุ่มกด / การแจ้งเตือน)"
                            session["pending_chat_label"] = ""
                            session["is_system_turn"] = False
                            hist_entry = f"ผู้ใช้: {label_u} -> ซีสปีค: {reply_text}"
                            recent_history.append(hist_entry[:260])
                            if len(recent_history) > 6:
                                del recent_history[:-6]
                            dashboard_state["chat_log"].insert(
                                0,
                                {
                                    "time": format_thai_datetime()["time_24h"],
                                    "user": label_u,
                                    "ai": reply_text,
                                },
                            )
                            del dashboard_state["chat_log"][20:]

                        if ai_is_speaking or reply_text or user_text:
                            runtime_state["turns_completed"] += 1
                            if user_text or reply_text:
                                voice_turns_on_pipe += 1
                                if voice_turns_on_pipe >= MAX_VOICE_TURNS_BEFORE_ANCHOR_REFRESH:
                                    voice_anchor_refresh_due = True
                        was_dropped = drop_current_turn_audio
                        if ai_is_speaking and not was_dropped:
                            flush_pcm_accum(turn_gen)
                        else:
                            pcm_tx_accum.clear()
                        drop_current_turn_audio = False
                        pending_system_reply_until = 0.0
                        session["is_system_turn"] = False
                        downsampler.reset()
                        stretcher.reset()
                        if ai_is_speaking and not was_dropped:
                            ai_is_speaking = False
                            enqueue_outbound(bytes([MSG_AI_SPEAK_END]), turn_gen, critical=True)
                        else:
                            ai_is_speaking = False
                        turn_finalized = is_gen_done and not is_turn_done

                        if (session["go_away_pending"] or voice_anchor_refresh_due) and not user_activity_open:
                            break

                if not esp_closed.is_set():
                    if ai_is_speaking:
                        flush_pcm_accum(turn_gen)
                        ai_is_speaking = False
                        enqueue_outbound(bytes([MSG_AI_SPEAK_END]), turn_gen, critical=True)
                    else:
                        pcm_tx_accum.clear()
                    if voice_anchor_refresh_due:
                        reason = f"proactive voice-anchor refresh after {voice_turns_on_pipe} voice turns"
                    elif session["go_away_pending"]:
                        reason = "proactive goAway refresh"
                    else:
                        reason = "upstream closed cleanly"
                    voice_turns_on_pipe = 0
                    voice_anchor_refresh_due = False
                    awaiting_tool_followup = False
                    tool_followup_got_audio = False
                    turn_finalized = False
                    ok = await reconnect_upstream(reason)
                    if not ok:
                        break
            except Exception as exc:
                if esp_closed.is_set():
                    break
                runtime_state["last_error"] = f"gemini_auto_resume: {exc}"
                pcm_tx_accum.clear()
                if ai_is_speaking:
                    ai_is_speaking = False
                    enqueue_outbound(bytes([MSG_AI_SPEAK_END]), turn_gen, critical=True)
                voice_turns_on_pipe = 0
                voice_anchor_refresh_due = False
                awaiting_tool_followup = False
                tool_followup_got_audio = False
                turn_finalized = False
                ok = await reconnect_upstream(str(exc))
                if not ok:
                    break

    async def queue_to_esp():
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
                if op in (MSG_AI_CAPTURE_FLASH, MSG_AI_SEND_NTFY, MSG_AI_VIBRATE_ALERT, MSG_AI_SET_SPEED):
                    await asyncio.wait_for(esp_ws.send_bytes(frame), timeout=ESP_SEND_TIMEOUT_SEC)
                    continue
                if op == MSG_AI_SPEAK_START:
                    if gen != -1 and gen != turn_gen:
                        continue
                    turn_chunks = 0
                    await asyncio.wait_for(esp_ws.send_bytes(frame), timeout=ESP_SEND_TIMEOUT_SEC)
                elif op == MSG_AI_SPEAK_END:
                    turn_chunks = 0
                    await asyncio.wait_for(esp_ws.send_bytes(frame), timeout=ESP_SEND_TIMEOUT_SEC)
                elif op in (MSG_AI_AUDIO_PCM, MSG_AI_AUDIO_ADPCM):
                    if gen != -1 and (drop_current_turn_audio or gen != turn_gen):
                        continue
                    await asyncio.wait_for(esp_ws.send_bytes(frame), timeout=ESP_SEND_TIMEOUT_SEC)
                    runtime_state["audio_chunks_sent_to_esp"] += 1
                    turn_chunks += 1
                    if op == MSG_AI_AUDIO_ADPCM:
                        if turn_chunks > ADPCM_BURST_ZERO_DELAY:
                            await asyncio.sleep(0.008)
                    elif turn_chunks > BURST_CHUNKS_ZERO_DELAY:
                        pace_s = min(STEADY_PACING_MAX_SEC, max(0.0, (len(frame) - 1) / STEADY_PACING_BYTES_PER_SEC))
                        if pace_s >= 0.004:
                            await asyncio.sleep(pace_s)
        except Exception as exc:
            logger.warning("queue_to_esp หยุดทำงาน: %s", exc)
        finally:
            esp_closed.set()

    async def deliver_caregiver_msg(sender: str, message: str) -> None:
        nonlocal drop_current_turn_audio, pending_system_reply_until
        async with caregiver_deliver_lock:
            if esp_closed.is_set():
                return
            # รอจังหวะเงียบสูงสุด 12 วิ เพื่อไม่ให้แทรกกลางคำพูดของผู้ใช้หรือ AI
            wait_end = time.time() + 12.0
            while not esp_closed.is_set() and (ai_is_speaking or user_activity_open) and time.time() < wait_end:
                await asyncio.sleep(0.35)
            if esp_closed.is_set():
                return
            p = "ครับ" if (session["voice"] in MALE_VOICES) else "ค่ะ"
            pe = "ครับ" if (session["voice"] in MALE_VOICES) else "คะ"
            s_clean = (sender or "").strip()
            if not s_clean:
                who = "ผู้ดูแล"
            elif s_clean.startswith(("คุณ", "พี่", "แม่", "พ่อ", "น้อง", "หมอ", "ครู")):
                who = s_clean
            else:
                who = f"คุณ{s_clean}"
            speak_txt = f"มีข้อความเสียงจาก{who}ฝากมาบอกนะ{pe} บอกว่า {message} {p}"
            prompt = (
                "อ่านออกเสียงข้อความในเครื่องหมายคำพูดด้านล่างนี้ตรงตัวด้วยน้ำเสียงอบอุ่น ชัดเจน เป็นภาษาไทยเท่านั้น "
                f"ห้ามพูดเพิ่ม ห้ามแปลเป็นภาษาอื่น และห้ามตัดทอนข้อความ:\n\"{speak_txt}\""
            )
            drop_current_turn_audio = False
            pending_system_reply_until = time.time() + 6.0
            session["pending_chat_label"] = f"📢 ข้อความเสียงจาก{who}: {message}"
            session["is_system_turn"] = True
            # สั่นเตือนนุ่มนวล 2 จังหวะ (0x15, pattern=2) แล้วส่งเสียงพูดเข้าหูแว่นทันที!
            enqueue_outbound(bytes([MSG_AI_VIBRATE_ALERT, 2]), turn_gen, critical=True)
            logger.info("📢 พูดข้อความจากญาติ (%s) เข้าหูแว่น SeeSpeak: %s", who, message)
            await send_gemini_json(
                {
                    "clientContent": {
                        "turns": [{"role": "user", "parts": [{"text": prompt}]}],
                        "turnComplete": True,
                    }
                },
                wait_ready=True,
            )
            await asyncio.sleep(1.2)

    async def _flush_pending_caregiver_msgs() -> None:
        await asyncio.sleep(6.0)
        while dashboard_state["pending_caregiver_messages"] and not esp_closed.is_set():
            item = dashboard_state["pending_caregiver_messages"].pop(0)
            item["delivered"] = True
            await deliver_caregiver_msg(item.get("sender", "ผู้ดูแล"), item.get("message", ""))
            await asyncio.sleep(4.0)

    session_entry = {"deliver_caregiver_msg": deliver_caregiver_msg, "set_speed_live": set_speed_live, "session": session}
    active_sessions.append(session_entry)
    flush_task = asyncio.create_task(_flush_pending_caregiver_msgs())

    tasks = {
        asyncio.create_task(esp_to_gemini()),
        asyncio.create_task(gemini_to_queue()),
        asyncio.create_task(queue_to_esp()),
    }
    try:
        done, pending = await asyncio.wait(tasks, return_when=asyncio.FIRST_COMPLETED)
        esp_closed.set()
        for t in pending:
            t.cancel()
    finally:
        esp_closed.set()
        flush_task.cancel()
        if session_entry in active_sessions:
            active_sessions.remove(session_entry)
        for tid, info in list(session_timers.items()):
            info["task"].cancel()
            dashboard_state["active_timers"].pop(tid, None)
        session_timers.clear()
        if session["ws"] is not None:
            try:
                await session["ws"].close()
            except Exception:
                pass
        try:
            await esp_ws.close()
        except Exception:
            pass
    logger.info("จบเซสชันคุยสด SeeSpeak V4.4 เรียบร้อย")
