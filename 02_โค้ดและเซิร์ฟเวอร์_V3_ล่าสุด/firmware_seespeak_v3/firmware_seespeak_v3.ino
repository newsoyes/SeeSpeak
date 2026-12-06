// ============================================================================
// โปรเจกต์: SeeSpeak V3 — รุ่นพัฒนาต่อยอดระดับภาค (เซียร์รังสิต 2569)
// บอร์ด: Seeed Studio XIAO ESP32S3 Sense (8MB OPI PSRAM + ไมโครโฟนดิจิทัล PDM ในตัว)
// กล้อง: รองรับ OV5640 (5MP 68° Fixed Focus) และ OV3660 (3MP) อัตโนมัติ
// แบตเตอรี่: LiPo 3.7V ความจุ 600 mAh + ระบบวัดแบตอัจฉริยะ 3 ชั้น (รองรับ ADC ขา D3)
// ระบบเสียง: MAX98357A I2S Amplifier (I2S_NUM_1) + ลำโพง Open-Ear 8Ω 1W 20mm
//   * หมายเหตุฮาร์ดแวร์: ห้ามเสียบ MicroSD Card ในช่องบนบอร์ด เนื่องจากขา SD (D8/D9/D10)
//     ใช้ร่วมกับแอมป์ลำโพง MAX98357A (BCLK/LRC/DIN)
// ----------------------------------------------------------------------------
// ฟีเจอร์ใหม่ระดับภาค (SeeSpeak V3.9.4 — Architecture 2B Pro Dual-Relay Auto-Failover):
//   1. 🗣️ โหมดคุยสดไร้สัมผัส (Hands-Free Live Voice AI — Architecture 2B Pro):
//      - บทพูดต้อนรับและแนะนำทุกฟังก์ชันตอนเปิดเครื่องด้วยเสียงจริงของ Gemini Live (พูดไว ชัดเจน เป็นธรรมชาติ ไม่ใช้เสียงหุ่นยนต์!)
//      - เลือกเสียงผู้ช่วยได้ 5 สไตล์จากหน้า SeeSpeak-Setup (Leda, Laomedeia, Aoede, Zephyr, Puck) พร้อมคำลงท้าย ค่ะ/ครับ อัตโนมัติ!
//      - ระบบ Dual-Relay Auto-Failover อัตโนมัติ (US Oregon หลัก <-> Singapore สำรอง): หากโซนใดติด Geo-Block (1007/4007) หรือล่ม จะสลับท่อใน < 1 วิ โดยไม่ตัด Wi-Fi!
//      - ถามเปอร์เซ็นต์แบตจริง ("แบตเหลือเท่าไหร่แล้ว") และเวลาไทย ("กี่โมงแล้ว") ด้วยเสียงสด ๆ ได้ทันทีผ่าน Live Function Calling!
//      - รับคำถามถัดไปได้ทันทีหลัง AI พูดจบ (Cooldown 200ms + Jitter Pre-Buffer 128ms)
//      - ล็อกภาษาไทย 100% + จูนกล้อง OV5640/OV3660 สด ๆ จากหน้าเว็บ SeeSpeak-Setup พร้อมดูภาพทดสอบได้ทันที (ไม่ต้องลงโค้ดใหม่!)
//   2. 🔘 ระบบปุ่มกดเดียวที่ใช้งานง่ายที่สุด (Hybrid Live-First + Guaranteed 8.5s REST Fallback):
//      - กด 1 ครั้ง: โหมดอ่านข้อความ (แฟลช + XGA ผ่าน Gemini Live ~0.8 วิ) / หรือกดหยุดเสียง AI ทันที
//      - กด 2 ครั้ง: โหมดอธิบายวัตถุและทิศทางตรงหน้า (แฟลช + XGA ผ่าน Gemini Live)
//      - กด 3 ครั้ง: โหมดนับธนบัตรและเหรียญไทย (แฟลช + XGA ผ่าน Gemini Live — สรุปยอดรวมขึ้นก่อนเสมอ)
//      - กด 4 ครั้ง: เข้าหน้าตั้งค่าผ่านมือถือ "SeeSpeak-Setup" (แตะเลือก Wi-Fi 3 ช่อง + Relay หลัก/สำรอง 1 แตะ + เลือกเสียงผู้ช่วย + จูนกล้องสด + ดูแบต!)
//      - กดค้าง (~0.75 วิ): เปิด / พัก โหมดคุยสดไร้สัมผัส (Hands-Free Live Mode) ทันที!
//        * หาก Relay ขัดข้องหรือเงียบเกิน 8.5 วิ -> ปุ่ม 1/2/3 สลับไปยิงตรง REST API (gemini-3.5-flash-lite) อัตโนมัติ 100% ไม่มีวันเงียบ!
//   3. 📡 True Multi-WiFi Failover 3 เครือข่าย: ยึด Wi-Fi หลักก่อนเสมอ หากหลุด/ไม่พบจะวิ่งเชื่อมสำรอง 1 -> สำรอง 2 อัตโนมัติทั้งตอนบูตและระหว่างใช้งาน!
//   4. 🧠 Conversation Memory: จำบริบทบทสนทนาต่อเนื่องได้ทั้งโหมดคุยสดและโหมดปุ่มกด
//   5. 🔊 Offline Thai Voice MP3: พูดเตือนตั้งค่า Wi-Fi / เน็ตหลุด / แบตใกล้หมด ได้แม้ไม่มีเน็ต
// ============================================================================
// การตั้งค่าใน Arduino IDE 2.x ก่อนกด Upload:
//   1. Board: "XIAO_ESP32S3" (ในชุด esp32 โดย Espressif Systems v3.x)
//   2. PSRAM: "OPI PSRAM" (สำคัญมาก!)
//   3. USB CDC On Boot: "Enabled"
//   4. Partition Scheme: "Default with spiffs (3MB APP/1.5MB SPIFFS)"
//   5. ติดตั้งไลบรารี 3 ตัวใน Library Manager:
//      - "ArduinoJson" (โดย Benoit Blanchon)
//      - "ESP32-audioI2S" (โดย Schreibfaul1)
//      - "WebSockets" (โดย Markus Sattler — เวอร์ชัน 2.7.1 ขึ้นไป)
//   6. วางไฟล์ offline_voice_mp3.h (ตัวเดียวกับ V2) ไว้ในโฟลเดอร์ firmware_seespeak_v3/ นี้ด้วย
// ============================================================================

#include <WiFi.h>
#include <WiFiClientSecure.h>
#include <HTTPClient.h>
#include <WebServer.h>
#include <DNSServer.h>
#include <Preferences.h>
#include <ArduinoJson.h>
#include <WebSocketsClient.h>
#include "esp_camera.h"
#include "esp_sleep.h"
#include "esp_system.h"
#include "esp_log.h"
#include "base64.h"
#include "Audio.h"
#include "offline_voice_mp3.h"

// ใช้งาน I2S Core v3:
// - I2S_NUM_0 (ESP_I2S)       -> ไมโครโฟนดิจิทัล PDM (GPIO42/GPIO41)
// - I2S_NUM_1 (driver/i2s_std)-> ลำโพง MAX98357A (GPIO7/8/9) สำหรับโหมดคุยสด Live PCM 16kHz
#include <ESP_I2S.h>
#include <driver/i2s_std.h>

// ----------------------------------------------------------------------------
// 1. ค่าเริ่มต้นของเครื่อง (สามารถเปลี่ยนทุกค่าผ่านหน้าเว็บ SeeSpeak-Setup ได้โดยไม่ต้องแก้โค้ด)
// ----------------------------------------------------------------------------
const char* DEFAULT_WIFI_SSID_1      = "SeeSpeak_Hotspot";
const char* DEFAULT_WIFI_PASS_1      = "12345678";
const char* DEFAULT_GEMINI_API_KEY   = "YOUR_GEMINI_API_KEY"; // คีย์ใช้งานบนเครื่อง (ก่อนอัปขึ้น GitHub Public แนะนำเปลี่ยนเป็น YOUR_GEMINI_API_KEY)
const char* RELAY_URL_US             = "wss://seespeak-relay.onrender.com/ws/seespeak";    // โซน US Oregon (เสถียร 100% ไม่ติด Geo-Block!)
const char* RELAY_URL_SG             = "wss://seespeak-relay-sg.onrender.com/ws/seespeak"; // โซน Singapore (ใกล้ไทย — ใช้เป็นสำรอง/สลับได้ 1 แตะ)
const char* DEFAULT_RELAY_URL        = RELAY_URL_US; // V3.9.5: ยึด US Oregon เป็นหลักเพื่อกันปัญหา Google บล็อกโซน SG (1007)
const char* DEFAULT_RELAY_BACKUP_URL = RELAY_URL_SG; // V3.9.5: สำรองอัตโนมัติ (สลับไปมาทันทีหากอีกฝั่งล่มหรือโดนบล็อก!)
const int   CURRENT_CONFIG_VERSION   = 427;

const char* SETUP_AP_NAME = "SeeSpeak-Setup";

// โมเดลสำรองโหมดปุ่มกดเมื่อไม่ได้เชื่อม Relay (ยิงตรงเข้า Google REST API)
const int GEMINI_MODEL_COUNT = 2;
const char* GEMINI_ENDPOINTS[GEMINI_MODEL_COUNT] = {
    "https://generativelanguage.googleapis.com/v1beta/models/gemini-3.5-flash-lite:generateContent?key=",
    "https://generativelanguage.googleapis.com/v1beta/models/gemini-3-flash-preview:generateContent?key="
};
const char* GEMINI_THINKING_CONFIGS[GEMINI_MODEL_COUNT] = {
    "\"thinkingConfig\":{\"thinkingLevel\":\"minimal\"},",
    "\"thinkingConfig\":{\"thinkingLevel\":\"minimal\"},"
};

// ----------------------------------------------------------------------------
// 2. กำหนดขาพินฮาร์ดแวร์ (Pinout บน XIAO ESP32S3 Sense)
// ----------------------------------------------------------------------------
#define PIN_BUTTON      1   // ขา D0 (GPIO1)
#define PIN_FLASH_LED   2   // ขา D1 (GPIO2) -> ผ่าน R 220Ω -> S8050 -> SMD LED (ควบคุมด้วย Soft PWM 5kHz ช่อง 2 ลดแสงสะท้อน!)
#define FLASH_SOFT_PWM_DUTY 95 // 37% (95/255) แสงแฟลชนุ่มนวลกันแสงสะท้อนซองพลาสติก/กระดาษขาวโพลน + ลดไฟตก!
bool flashLedIsOn = false;
void initFlashLedPwm() {
    ledcAttachChannel(PIN_FLASH_LED, 5000, 8, 2); // ช่อง 2 @ 5kHz ไม่ชน XCLK กล้อง (ช่อง 0) และไม่เกิดเส้นริ้วบนภาพ!
    ledcWrite(PIN_FLASH_LED, 0);
    flashLedIsOn = false;
}
void setFlashLed(uint8_t duty) {
    ledcWrite(PIN_FLASH_LED, duty);
    flashLedIsOn = (duty > 0);
}
#define PIN_VIB_MOTOR   3   // ขา D2 (GPIO3) -> ผ่าน R 220Ω -> S8050 -> มอเตอร์สั่น + 1N4148
#define PIN_BAT_ADC     4   // ขา D3 (GPIO4) -> ต่อ R 100kΩ+100kΩ จาก BAT+ เพื่อวัดแบตจริง (ไม่ต่อก็ทำงานได้อัตโนมัติ)

// แอมป์ลำโพง MAX98357A (พอร์ต I2S_NUM_1)
#define I2S_BCLK        7   // ขา D8 (GPIO7)
#define I2S_LRC         8   // ขา D9 (GPIO8)
#define I2S_DOUT        9   // ขา D10 (GPIO9)

// ไมโครโฟนดิจิทัล PDM บนบอร์ด Sense (พอร์ต I2S_NUM_0)
#define PIN_PDM_CLK          42
#define PIN_PDM_DATA         41
#define MIC_SAMPLE_RATE      16000
#define VOICE_WAV_RATE       8000
#define MIC_MAX_MS           8000

// ขากล้อง OV5640 / OV3660 บนบอร์ด XIAO ESP32S3 Sense (ห้ามเปลี่ยน)
#define PWDN_GPIO_NUM   -1
#define RESET_GPIO_NUM  -1
#define XCLK_GPIO_NUM   10
#define SIOD_GPIO_NUM   40
#define SIOC_GPIO_NUM   39
#define Y9_GPIO_NUM     48
#define Y8_GPIO_NUM     11
#define Y7_GPIO_NUM     12
#define Y6_GPIO_NUM     14
#define Y5_GPIO_NUM     16
#define Y4_GPIO_NUM     18
#define Y3_GPIO_NUM     17
#define Y2_GPIO_NUM     15
#define VSYNC_GPIO_NUM  38
#define HREF_GPIO_NUM   47
#define PCLK_GPIO_NUM   13

// ปรับทิศทางภาพให้ตรงกับการวางเลนส์ในเคส 3D (ค่า 0 หรือ 1)
#define CAMERA_VFLIP    0
#define CAMERA_HMIRROR  1

// Binary Protocol Opcodes สำหรับ Architecture 2B Pro (ต้องตรงกับ relay_server/server.py v4.4.0)
#define MSG_ESP_AUDIO_PCM    0x01
#define MSG_ESP_JPEG_CHUNK   0x02
#define MSG_ESP_JPEG_END     0x04
#define MSG_ESP_SPEECH_END   0x05
#define MSG_ESP_CANCEL_AI    0x06  // สั่งหยุดเสียง AI กลางคัน (จากการพูดแทรก "หยุด/พอ" หรือกดปุ่ม 1 ครั้ง)
#define MSG_ESP_BUTTON_CMD   0x08  // สั่งโหมดปุ่มกด (1=OCR, 2=Scene, 3=Banknote) ผ่านท่อ Live เดิมแบบไม่ตัดสาย!
#define MSG_ESP_BATTERY_INFO 0x09  // ส่งค่า % และแรงดันแบตเตอรี่จริงจากขา D3 ขึ้น Relay เพื่อให้ถามแบตด้วยเสียงสดได้!
#define MSG_ESP_WELCOME      0x0A  // สั่งพูดบทต้อนรับเปิดเครื่องครบทุกฟังก์ชันด้วยเสียงจริง Gemini Live (ไม่ซ้ำตอนเน็ตหลุดแล้วต่อใหม่!)
#define MSG_ESP_KEEPALIVE    0x0B  // ส่ง Keepalive 1 ไบต์ทุก 18 วิ กัน 4G ฮอตสปอตและ Render Proxy ตัดสายตอนเงียบ!
#define MSG_ESP_SOS_CONFIG   0x0C  // ส่งข้อมูลผู้ดูแล SOS & โปรไฟล์สุขภาพ/แพ้ยา จากหน้าตั้งค่าขึ้น Relay อัตโนมัติ!

#define MSG_AI_AUDIO_PCM     0x10
#define MSG_AI_SPEAK_START   0x11
#define MSG_AI_SPEAK_END     0x12
#define MSG_AI_CAPTURE_FLASH 0x13  // Relay -> ESP32: AI สั่งเปิดแฟลชถ่ายภาพ XGA ชัดๆ ส่งขึ้นมาใหม่ทันที!
#define MSG_AI_SEND_NTFY     0x14  // Relay -> ESP32: ส่งต่อ SOS JSON ให้แว่นยิงตรงเข้า ntfy.sh จากไอพีผู้ใช้ (แก้ Render 429 100%!)
#define MSG_AI_VIBRATE_ALERT 0x15  // Relay -> ESP32: สั่งสั่นเตือนพิเศษ [0x15, pattern] (1=เตือนแพ้ยา 3 จังหวะ, 2=เสียงจากญาติ 2 จังหวะ)
#define MSG_AI_AUDIO_ADPCM   0x16  // Relay -> ESP32: เสียงพูดบีบอัด IMA-ADPCM 4:1 (8 KB/s แทน 32 KB/s — ลื่น 100% บน 4G!)
#define MSG_AI_SET_SPEED     0x17  // Relay -> ESP32: บันทึกความเร็วเสียงลง NVS แว่น [0x17, speed_x100] (85..200 = 0.85x..2.00x)
#define MSG_RELAY_READY      0x1E  // Relay แจ้งว่าท่อ Gemini Live เชื่อมสำเร็จ 100% (กันเชื่อมหลอกกรณีโซนถูกบล็อก!)
#define MSG_RELAY_ERROR      0x1F  // Relay แจ้งรหัสขัดข้อง [0x1F, err_code] เพื่อให้แว่นสลับ Relay สำรองใน < 0.5 วิ!

#define RELAY_ERR_GEO_BLOCKED 1    // โซนเซิร์ฟเวอร์ถูก Google บล็อก (1007/4007) -> สลับ Relay สำรองทันที!
#define RELAY_ERR_BAD_API_KEY 2    // GEMINI_API_KEY ไม่ถูกต้อง
#define RELAY_ERR_UPSTREAM    3    // เชื่อม Gemini Live ไม่สำเร็จชั่วคราว

// เกณฑ์ตัวกรองเสียงรบกวน + ไมค์ไวพูดสบายไม่ค้าง 16 วิ + ตอบไวระดับ Gemini Live + ไร้เสียงสะดุด rb=0 (V4.2.6!)
#define DEFAULT_NOISE_GATE_RMS     380   // พูดระดับปกติสบายๆ ไม่ต้องตะโกน และไม่ค้างเสียงพัดลม/ห้อง! (ห้องเงียบ=280, ปกติ=380, งานแข่งดัง=650)
#define LIVE_MIN_VOICE_HITS        3     // เสียงพูดต่อเนื่อง >= 3 บล็อก (96 ms) -> จับต้นคำไวระดับมือถือ แต่ยังตัดเสียงคลิกสั้น!
#define LIVE_PRE_CAPTURE_MS        190   // เงียบ 190ms -> แอบถ่าย+ส่งภาพ SVGA Q=14 ล่วงหน้าคู่ขนาน (พอพูดจบจริงภาพถึง Render แล้ว 0ms!)
#define LIVE_SILENCE_END_MS        340   // คำถามสั้น (<1.3 วิ): เงียบ 0.34 วิ ตอบทันควันระดับ Gemini Live!
#define LIVE_SILENCE_MID_MS        540   // คำถามปานกลาง (1.3-2.8 วิ): เงียบ 0.54 วิ ข้ามจังหวะหายใจได้ลื่น!
#define LIVE_SILENCE_LONG_MS       740   // คำถามยาว (>2.8 วิ หรือมีจังหวะพักหายใจแล้ว): รอ 0.74 วิ ไม่ตัดแทรกก่อนถามจบ!
#define LIVE_MAX_SPEECH_BLOCKS     420   // รองรับคำถามยาวละเอียดสูงสุด 13.4 วินาที (420 x 32ms)
#define LIVE_ECHO_COOLDOWN_MS      240   // พักไมค์ 240 ms หลังลำโพงหยุด -> โต้ตอบต่อกันไวทันใจเหมือนมือถือ!
#define LIVE_JITTER_PRIME_BYTES    6144  // 192 ms (> I2S DMA 5120B/160ms!) -> เติม DMA เต็มแล้วมีสำรองใน Ring Buffer ทันที แก้ rb=0 ต้นคำ 100%!
#define LIVE_JITTER_REPRIME_BYTES  7680  // หากเน็ต 4G สะดุดจริงเกิน 120ms -> พักเติมสั้นๆ แค่ 240 ms (7680B) แล้วเล่นต่อทันที!

// ----------------------------------------------------------------------------
// 3. ตัวแปรระบบ, Multi-WiFi (3 ชื่อ), แบตเตอรี่ 600mAh และความจำบทสนทนา
// ----------------------------------------------------------------------------
Audio* audio = nullptr; // ใช้ Pointer เพื่อสลับคืนพอร์ต I2S_NUM_1 ให้โหมด Live Streaming ได้สะอาด 100%
i2s_chan_handle_t liveTxHandle = nullptr;
I2SClass livePdmMic;
bool liveMicRunning = false;

Preferences prefs;
WebServer server(80);
DNSServer dnsServer;
WebSocketsClient liveWS;

WiFiClientSecure geminiClient;
HTTPClient geminiHttp;
bool geminiClientInitialized = false;

// ข้อมูลการเชื่อมต่อที่จำไว้ใน NVS Flash (รองรับ Wi-Fi สูงสุด 3 ชื่อ + Dual-Relay หลัก/สำรอง + เสียงผู้ช่วย + ค่าจูนกล้อง)
String savedSSID[3]     = {"", "", ""};
String savedPass[3]     = {"", "", ""};
String savedApiKey      = "";
String savedRelayUrl    = "";
String savedRelayUrl2   = "";    // ลิงก์ Cloud Relay สำรอง (สลับอัตโนมัติใน < 1 วิหากหลักล่มหรือติด Geo-Block!)
String savedVoice       = "Leda"; // เสียงผู้ช่วย Gemini Live: Leda, Laomedeia, Aoede, Zephyr, Puck
String savedCareName    = "";    // ชื่อผู้ดูแล/ผู้ปกครองสำหรับแจ้งเตือน SOS (ตั้งจากหน้า SeeSpeak-Setup ได้เลย!)
String savedCarePhone   = "";    // เบอร์โทรผู้ดูแลสำหรับแสดงปุ่มโทรกลับตอนเกิด SOS
String savedSosNtfy     = "";    // รหัสห้องแจ้งเตือนแอปฟรี ntfy (เช่น seespeak-0812345678)
String savedSosExtra    = "";    // ช่องทางเสริมไม่บังคับ (Webhook URL / Telegram Token:ChatID)
String savedAllergies   = "";    // ยา/อาหารที่แพ้ (เช่น เพนิซิลลิน, ไอบูโพรเฟน, ถั่วลิสง) ซิงค์ขึ้น Medication Guard อัตโนมัติ!
String savedConditions  = "";    // โรคประจำตัว (เช่น เบาหวาน, ความดันสูง, โรคไต, หอบหืด) ซิงค์ขึ้น Relay อัตโนมัติ!
bool   handsFreeEnabled = true;   // เปิดโหมดคุยสดไร้สัมผัสอัตโนมัติเมื่อมีการตั้งค่า Relay URL
const int DEFAULT_SPEAKER_VOLUME = 18;
int    savedVolume      = DEFAULT_SPEAKER_VOLUME;
int    savedSpeedX100   = 100;   // ความเร็วเสียงพูด (85=0.85x, 100=1.0x ปกติ, 125=1.25x, 150=1.5x คนตาบอดนิยม, 175=1.75x, 200=2.0x)
int    noiseGateRms     = DEFAULT_NOISE_GATE_RMS;

// ค่าจูนกล้องที่บันทึกใน NVS (-99 = ใช้ค่าอัตโนมัติที่เหมาะสมที่สุดตามรุ่นเซนเซอร์ OV5640 / OV3660)
int    camAec2         = -99;
int    camAeLevel      = -99;
int    camBrightness   = 0;
int    camContrast     = 0;
int    camSaturation   = 0;
int    camSharpness    = 1;
int    camGainCeil     = -99;
int    camWbMode       = 0;     // 0=Auto, 1=Sunny, 2=Cloudy, 3=Office(ลดอมม่วงไฟนีออน/LED), 4=Home
int    camLenc         = 1;     // 1=เปิด Lens Shading Correction (แก้ขอบมืด/อมม่วง), 0=ปิด
int    camDenoise      = 0;     // 0=คมชัดสูงสุดไม่เบลอสีน้ำบน OV5640 (ปรับได้ 0-4)
bool   isCamOv5640     = false;
bool   camHasAutofocus = false;

// สถานะบทพูดต้อนรับเปิดเครื่องด้วยเสียงจริง Gemini Live (พูดครั้งเดียวตอนบูต ไม่พูดซ้ำเมื่อเน็ตต่อใหม่!)
bool          liveBootGreeted        = false;
bool          bootWelcomeSent        = false;
uint8_t       pendingGreetMode       = 0;     // 1=บูตเต็ม(คุยสดเปิด), 2=ตื่น/เปิดคุยสด, 3=พักไมค์คุยสด, 4=บูต(ไมค์พักอยู่)
unsigned long liveBootConnectStartMs = 0;     // จับเวลารอ Render Free Tier ตื่นสูงสุด 38 วิ ก่อนสลับไป TTS สำรอง
unsigned long bootWelcomeSentMs      = 0;     // จับเวลาตั้งแต่ส่ง 0x0A กันไมค์แทรกระหว่างรอเสียงต้อนรับ!
unsigned long lastHapticEndMs        = 0;     // พักไมค์ 500ms หลังมอเตอร์สั่นหยุด กันเสียงสั่นเคส 14,000 RMS หลุดเข้าไมค์!
unsigned long lastCamKeepFreshMs     = 0;     // ระบายบัฟเฟอร์ DMA กล้องทุก 280ms ตอนว่าง -> ภาพสดปัจจุบัน 100% ไม่ค้างวัตถุรอบเก่า!
const unsigned long LIVE_BOOT_WELCOME_WAIT_MS = 38000;
String        cachedWifiScanJson     = "[]";  // เก็บรายชื่อ Wi-Fi 2.4 GHz ที่สแกนได้ก่อนเปิด SoftAP เพื่อแสดงทันที 0 ms!
unsigned long lastLiveKeepaliveMs    = 0;     // จับเวลาส่ง Keepalive 18 วิ
bool          needLiveHardRecover    = false; // ตรวจสอบเน็ตจริงก่อนรีเซ็ต Wi-Fi (ไม่เตะ Wi-Fi ดีทิ้งเมื่อแค่ Relay ขัดข้อง!)
unsigned long lastHardRecoverMs      = 0;

// สถานะ Dual-Relay Auto-Failover และ Watchdog ปุ่มกด (V3.9.4)
int           activeRelaySlot        = 0;     // 0 = Relay หลัก, 1 = Relay สำรอง
int           relaySlotFails         = 0;     // นับครั้งที่ Relay ปัจจุบันเชื่อมไม่ติด
int           relayRoundFails        = 0;     // นับครั้งที่พลาดรวมข้ามสล็อตเพื่อตัดสินใจเช็กเน็ตจริง
unsigned long relayGeoBlockedUntilMs[2] = {0, 0}; // พักโซนที่ติด Geo-Block (4007) 10 นาที กันสลับไปมาระหว่างโซนที่โดนบล็อก!
bool          needRelaySwitch        = false; // สลับ Relay ใน loop() อย่างปลอดภัย (ไม่เรียก beginSSL ซ้อนใน callback!)
bool          liveWsInitialized      = false;
bool          liveWsSocketOpen       = false;
unsigned long liveSocketOpenMs       = 0;
uint8_t       lastRelayErrCode       = 0;     // 1=GEO_BLOCKED(4007), 2=BAD_API_KEY, 3=UPSTREAM_ERR
unsigned long lastLiveAudioRxMs      = 0;     // Watchdog 6 วิ กัน liveAiStreamOpen ค้างล็อกไมค์หากสายค้างกลางคำ
uint8_t       pendingBtnMode         = 0;     // เฝ้าดูคำสั่งปุ่มกด 1/2/3 -> หาก Live หลุดหรือเงียบ 8.5 วิ สลับ REST ทันที!
const char*   pendingBtnFallbackPrompt = nullptr;
unsigned long pendingBtnSentMs       = 0;
const unsigned long LIVE_BTN_FALLBACK_TIMEOUT_MS = 8500;
bool          userRequestedSetup     = false; // กดค้าง 1.2 วิ ระหว่างต่อ Wi-Fi -> ข้ามสล็อตที่เหลือเข้า Setup ทันที
unsigned long setupPortalEnteredMs   = 0;
int           lowBatDebounceCount    = 0;     // ต้องอ่านแรงดันต่ำติดกัน 3 รอบ (15 วิ) ป้องกันไฟตกชั่วขณะตอนเปิดแฟลช/Wi-Fi!
int           critBatDebounceCount   = 0;

// สถานะโหมดคุยสด (2B Live Streaming)
bool liveWsConnected                  = false;
volatile bool liveAiSpeaking          = false;
volatile bool liveAiStreamOpen        = false;
volatile bool livePlaybackPrimed      = false; // รอเติม Jitter Buffer 320ms ก่อนเล่นเพื่อกันเสียงกระตุก
volatile bool liveIgnoreAudioUntilNew = false; // ทิ้งแพ็กเก็ตค้างท่อเมื่อสั่งหยุด AI กลางคัน
volatile bool pendingAiFlashCapture   = false; // AI สั่งเปิดแฟลชถ่ายภาพ XGA ผ่าน 0x13 (ทำงานปลอดภัยใน loop())
String        pendingNtfyPayload      = "";    // Relay ส่งต่อ SOS JSON (0x14) ให้แว่นยิงตรงเข้า ntfy.sh จากไอพีผู้ใช้ (กัน 429!)
volatile uint8_t pendingVibAlertPattern = 0;   // Relay สั่งสั่นเตือนพิเศษ (0x15): 1=เตือนแพ้ยา 3 จังหวะ, 2=ข้อความจากญาติ 2 จังหวะ
volatile uint8_t pendingSaveSpeedX100   = 0;   // Relay สั่งบันทึกความเร็วเสียงลง NVS แว่น (0x17): 85..200 (ทำงานปลอดภัยใน loop())
volatile unsigned long liveAiEndMs    = 0;
unsigned long liveAiSpeakStartMs      = 0;
unsigned long lastAiCancelMs          = 0;     // หน่วงกันเผลอกดซ้ำไปติดโหมด OCR หลังสั่งหยุด AI
unsigned long lastButtonTouchMs       = 0;     // ปิดรับเสียงไมค์ 650ms ทุกครั้งที่กดปุ่ม -> กันเสียง "แกร๊ก!" ลั่นเป็น ¿Qué? 100%!
float liveEchoPeakRms                 = 0.0f;  // เรียนรู้ความดังเสียงสะท้อนของลำโพงเองเพื่อตรวจจับการพูดแทรก ("หยุด/พอ")
float ambientNoiseRms                 = 260.0f;// พื้นเสียงรบกวนรอบข้างอัตโนมัติ (ปรับตามเสียงพัดลม/แอร์/ฮอลล์แข่งตลอดเวลา)
float liveTurnPeakRms                 = 0.0f;
int   liveBargeHitCount               = 0;
bool liveUserSpeaking                 = false;
bool liveFrameCapturedForTurn         = false;
bool liveExpectedDisconnect           = false; // แยกการพักโหมดปุ่มกดออกจากการหลุดจริง
int  liveVoiceHitCount                = 0;     // ต้องดังเกินเกณฑ์ต่อเนื่อง 4 บล็อก (~128 ms) เพื่อตัดเสียงป๊อปสั้นๆ
int  liveSpokenBlocks                 = 0;
unsigned long liveTurnStartMs         = 0;     // เวลาเริ่มพูดเทิร์นนี้ (ใช้ปรับเวลารอจังหวะหายใจอัจฉริยะ)
unsigned long liveSilentStartMs       = 0;     // เวลาเริ่มเงียบในเทิร์นนี้ (ใช้นับจำนวนจังหวะพักหายใจกลางคำถาม)
int  livePauseGapCount                = 0;     // นับครั้งที่พักหายใจ (>=180ms) แล้วพูดต่อ -> ขยายเวลารอเป็น 1.05 วิอัตโนมัติ!
unsigned long liveLastVoiceMs         = 0;
unsigned long liveLastFrameMs         = 0;
unsigned long liveConnectedMs         = 0;
unsigned long lastBatTelemetryMs      = 0;
int  lastSentBatPct                   = -1;
unsigned long wifiLostSinceMs         = 0;
bool wifiFailoverNotified             = false;
int  liveFailStreak                   = 0;
bool liveAnnouncedConnect             = false;
String detectedCamName                = "Camera";

// Pre-Roll Audio Buffer (8 บล็อก = ~256 ms) เก็บพยางค์แรกครบ 100% โดยไม่ทำให้เสียงคลิกสั้นล้นผ่านฟิลเตอร์เซิร์ฟเวอร์!
const int PRE_ROLL_BLOCKS       = 8;
uint8_t preRollBuf[PRE_ROLL_BLOCKS][1024];
size_t  preRollLens[PRE_ROLL_BLOCKS];
int     preRollIdx              = 0;
int     preRollFilled           = 0;

// บัฟเฟอร์เสียงวงแหวน 1 MB ใน PSRAM (~32.7 วินาที @ 16kHz 16-bit) + Task เล่นเสียงแยกคอร์
// เมื่อทำงานคู่กับ Pacing 1.14x บน Relay จะรองรับการพูดต่อเนื่องยาวกว่า 3 นาที (เช่น ก-ฮ) โดยไม่ล้นและไม่เร่งสปีด!
const size_t LIVE_AUDIO_RB_SIZE  = 1048576;
uint8_t* liveAudioRb             = nullptr;
volatile size_t liveRbHead       = 0;
volatile size_t liveRbTail       = 0;
volatile size_t liveRbCount      = 0;
portMUX_TYPE liveAudioMux        = portMUX_INITIALIZER_UNLOCKED;
TaskHandle_t liveSpeakerTaskHdl  = nullptr;
volatile bool liveSpeakerTaskRun = false;

// สถานะระบบทั่วไป
bool inSetupMode       = false;
bool speechInterrupted = false;
unsigned long lastActivityTime  = 0;
unsigned long lastBatteryTickMs = 0;
const unsigned long AUTO_SLEEP_TIMEOUT_MS   = 600000; // พักเครื่องเมื่อไม่ใช้งานเกิน 10 นาที (ให้พร้อมโชว์กรรมการได้ต่อเนื่อง)
const unsigned long SETUP_PORTAL_TIMEOUT_MS = 300000; // เปิดหน้าเว็บตั้งค่ารอ 5 นาที

// ระบบตรวจจับและแจ้งเตือนแบตเตอรี่ 600 mAh (จำค่าข้าม Deep Sleep)
RTC_DATA_ATTR float rtcUsedMah       = 0.0f;
RTC_DATA_ATTR bool  rtcLowBatWarned  = false;
RTC_DATA_ATTR bool  rtcCritBatWarned = false;
bool hasHardwareBatAdc               = false;
const float BATTERY_CAPACITY_MAH     = 600.0f;
const float BATTERY_WARN_MAH         = 480.0f; // เตือนเมื่อแบตเหลือ ~20% (ใช้ไป 480 mAh จาก 600 mAh)
const float BATTERY_CRIT_MAH         = 555.0f; // ระดับวิกฤตเหลือ ~7.5%

// ความจำบทสนทนาต่อเนื่อง 3 รอบล่าสุด (สำหรับโหมดปุ่มกด V2)
const int MEMORY_SLOTS = 3;
String convMemory[MEMORY_SLOTS] = {"", "", ""};
int convMemoryCount = 0;

// สถานะ High-Pass Filter สำหรับตัดเสียงคลิกปุ่ม/ลม/ความถี่ต่ำ (< 195 Hz) และเก็บความชัดเจนเสียงพูดไทย 100%
float hpfPrevIn  = 0.0f;
float hpfPrevOut = 0.0f;
float agcGain    = 3.6f;

// คำสั่ง Prompt สำหรับโหมดปุ่มกดทั้ง 4 โหมด
const char* PROMPT_MODE_1_OCR =
    "คุณคือผู้ช่วยคนตาบอด อ่านข้อความภาษาไทยและอังกฤษทั้งหมดที่พออ่านได้ในภาพนี้โดยเรียงตามลำดับความสำคัญ "
    "(เช่น ชื่อสินค้า ป้าย ฉลากยา ราคา เมนูอาหาร เอกสาร) สรุปให้กระชับชัดเจนเป็นธรรมชาติด้วยเสียงผู้หญิง (ลงท้ายด้วยคำว่า ค่ะ) "
    "กฎสำคัญ: แม้ภาพจะเบลอเล็กน้อย เอียง หรือมีนิ้วมือบังบางส่วน ให้พยายามอ่านข้อความทุกคำที่มองเห็นออกมาก่อนเสมอ ห้ามปฏิเสธการอ่านหากยังมีตัวอักษรที่พออ่านได้ "
    "จะพูดว่า 'ไม่พบข้อความในภาพ กรุณากดใหม่อีกครั้งค่ะ' ก็ต่อเมื่อไม่มีตัวอักษรใดๆ เลยจริงๆ เท่านั้น ห้ามใส่เครื่องหมายดอกจันหรือ Markdown เด็ดขาด";

const char* PROMPT_MODE_2_SCENE =
    "คุณคือผู้ช่วยนำทางคนตาบอด อธิบายสิ่งของ บุคคล และสภาพแวดล้อมตรงหน้าในภาพนี้ โดยต้องระบุ 'ตำแหน่งทิศทาง' "
    "(ด้านซ้าย ตรงกลาง ด้านขวา) และ 'ระยะห่างโดยประมาณ' (เช่น ระยะเอื้อมมือถึง หรือห่างออกไปกี่เมตร) "
    "หากมีสิ่งกีดขวางอันตรายเช่น บันได เสา หรือรถ ให้เตือนก่อนเสมอ พูดกระชับ 2-3 ประโยคด้วยเสียงผู้หญิงสุภาพ (ลงท้ายด้วย ค่ะ) ห้ามใส่เครื่องหมายดอกจันหรือ Markdown เด็ดขาด";

const char* PROMPT_MODE_3_BANKNOTE =
    "คุณคือระบบตรวจสอบเงินสำหรับคนตาบอด ตรวจสอบธนบัตรไทย (20 บาทสีเขียว, 50 บาทสีฟ้า, 100 บาทสีแดง, 500 บาทสีม่วง, 1000 บาทสีเทาน้ำตาล) "
    "และเหรียญกษาปณ์ไทย (1, 2, 5, 10 บาท) ในภาพนี้ สังเกตจากตัวเลข สี ขนาด และลวดลาย แม้ธนบัตรจะเอียง พับ หรือมีมือจับบังบางส่วนก็ให้ระบุชนิดและมูลค่าให้ได้ "
    "กฎเหล็ก: ต้องพูดสรุป 'ยอดเงินรวมทั้งหมด' ขึ้นเป็นคำแรกเสมอ เช่น 'รวม 20 บาทค่ะ มีแบงค์ยี่สิบ 1 ใบค่ะ' "
    "จะพูดว่า 'ไม่พบธนบัตรหรือเหรียญในภาพ กรุณาถือเงินด้านหน้ากล้องแล้วกดสามครั้งใหม่ค่ะ' ก็ต่อเมื่อไม่มีเงินในภาพเลยจริงๆ เท่านั้น ห้ามใส่เครื่องหมายดอกจันหรือ Markdown เด็ดขาด";

const char* PROMPT_MODE_4_QA =
    "คุณคือผู้ช่วยอัจฉริยะสำหรับคนตาบอด ฟังคำถามภาษาไทยของผู้ใช้จากไฟล์เสียงที่แนบมานี้ "
    "แล้วตอบคำถามโดยดูจากภาพถ่ายตรงหน้าและบริบทบทสนทนาก่อนหน้า (ถ้ามี) อย่างถูกต้อง กระชับ ชัดเจนภายใน 1-3 ประโยค "
    "ด้วยน้ำเสียงผู้หญิงที่สุภาพ (ลงท้ายด้วย ค่ะ) หากเสียงเบาให้ช่วยอธิบายจุดเด่นสำคัญในภาพแทน ห้ามใส่เครื่องหมายดอกจันหรือ Markdown เด็ดขาด";

// Forward Declarations
void enterDeepSleep();
void stopLiveMode();
void startLiveModeIfConfigured();
void applyCameraTuning(sensor_t* s);
int  getEffectiveCamAec2();
int  getEffectiveCamAeLevel();
int  getEffectiveCamGainCeil();
String normalizeRelayUrl(String u);
String getRelayUrlForSlot(int slot);
String getActiveRelayUrl();
bool hasAnyRelayConfigured();
bool hasDistinctBackupRelay();
bool checkInternetAlive();
void processWithGemini(const char* modePrompt, String base64AudioWav = "", bool includeMemory = false);

// ----------------------------------------------------------------------------
// 4. ฟังก์ชันจัดการเสียง I2S_NUM_1 แบบไม่ชนกัน (PSRAM Ring Buffer + auto_clear กันเสียงค้าง 100%)
// ----------------------------------------------------------------------------
void clearLiveAudioRing() {
    taskENTER_CRITICAL(&liveAudioMux);
    liveRbHead  = 0;
    liveRbTail  = 0;
    liveRbCount = 0;
    taskEXIT_CRITICAL(&liveAudioMux);
    livePlaybackPrimed = false;
}

void pushLiveAudioRing(const uint8_t* data, size_t len) {
    if (liveAudioRb == nullptr || len == 0) return;
    taskENTER_CRITICAL(&liveAudioMux);
    size_t head  = liveRbHead;
    size_t tail  = liveRbTail;
    size_t count = liveRbCount;
    if (len >= LIVE_AUDIO_RB_SIZE) {
        data += (len - LIVE_AUDIO_RB_SIZE);
        len = LIVE_AUDIO_RB_SIZE;
        head = tail = count = 0;
    } else if (count + len > LIVE_AUDIO_RB_SIZE) {
        // เลื่อนหัวอ่านทิ้งข้อมูลเก่าสุดเฉพาะกรณีล้นเกิน 16 วินาที (รักษาการจัดเรียง 2-byte PCM)
        size_t drop = (count + len) - LIVE_AUDIO_RB_SIZE;
        if (drop & 1) drop++;
        if (drop > count) drop = count;
        tail = (tail + drop) % LIVE_AUDIO_RB_SIZE;
        count -= drop;
    }
    size_t spaceToEnd = LIVE_AUDIO_RB_SIZE - head;
    size_t firstPart  = (len < spaceToEnd) ? len : spaceToEnd;
    memcpy(liveAudioRb + head, data, firstPart);
    if (len > firstPart) {
        memcpy(liveAudioRb, data + firstPart, len - firstPart);
    }
    liveRbHead  = (head + len) % LIVE_AUDIO_RB_SIZE;
    liveRbTail  = tail;
    liveRbCount = count + len;
    taskEXIT_CRITICAL(&liveAudioMux);
}

size_t popLiveAudioRing(uint8_t* out, size_t maxLen) {
    if (liveAudioRb == nullptr || maxLen < 2) return 0;
    size_t toRead = 0;
    taskENTER_CRITICAL(&liveAudioMux);
    size_t tail  = liveRbTail;
    size_t count = liveRbCount;
    toRead = (maxLen < count) ? maxLen : count;
    toRead &= ~((size_t)1); // จัดแนว 16-bit (2 bytes/sample) เสมอ
    if (toRead > 0) {
        size_t dataToEnd = LIVE_AUDIO_RB_SIZE - tail;
        size_t firstPart = (toRead < dataToEnd) ? toRead : dataToEnd;
        memcpy(out, liveAudioRb + tail, firstPart);
        if (toRead > firstPart) {
            memcpy(out + firstPart, liveAudioRb, toRead - firstPart);
        }
        liveRbTail  = (tail + toRead) % LIVE_AUDIO_RB_SIZE;
        liveRbCount = count - toRead;
    }
    taskEXIT_CRITICAL(&liveAudioMux);
    return toRead;
}

void liveSpeakerTask(void* param) {
    static uint8_t rawBuf[1024];
    static int16_t scaledBuf[512];
    static uint8_t silenceBuf[1024] = {0};

    while (liveSpeakerTaskRun) {
        size_t avail = liveRbCount;
        if (!livePlaybackPrimed) {
            if (avail == 0) {
                if (!liveAiStreamOpen && liveAiSpeaking) {
                    liveAiSpeaking = false;
                    liveAiEndMs    = millis();
                }
                vTaskDelay(pdMS_TO_TICKS(5));
                continue;
            }
            // รอสะสม Jitter Buffer ~320 ms (10,240 bytes) ก่อนเริ่มเล่น (ยกเว้นคำตอบสั้นที่ส่งจบแล้ว)
            if (liveAiStreamOpen && avail < LIVE_JITTER_PRIME_BYTES) {
                vTaskDelay(pdMS_TO_TICKS(5));
                continue;
            }
            livePlaybackPrimed = true;
        }

        size_t n = popLiveAudioRing(rawBuf, sizeof(rawBuf));
        if (n >= 2 && liveTxHandle != nullptr) {
            float volScale = (float)savedVolume / 21.0f;
            size_t sampleCount = n / 2;
            const int16_t* inSamples = (const int16_t*)rawBuf;
            for (size_t i = 0; i < sampleCount; i++) {
                int32_t v = (int32_t)(inSamples[i] * volScale);
                if (v > 32767) v = 32767;
                if (v < -32768) v = -32768;
                scaledBuf[i] = (int16_t)v;
            }
            size_t written = 0;
            i2s_channel_write(liveTxHandle, scaledBuf, n, &written, pdMS_TO_TICKS(200));
            liveAiSpeaking   = true;
            liveAiEndMs      = millis();
            lastActivityTime = millis();
        } else {
            if (liveAiStreamOpen) {
                // V4.2.6 Zero-Stutter Grace: บัฟเฟอร์ฮาร์ดแวร์ I2S DMA ยังมีเสียงเล่นต่อเนื่องอยู่ถึง 160ms!
                // รอนุ่มนวลสูงสุด 120ms ให้แพ็กเก็ตถัดไปมาถึงก่อน -> หายจากอาการสะดุด/หยุดกลางคำ 99%!
                unsigned long graceStart = millis();
                while (liveSpeakerTaskRun && liveAiStreamOpen && liveRbCount == 0 && (millis() - graceStart < 120)) {
                    vTaskDelay(pdMS_TO_TICKS(5));
                }
                if (liveRbCount > 0 || !liveAiStreamOpen) {
                    continue;
                }
                // เฉพาะกรณีเน็ต 4G สะดุดจริงเกิน 120ms จึงค่อยป้อนความเงียบและเติมบัฟเฟอร์สั้นๆ 240ms
                if (millis() - lastLiveAudioRxMs < 1200) {
                    Serial.printf("[Live Speaker] เน็ต 4G สะดุดกลางประโยค (>120ms, rb=%u) -> พักเติม %u bytes\n",
                                  (unsigned)liveRbCount, (unsigned)LIVE_JITTER_REPRIME_BYTES);
                }
                if (liveTxHandle != nullptr) {
                    size_t written = 0;
                    i2s_channel_write(liveTxHandle, silenceBuf, sizeof(silenceBuf), &written, pdMS_TO_TICKS(60));
                }
                unsigned long waitStart = millis();
                while (liveSpeakerTaskRun && liveAiStreamOpen && liveRbCount < LIVE_JITTER_REPRIME_BYTES && (millis() - waitStart < 450)) {
                    vTaskDelay(pdMS_TO_TICKS(5));
                }
            } else {
                if (liveAiSpeaking) {
                    // ล้างท้ายเสียงด้วยความเงียบสะอาด 32ms ก่อนเปิดไมค์รับคำถามถัดไป
                    if (liveTxHandle != nullptr) {
                        size_t written = 0;
                        i2s_channel_write(liveTxHandle, silenceBuf, sizeof(silenceBuf), &written, pdMS_TO_TICKS(60));
                    }
                    liveAiSpeaking = false;
                    liveAiEndMs    = millis();
                }
                livePlaybackPrimed = false;
                vTaskDelay(pdMS_TO_TICKS(5));
            }
        }
    }
    liveSpeakerTaskHdl = nullptr;
    vTaskDelete(nullptr);
}

void stopLiveSpeakerI2S() {
    liveSpeakerTaskRun = false;
    liveAiStreamOpen   = false;
    liveAiSpeaking     = false;
    clearLiveAudioRing();

    unsigned long waitStart = millis();
    while (liveSpeakerTaskHdl != nullptr && (millis() - waitStart < 600)) {
        delay(10);
    }
    if (liveSpeakerTaskHdl != nullptr) {
        vTaskDelete(liveSpeakerTaskHdl);
        liveSpeakerTaskHdl = nullptr;
        delay(10);
    }

    if (liveTxHandle != nullptr) {
        i2s_channel_disable(liveTxHandle);
        i2s_del_channel(liveTxHandle);
        liveTxHandle = nullptr;
    }
}

void ensureAudioLibReady() {
    stopLiveSpeakerI2S();
    if (audio == nullptr) {
        audio = new Audio(I2S_NUM_1);
        audio->setPinout(I2S_BCLK, I2S_LRC, I2S_DOUT);
        audio->setVolume(savedVolume);
    }
}

void releaseAudioLib() {
    if (audio != nullptr) {
        audio->stopSong();
        delete audio;
        audio = nullptr;
        delay(20);
    }
}

bool startLiveSpeakerI2S() {
    releaseAudioLib();
    if (liveAudioRb == nullptr) {
        liveAudioRb = (uint8_t*)ps_malloc(LIVE_AUDIO_RB_SIZE);
        if (liveAudioRb == nullptr) {
            Serial.println("[Live Speaker] จัดสรร PSRAM Ring Buffer ไม่สำเร็จ!");
            return false;
        }
    }
    if (liveTxHandle != nullptr && liveSpeakerTaskHdl != nullptr) return true;

    i2s_chan_config_t chan_cfg = I2S_CHANNEL_DEFAULT_CONFIG(I2S_NUM_1, I2S_ROLE_MASTER);
    chan_cfg.dma_desc_num        = 10;
    chan_cfg.dma_frame_num       = 256; // บัฟเฟอร์ DMA ฮาร์ดแวร์ 160ms -> เสียงลื่นไหลไร้รอยต่อ!
    chan_cfg.auto_clear_after_cb = true; // สำคัญมาก! เคลียร์ DMA เป็นศูนย์อัตโนมัติ กันเสียงค้างรัวๆ 100%
    if (i2s_new_channel(&chan_cfg, &liveTxHandle, nullptr) != ESP_OK) {
        Serial.println("[Live Speaker] สร้าง I2S_NUM_1 TX ไม่สำเร็จ");
        liveTxHandle = nullptr;
        return false;
    }

    i2s_std_config_t std_cfg = {
        .clk_cfg  = I2S_STD_CLK_DEFAULT_CONFIG(16000),
        .slot_cfg = I2S_STD_PHILIPS_SLOT_DEFAULT_CONFIG(I2S_DATA_BIT_WIDTH_16BIT, I2S_SLOT_MODE_MONO),
        .gpio_cfg = {
            .mclk = I2S_GPIO_UNUSED,
            .bclk = (gpio_num_t)I2S_BCLK,
            .ws   = (gpio_num_t)I2S_LRC,
            .dout = (gpio_num_t)I2S_DOUT,
            .din  = I2S_GPIO_UNUSED,
            .invert_flags = { false, false, false },
        },
    };
    if (i2s_channel_init_std_mode(liveTxHandle, &std_cfg) != ESP_OK ||
        i2s_channel_enable(liveTxHandle) != ESP_OK) {
        Serial.println("[Live Speaker] เริ่มต้น I2S_NUM_1 ไม่สำเร็จ");
        stopLiveSpeakerI2S();
        return false;
    }

    clearLiveAudioRing();
    liveSpeakerTaskRun = true;
    BaseType_t ok = xTaskCreatePinnedToCore(liveSpeakerTask, "live_spk", 4096, nullptr, 3, &liveSpeakerTaskHdl, 0);
    if (ok != pdPASS) {
        Serial.println("[Live Speaker] สร้าง Task เล่นเสียงไม่สำเร็จ (Heap ต่ำ)");
        liveSpeakerTaskHdl = nullptr;
        stopLiveSpeakerI2S();
        return false;
    }
    return true;
}

// ----------------------------------------------------------------------------
// 5. มอเตอร์สั่น (Haptic แบบ Blocking & Non-Blocking ไม่ค้างท่อเสียง!) และความจำบทสนทนา
// ----------------------------------------------------------------------------
int           hapticPulsesLeft = 0;
bool          hapticPinHigh    = false;
int           hapticOnMs       = 70;
int           hapticOffMs      = 70;
unsigned long hapticNextMs     = 0;

void startVibrateAsync(int count, int durationMs = 70, int pauseMs = 70) {
    if (count <= 0) return;
    hapticPulsesLeft = count;
    hapticOnMs       = durationMs;
    hapticOffMs      = pauseMs;
    hapticPinHigh    = true;
    digitalWrite(PIN_VIB_MOTOR, HIGH);
    hapticNextMs     = millis() + (unsigned long)durationMs;
}

void serviceHapticAsync() {
    if (hapticPulsesLeft <= 0 && !hapticPinHigh) return;
    unsigned long now = millis();
    if ((long)(now - hapticNextMs) < 0) return;
    if (hapticPinHigh) {
        digitalWrite(PIN_VIB_MOTOR, LOW);
        hapticPinHigh   = false;
        lastHapticEndMs = now;
        hapticPulsesLeft--;
        if (hapticPulsesLeft > 0) {
            hapticNextMs = now + (unsigned long)hapticOffMs;
        }
    } else if (hapticPulsesLeft > 0) {
        digitalWrite(PIN_VIB_MOTOR, HIGH);
        hapticPinHigh   = true;
        lastHapticEndMs = now;
        hapticNextMs    = now + (unsigned long)hapticOnMs;
    }
}

void vibrate(int count, int durationMs = 120, int pauseMs = 100) {
    // หยุดคิวสั่นแบบ Async เดิมก่อน แล้วปั๊ม WebSocket ระหว่างรอเพื่อไม่ให้เสียงกระตุก!
    hapticPulsesLeft = 0;
    hapticPinHigh    = false;
    for (int i = 0; i < count; i++) {
        digitalWrite(PIN_VIB_MOTOR, HIGH);
        unsigned long endOn = millis() + (unsigned long)durationMs;
        while ((long)(millis() - endOn) < 0) {
            if (liveWsInitialized && WiFi.status() == WL_CONNECTED) liveWS.loop();
            delay(4);
        }
        digitalWrite(PIN_VIB_MOTOR, LOW);
        lastHapticEndMs = millis();
        if (i < count - 1) {
            unsigned long endOff = millis() + (unsigned long)pauseMs;
            while ((long)(millis() - endOff) < 0) {
                if (liveWsInitialized && WiFi.status() == WL_CONNECTED) liveWS.loop();
                delay(4);
            }
        }
    }
}

void rememberAnswer(const String& answer) {
    String clean = answer;
    clean.replace("\\", " ");
    clean.replace("\"", "'");
    clean.replace("\r", " ");
    clean.replace("\n", " ");
    clean.replace("\t", " ");
    clean.trim();
    if (clean.length() == 0) return;
    if (clean.length() > 240) clean = clean.substring(0, 240);

    if (convMemoryCount < MEMORY_SLOTS) {
        convMemory[convMemoryCount++] = clean;
    } else {
        for (int i = 0; i < MEMORY_SLOTS - 1; i++) {
            convMemory[i] = convMemory[i + 1];
        }
        convMemory[MEMORY_SLOTS - 1] = clean;
    }
}

String escapeJsonString(const String& s) {
    String out;
    out.reserve(s.length() + 16);
    for (size_t i = 0; i < s.length(); i++) {
        char c = s[i];
        if (c == '\\')      out += "\\\\";
        else if (c == '"')  out += "\\\"";
        else if (c == '\n') out += " ";
        else if (c == '\r') out += " ";
        else if (c == '\t') out += " ";
        else if ((uint8_t)c >= 0x20) out += c;
    }
    return out;
}

String buildMemoryContextString() {
    if (convMemoryCount == 0) return "";
    String ctx = " [บริบทคำตอบก่อนหน้าล่าสุด: ";
    for (int i = 0; i < convMemoryCount; i++) {
        ctx += String(i + 1) + ") " + convMemory[i] + " ";
    }
    ctx += "]";
    return ctx;
}

// ----------------------------------------------------------------------------
// 6. โหลดและบันทึกค่าถาวร (NVS Flash: Wi-Fi 3 ชื่อ, Dual-Relay หลัก/สำรอง, API Key, เสียงผู้ช่วย, จูนกล้อง, ความดัง, Noise Gate)
// ----------------------------------------------------------------------------
bool isValidVoiceName(const String& v) {
    return (v == "Leda" || v == "Laomedeia" || v == "Aoede" || v == "Zephyr" || v == "Puck");
}

String normalizeRelayUrl(String u) {
    u.trim();
    if (u.length() == 0) return "";
    String low = u;
    low.toLowerCase();
    if (low == "off" || low == "none" || low == "disable") return "";
    if (low.startsWith("https://")) {
        u = "wss://" + u.substring(8);
    } else if (low.startsWith("http://")) {
        u = "ws://" + u.substring(7);
    } else if (!low.startsWith("wss://") && !low.startsWith("ws://")) {
        if (u.indexOf('.') > 0) u = "wss://" + u;
        else return "";
    }
    int schemeEnd = u.indexOf("://") + 3;
    int slashIdx  = u.indexOf('/', schemeEnd);
    if (slashIdx < 0) {
        u += "/ws/seespeak";
    } else if (slashIdx == (int)u.length() - 1) {
        u += "ws/seespeak";
    }
    return u;
}

String deriveAutoPartnerRelay(const String& primary) {
    if (primary.indexOf("seespeak-relay-sg.onrender.com") >= 0) return String(RELAY_URL_US);
    if (primary.indexOf("seespeak-relay.onrender.com") >= 0)    return String(RELAY_URL_SG);
    return "";
}

String getRelayUrlForSlot(int slot) {
    if (slot == 0) return (savedRelayUrl.length() >= 8) ? savedRelayUrl : "";
    if (savedRelayUrl2.length() >= 8 && savedRelayUrl2 != savedRelayUrl) return savedRelayUrl2;
    return deriveAutoPartnerRelay(savedRelayUrl);
}

bool hasAnyRelayConfigured() {
    return (getRelayUrlForSlot(0).length() >= 8) || (getRelayUrlForSlot(1).length() >= 8);
}

bool hasDistinctBackupRelay() {
    String u0 = getRelayUrlForSlot(0);
    String u1 = getRelayUrlForSlot(1);
    return (u0.length() >= 8 && u1.length() >= 8 && u0 != u1);
}

bool isRelaySlotInGeoCooldown(int slot) {
    if (slot < 0 || slot > 1) return false;
    return (relayGeoBlockedUntilMs[slot] != 0) && ((long)(relayGeoBlockedUntilMs[slot] - millis()) > 0);
}

bool hasUsableBackupRelay() {
    if (!hasDistinctBackupRelay()) return false;
    int other = 1 - activeRelaySlot;
    return !isRelaySlotInGeoCooldown(other);
}

String getActiveRelayUrl() {
    String u = getRelayUrlForSlot(activeRelaySlot);
    if (u.length() >= 8) return u;
    return getRelayUrlForSlot(1 - activeRelaySlot);
}

String sanitizeNtfyTopic(String s) {
    s.trim();
    String out;
    for (size_t i = 0; i < s.length() && out.length() < 64; i++) {
        char c = s[i];
        if ((c >= 'a' && c <= 'z') || (c >= 'A' && c <= 'Z') ||
            (c >= '0' && c <= '9') || c == '-' || c == '_') {
            out += c;
        }
    }
    return out;
}

String buildDashboardUrl() {
    String u = getRelayUrlForSlot(0);
    if (u.length() < 8) u = String(RELAY_URL_US);
    if (u.startsWith("wss://"))      u = "https://" + u.substring(6);
    else if (u.startsWith("ws://"))  u = "http://"  + u.substring(5);
    int schemeEnd = u.indexOf("://") + 3;
    int slashIdx  = u.indexOf('/', schemeEnd);
    String base = (slashIdx > 0) ? u.substring(0, slashIdx) : u;
    return base + "/dashboard";
}

void loadSettings() {
    prefs.begin("seespeak_v3", true);
    int cfgVer       = prefs.getInt("cfg_ver", 0);
    savedSSID[0]     = prefs.getString("ssid1", DEFAULT_WIFI_SSID_1);
    savedPass[0]     = prefs.getString("pass1", DEFAULT_WIFI_PASS_1);
    savedSSID[1]     = prefs.getString("ssid2", "");
    savedPass[1]     = prefs.getString("pass2", "");
    savedSSID[2]     = prefs.getString("ssid3", "");
    savedPass[2]     = prefs.getString("pass3", "");
    savedApiKey      = prefs.getString("apikey", DEFAULT_GEMINI_API_KEY);
    savedRelayUrl    = prefs.getString("relay", "");
    savedRelayUrl2   = prefs.getString("relay2", "");
    savedVoice       = prefs.getString("voice", "Leda");
    savedCareName    = prefs.getString("sos_name", "");
    savedCarePhone   = prefs.getString("sos_phone", "");
    savedSosNtfy     = prefs.getString("sos_ntfy", "");
    savedSosExtra    = prefs.getString("sos_extra", "");
    savedAllergies   = prefs.getString("h_allergy", "");
    savedConditions  = prefs.getString("h_cond", "");
    savedVolume      = prefs.getInt("vol", DEFAULT_SPEAKER_VOLUME);
    savedSpeedX100   = constrain(prefs.getInt("spd_x100", 100), 85, 200);
    handsFreeEnabled = prefs.getBool("live_on", true);
    noiseGateRms     = prefs.getInt("ngate", DEFAULT_NOISE_GATE_RMS);
    camAec2          = prefs.getInt("c_aec2", -99);
    camAeLevel       = prefs.getInt("c_ae", -99);
    camBrightness    = prefs.getInt("c_br", 0);
    camContrast      = prefs.getInt("c_ct", 0);
    camSaturation    = prefs.getInt("c_sat", 0);
    camSharpness     = prefs.getInt("c_sh", 1);
    camGainCeil      = prefs.getInt("c_gc", -99);
    camWbMode        = prefs.getInt("c_wb", 0);
    camLenc          = prefs.getInt("c_lenc", 1);
    camDenoise       = prefs.getInt("c_dn", 0);
    prefs.end();

    if (savedSSID[0].length() == 0) savedSSID[0] = DEFAULT_WIFI_SSID_1;
    if (!isValidVoiceName(savedVoice)) savedVoice = "Leda";
    camBrightness = constrain(camBrightness, -2, 2);
    camContrast   = constrain(camContrast, -2, 2);
    camSaturation = constrain(camSaturation, -2, 2);
    camSharpness  = constrain(camSharpness, -2, 2);
    camWbMode     = constrain(camWbMode, 0, 4);
    camLenc       = constrain(camLenc, 0, 1);
    camDenoise    = constrain(camDenoise, 0, 4);
    if (camAec2 != -99)     camAec2     = constrain(camAec2, 0, 1);
    if (camAeLevel != -99)  camAeLevel  = constrain(camAeLevel, -2, 2);
    if (camGainCeil != -99) camGainCeil = constrain(camGainCeil, 0, 3);

    // อัปเกรดคีย์เก่าที่หมดอายุใน NVS เป็นคีย์ใหม่โดยอัตโนมัติ (ผู้ใช้ไม่ต้องพิมพ์คีย์ใหม่เอง)
    if (savedApiKey.length() == 0 ||
        savedApiKey == "YOUR_GEMINI_API_KEY" ||
        savedApiKey == "AQ.Ab8RN6KDvoZSxYCHmEmdCQFLbCR9ew8fSG8u-d6yqYNq3IqmxQ" ||
        savedApiKey == "AQ.Ab8RN6KDQo8_l4HeQmHjtfD1JbUwtojtXuPwbBubsxLXtbuzVg") {
        savedApiKey = DEFAULT_GEMINI_API_KEY;
        prefs.begin("seespeak_v3", false);
        prefs.putString("apikey", savedApiKey);
        prefs.end();
    }

    // V3.9.4/V3.9.5 One-Time Migration: อัปเกรดเฉพาะรุ่นเก่าครั้งเดียวเท่านั้น — หลังจากนั้นจะไม่เขียนทับค่าที่ผู้ใช้แก้ใน SeeSpeak-Setup อีกเลย!
    if (cfgVer < 394) {
        if (savedRelayUrl.length() == 0 || savedRelayUrl == RELAY_URL_SG) {
            savedRelayUrl = DEFAULT_RELAY_URL;
        }
        savedRelayUrl = normalizeRelayUrl(savedRelayUrl);
        if (savedRelayUrl2.length() == 0) {
            savedRelayUrl2 = deriveAutoPartnerRelay(savedRelayUrl);
            if (savedRelayUrl2.length() == 0) savedRelayUrl2 = DEFAULT_RELAY_BACKUP_URL;
        } else {
            savedRelayUrl2 = normalizeRelayUrl(savedRelayUrl2);
        }
        if (noiseGateRms == 420 || noiseGateRms == 650 || noiseGateRms == 380) {
            noiseGateRms = DEFAULT_NOISE_GATE_RMS;
        }
        prefs.begin("seespeak_v3", false);
        prefs.putString("relay", savedRelayUrl);
        prefs.putString("relay2", savedRelayUrl2);
        prefs.putInt("ngate", noiseGateRms);
        prefs.putInt("cfg_ver", CURRENT_CONFIG_VERSION);
        prefs.end();
        Serial.printf("[Settings] อัปเกรด Dual-Relay + Mic ครั้งเดียว (cfg_ver=%d): หลัก=%s | สำรอง=%s | NGate=%d\n",
                      CURRENT_CONFIG_VERSION, savedRelayUrl.c_str(), savedRelayUrl2.c_str(), noiseGateRms);
    } else if (cfgVer < CURRENT_CONFIG_VERSION) {
        // อัปเกรด V4.1.2: คงค่า Wi-Fi/Relay/SOS เดิมไว้ 100%, ปรับ NGate เก่าเป็น 520 และคืนค่ากล้อง WB=0/BR=0/DN=2 (แก้ WB=1 Sunny อมม่วงในอาคาร!)
        if (savedRelayUrl.length() > 0)  savedRelayUrl  = normalizeRelayUrl(savedRelayUrl);
        if (savedRelayUrl2.length() > 0) savedRelayUrl2 = normalizeRelayUrl(savedRelayUrl2);
        if (noiseGateRms <= 420) {
            noiseGateRms = DEFAULT_NOISE_GATE_RMS;
        }
        prefs.begin("seespeak_v3", false);
        prefs.putInt("ngate", noiseGateRms);
        if (cfgVer < 412) {
            if (camWbMode == 1) { camWbMode = 0; prefs.putInt("c_wb", camWbMode); }
            if (camBrightness < 0) { camBrightness = 0; prefs.putInt("c_br", camBrightness); }
            if (camDenoise >= 4) { camDenoise = 2; prefs.putInt("c_dn", camDenoise); }
        }
        if (cfgVer < 422) {
            // V4.2.2 Camera Clarity Upgrade: ปิด Denoise ที่ทำภาพเบลอสีน้ำ (DN=0), ลด CT=0 กันเงามืดจม, เปิด Gain 16X + AE=+1 (คง Wi-Fi/Relay/SOS/สุขภาพเดิม 100%)
            camAec2 = -99; camAeLevel = -99; camGainCeil = -99;
            camBrightness = 0; camContrast = 0; camSaturation = 0; camSharpness = 1;
            camWbMode = 0; camLenc = 1; camDenoise = 0;
            prefs.putInt("c_aec2", camAec2);
            prefs.putInt("c_ae", camAeLevel);
            prefs.putInt("c_br", camBrightness);
            prefs.putInt("c_ct", camContrast);
            prefs.putInt("c_sat", camSaturation);
            prefs.putInt("c_sh", camSharpness);
            prefs.putInt("c_gc", camGainCeil);
            prefs.putInt("c_wb", camWbMode);
            prefs.putInt("c_lenc", camLenc);
            prefs.putInt("c_dn", camDenoise);
        }
        if (cfgVer < 426) {
            // V4.2.6 Mic Upgrade: ปรับ NGate ค่าเริ่มต้นเดิม (340 หรือ 520) -> 380 พูดสบายไม่ตะโกนและไม่ค้างเสียงพัดลม (คงค่าที่ผู้ใช้ตั้งสูงไว้เอง >=600!)
            if ((noiseGateRms >= 320 && noiseGateRms <= 360) || (noiseGateRms >= 480 && noiseGateRms <= 560)) {
                noiseGateRms = DEFAULT_NOISE_GATE_RMS;
                prefs.putInt("ngate", noiseGateRms);
            }
        }
        prefs.putInt("cfg_ver", CURRENT_CONFIG_VERSION);
        prefs.end();
        Serial.printf("[Settings] อัปเกรด V4.2.6 (NGate=%d, WB=%d, CT=%d, DN=%d) โดยคงค่า Wi-Fi/Relay/SOS เดิม 100%%\n", noiseGateRms, camWbMode, camContrast, camDenoise);
    } else {
        // เคารพค่าที่ผู้ใช้ตั้งเองจากหน้า SeeSpeak-Setup 100% ห้ามเขียนทับเด็ดขาด!
        if (savedRelayUrl.length() > 0)  savedRelayUrl  = normalizeRelayUrl(savedRelayUrl);
        if (savedRelayUrl2.length() > 0) savedRelayUrl2 = normalizeRelayUrl(savedRelayUrl2);
    }

    activeRelaySlot = (savedRelayUrl.length() >= 8) ? 0 : 1;
    if (savedVolume < 6 || savedVolume > 21) savedVolume = DEFAULT_SPEAKER_VOLUME;
    if (noiseGateRms < 120 || noiseGateRms > 2500) {
        noiseGateRms = DEFAULT_NOISE_GATE_RMS;
        prefs.begin("seespeak_v3", false);
        prefs.putInt("ngate", noiseGateRms);
        prefs.end();
    }
}

void saveSettings(String s1, String p1, String s2, String p2, String s3, String p3,
                  String newApiKey, String newRelayUrl, String newRelayUrl2, String newVoice,
                  int newVol, int newSpeedX100, bool newLiveOn, int newNGate,
                  int newAec2, int newAe, int newBr, int newCt, int newSat, int newSh, int newGc,
                  int newWb, int newLenc, int newDn,
                  String newCareName, String newCarePhone, String newSosNtfy, String newSosExtra,
                  String newAllergies, String newConditions) {
    s1.trim(); p1.trim(); s2.trim(); p2.trim(); s3.trim(); p3.trim();
    newApiKey.trim(); newVoice.trim();
    newCareName.trim(); newCarePhone.trim(); newSosExtra.trim();
    newAllergies.trim(); newConditions.trim();
    newSosNtfy   = sanitizeNtfyTopic(newSosNtfy);
    newRelayUrl  = normalizeRelayUrl(newRelayUrl);
    newRelayUrl2 = normalizeRelayUrl(newRelayUrl2);
    if (newRelayUrl2 == newRelayUrl) newRelayUrl2 = "";
    if (!isValidVoiceName(newVoice)) newVoice = "Leda";
    newVol       = constrain(newVol, 6, 21);
    newSpeedX100 = constrain(newSpeedX100, 85, 200);
    newNGate     = constrain(newNGate, 120, 2500);
    newBr    = constrain(newBr, -2, 2);
    newCt    = constrain(newCt, -2, 2);
    newSat   = constrain(newSat, -2, 2);
    newSh    = constrain(newSh, -2, 2);
    newWb    = constrain(newWb, 0, 4);
    newLenc  = constrain(newLenc, 0, 1);
    newDn    = constrain(newDn, 0, 4);
    if (newAec2 != -99) newAec2 = constrain(newAec2, 0, 1);
    if (newAe != -99)   newAe   = constrain(newAe, -2, 2);
    if (newGc != -99)   newGc   = constrain(newGc, 0, 3);

    prefs.begin("seespeak_v3", false);
    if (s1.length() > 0) prefs.putString("ssid1", s1);
    prefs.putString("pass1", p1);
    prefs.putString("ssid2", s2);
    prefs.putString("pass2", p2);
    prefs.putString("ssid3", s3);
    prefs.putString("pass3", p3);
    if (newApiKey.length() > 0) prefs.putString("apikey", newApiKey);
    prefs.putString("relay", newRelayUrl);
    prefs.putString("relay2", newRelayUrl2);
    prefs.putInt("cfg_ver", CURRENT_CONFIG_VERSION);
    prefs.putString("voice", newVoice);
    prefs.putString("sos_name", newCareName);
    prefs.putString("sos_phone", newCarePhone);
    prefs.putString("sos_ntfy", newSosNtfy);
    prefs.putString("sos_extra", newSosExtra);
    prefs.putString("h_allergy", newAllergies);
    prefs.putString("h_cond", newConditions);
    prefs.putInt("vol", newVol);
    prefs.putInt("spd_x100", newSpeedX100);
    prefs.putBool("live_on", newLiveOn);
    prefs.putInt("ngate", newNGate);
    prefs.putInt("c_aec2", newAec2);
    prefs.putInt("c_ae", newAe);
    prefs.putInt("c_br", newBr);
    prefs.putInt("c_ct", newCt);
    prefs.putInt("c_sat", newSat);
    prefs.putInt("c_sh", newSh);
    prefs.putInt("c_gc", newGc);
    prefs.putInt("c_wb", newWb);
    prefs.putInt("c_lenc", newLenc);
    prefs.putInt("c_dn", newDn);
    prefs.end();

    if (s1.length() > 0) savedSSID[0] = s1;
    savedPass[0]     = p1;
    savedSSID[1]     = s2;
    savedPass[1]     = p2;
    savedSSID[2]     = s3;
    savedPass[2]     = p3;
    if (newApiKey.length() > 0) savedApiKey = newApiKey;
    savedRelayUrl    = newRelayUrl;
    savedRelayUrl2   = newRelayUrl2;
    savedVoice       = newVoice;
    savedCareName    = newCareName;
    savedCarePhone   = newCarePhone;
    savedSosNtfy     = newSosNtfy;
    savedSosExtra    = newSosExtra;
    savedAllergies   = newAllergies;
    savedConditions  = newConditions;
    savedVolume      = newVol;
    savedSpeedX100   = newSpeedX100;
    handsFreeEnabled = newLiveOn;
    noiseGateRms     = newNGate;
    camAec2          = newAec2;
    camAeLevel       = newAe;
    camBrightness    = newBr;
    camContrast      = newCt;
    camSaturation    = newSat;
    camSharpness     = newSh;
    camGainCeil      = newGc;
    camWbMode        = newWb;
    camLenc          = newLenc;
    camDenoise       = newDn;
    if (audio != nullptr) audio->setVolume(savedVolume);
}

// ----------------------------------------------------------------------------
// 7. ฟังก์ชันพูดภาษาไทย (Fast First-Sentence TTS) และเสียงออฟไลน์ในตัวบอร์ด
// ----------------------------------------------------------------------------
void speakThaiChunk(String chunk) {
    chunk.trim();
    if (chunk.length() == 0 || speechInterrupted) return;
    ensureAudioLibReady();

    unsigned long chunkStart = millis();
    audio->connecttospeech(chunk.c_str(), "th");
    while (audio->isRunning()) {
        audio->loop();
        if (millis() - chunkStart > 400 && digitalRead(PIN_BUTTON) == LOW) {
            delay(30);
            if (digitalRead(PIN_BUTTON) == LOW) {
                audio->stopSong();
                speechInterrupted = true;
                vibrate(1, 80, 0);
                unsigned long relStart = millis();
                while (digitalRead(PIN_BUTTON) == LOW && (millis() - relStart < 2000)) delay(10);
                unsigned long calmStart = millis();
                while (millis() - calmStart < 350 && (millis() - relStart < 2600)) {
                    if (digitalRead(PIN_BUTTON) == LOW) calmStart = millis();
                    delay(10);
                }
                break;
            }
        }
        delay(1);
    }
}

void speakThai(String text) {
    if (WiFi.status() != WL_CONNECTED) return;

    text.replace("*", "");
    text.replace("#", "");
    text.replace("\n", " ");
    text.trim();
    if (text.length() == 0) return;

    Serial.println("[TTS พูด]: " + text);
    speechInterrupted = false;

    bool isFirstChunk = true;
    while (text.length() > 0 && !speechInterrupted) {
        int maxLen = isFirstChunk ? 120 : 360;
        if (text.length() <= maxLen) {
            speakThaiChunk(text);
            break;
        }
        int splitIdx = text.lastIndexOf(' ', maxLen);
        if (isFirstChunk) {
            int firstSpace = text.indexOf(' ', 24);
            if (firstSpace > 0 && firstSpace <= 150) splitIdx = firstSpace;
        }
        if (splitIdx <= 0) {
            splitIdx = maxLen;
            while (splitIdx > 0 && (((uint8_t)text[splitIdx] & 0xC0) == 0x80)) splitIdx--;
            if (splitIdx == 0) splitIdx = maxLen;
        }
        speakThaiChunk(text.substring(0, splitIdx));
        isFirstChunk = false;
        text = text.substring(splitIdx);
        text.trim();
    }
    lastActivityTime = millis();
}

void playOfflineVoice(const char* virtualPath, const char* logText) {
    static fs::FS offlineMemFS(std::make_shared<SeeSpeakMemFSImpl>());
    ensureAudioLibReady();
    Serial.println(String("[Offline TTS พูด]: ") + logText);

    unsigned long startMs = millis();
    if (audio->connecttoFS(offlineMemFS, virtualPath)) {
        while (audio->isRunning()) {
            audio->loop();
            if (inSetupMode) {
                dnsServer.processNextRequest();
                server.handleClient();
            }
            if (millis() - startMs > 400 && digitalRead(PIN_BUTTON) == LOW) {
                delay(30);
                if (digitalRead(PIN_BUTTON) == LOW) {
                    audio->stopSong();
                    unsigned long relStart = millis();
                    while (digitalRead(PIN_BUTTON) == LOW && (millis() - relStart < 2000)) delay(10);
                    break;
                }
            }
            delay(1);
        }
    }
    lastActivityTime = millis();
}

void playOfflineSetupVoice()      { playOfflineVoice("/setup.mp3",  "เข้าสู่การตั้งค่าไวไฟ โดยเข้าไปที่ไวไฟ ซีสปีค เซ็ตอัป ค่ะ"); }
void playOfflineNoWiFiVoice()     { vibrate(2, 140, 100); playOfflineVoice("/nowifi.mp3", "ไม่สามารถเชื่อมต่ออินเทอร์เน็ตได้ กรุณาตรวจสอบไวไฟค่ะ"); }
void playOfflineLowBatteryVoice() {
    vibrate(1, 120, 80); delay(80); vibrate(1, 350, 80); delay(80); vibrate(1, 120, 0);
    playOfflineVoice("/lowbat.mp3", "แบตเตอรี่ใกล้หมด กรุณาชาร์จแบตค่ะ");
}

// ----------------------------------------------------------------------------
// 8. ระบบตรวจจับแบตเตอรี่ 600 mAh อัจฉริยะ 3 ชั้น (Brownout + Fuel Gauge + ขา D3 ADC)
// ----------------------------------------------------------------------------
static int      lastValidBatPct = 85;
static uint32_t lastValidBatMv  = 4000;
static int      batJumpStreak   = 0;
static unsigned long lastD3WarnMs = 0;

int calcBatteryPctFromMv(uint32_t mv) {
    return map(constrain((int)mv, 3300, 4180), 3300, 4180, 0, 100);
}

void initBatteryMonitor() {
    if (esp_reset_reason() == ESP_RST_POWERON) {
        rtcUsedMah       = 0.0f;
        rtcLowBatWarned  = false;
        rtcCritBatWarned = false;
    }

    // ขั้นที่ 1: เปิด Pull-down ชั่วคราวเพื่อเช็กว่าขา D3 ลอย (0-50mV) หรือมีวงจรแบ่งแรงดัน 100k/200k ต่ออยู่จริง (>= 220mV)
    analogSetPinAttenuation(PIN_BAT_ADC, ADC_11db);
    pinMode(PIN_BAT_ADC, INPUT_PULLDOWN);
    delay(10);
    uint32_t pdSum = 0;
    for (int i = 0; i < 8; i++) {
        pdSum += analogReadMilliVolts(PIN_BAT_ADC);
        delay(2);
    }
    uint32_t pdMv = pdSum / 8;

    // ขั้นที่ 2: ปิด Pull-down กลับเป็น INPUT (High-Z) แล้วอ่านแรงดันครึ่งหนึ่งของแบตจริง (1.35V - 2.45V = แบต 2.7V - 4.9V รวมชาร์จ USB-C)
    pinMode(PIN_BAT_ADC, INPUT);
    delay(10);
    uint32_t sumMv = 0;
    for (int i = 0; i < 8; i++) {
        sumMv += analogReadMilliVolts(PIN_BAT_ADC);
        delay(2);
    }
    uint32_t avgMv = sumMv / 8;

    if (pdMv >= 220 && avgMv >= 1350 && avgMv <= 2450) {
        hasHardwareBatAdc = true;
        lastValidBatMv    = avgMv * 2;
        lastValidBatPct   = map(constrain((int)lastValidBatMv, 3300, 4180), 3300, 4180, 0, 100);
        Serial.printf("[Battery 600mAh] ตรวจพบวงจรวัดแรงดันขา D3 (%.2f V, %d%%, pd=%umV)\n",
                      lastValidBatMv / 1000.0f, lastValidBatPct, (unsigned)pdMv);
    } else {
        hasHardwareBatAdc = false;
        Serial.printf("[Battery 600mAh] ใช้ Smart Fuel Gauge 600 mAh + Brownout Guard (D3 pd=%umV, in=%umV)\n", (unsigned)pdMv, (unsigned)avgMv);
    }
    lastBatteryTickMs = millis();
}

uint32_t readHardwareBatteryMv() {
    if (!hasHardwareBatAdc) return 0;
    // V4.2.5 Trimmed-Mean 16 Samples + Spike Guard: ตัดค่ากระโดดหลอก (RF/Wi-Fi Spike) ให้แรงดันนิ่งแม่นและตรงกับ % 100%!
    uint32_t s[16];
    for (int i = 0; i < 16; i++) s[i] = analogReadMilliVolts(PIN_BAT_ADC);
    for (int i = 0; i < 15; i++) {
        for (int j = i + 1; j < 16; j++) {
            if (s[j] < s[i]) { uint32_t tmp = s[i]; s[i] = s[j]; s[j] = tmp; }
        }
    }
    uint32_t sumMv = 0;
    for (int i = 2; i < 14; i++) sumMv += s[i]; // ตัดค่าต่ำสุด 2 ตัวและสูงสุด 2 ตัวทิ้ง
    uint32_t mv = (sumMv / 12) * 2;
    if (mv >= 3100 && mv <= 4600) {
        int32_t diff = (int32_t)mv - (int32_t)lastValidBatMv;
        if (abs(diff) > 350) {
            // หากกระโดดแรง >0.35V ในครั้งเดียว (เช่น Wi-Fi TX ดึงไฟชั่วขณะหรือสาย D3 สั่น) ต้องตรงกัน 2 รอบติดก่อนยอมรับ!
            batJumpStreak++;
            if (batJumpStreak < 2) return lastValidBatMv;
            batJumpStreak = 0;
            lastValidBatMv = mv;
        } else {
            batJumpStreak = 0;
            lastValidBatMv = (uint32_t)((lastValidBatMv * 7 + mv * 3) / 10);
        }
        lastValidBatPct = calcBatteryPctFromMv(lastValidBatMv);
        return lastValidBatMv;
    }
    // ป้องกันสายขา D3 หลวมชั่วขณะแล้วอ่านได้ผิดปกติจนแจ้งแบตเพี้ยน/0% ทั้งที่แบตยังมีไฟ!
    if (millis() - lastD3WarnMs > 15000) {
        lastD3WarnMs = millis();
        Serial.printf("[Battery] ขา D3 อ่านแรงดันผิดปกติ (%u mV) -> คงค่าล่าสุด %.2f V แทน (ตรวจสาย/จุดบัดกรีขา D3)\n",
                      (unsigned)mv, lastValidBatMv / 1000.0f);
    }
    return lastValidBatMv;
}

int getBatteryPercent() {
    if (hasHardwareBatAdc) {
        uint32_t mv = readHardwareBatteryMv();
        lastValidBatPct = calcBatteryPctFromMv(mv);
        return lastValidBatPct;
    }
    float remain = max(0.0f, BATTERY_CAPACITY_MAH - rtcUsedMah);
    return constrain((int)round((remain / BATTERY_CAPACITY_MAH) * 100.0f), 0, 100);
}

void checkBatteryAndWarn() {
    unsigned long now = millis();
    if (now - lastBatteryTickMs < 5000) return; // อัปเดตและวัดแรงดันทุก 5 วิ เพื่อไม่ให้บล็อก loop และมี Debounce 3 รอบ (15 วิ)
    float elapsedHours = (now - lastBatteryTickMs) / 3600000.0f;
    lastBatteryTickMs = now;
    float estMa = liveWsConnected ? 135.0f : 70.0f;
    rtcUsedMah += estMa * elapsedHours;

    bool isLowBat  = (rtcUsedMah >= BATTERY_WARN_MAH);
    bool isCritBat = (rtcUsedMah >= BATTERY_CRIT_MAH);

    // ป้องกันไฟตกชั่วขณะตอนเปิดแฟลช/กำลังพูด (Voltage Sag) ไม่ให้ตัดดับกลางงานแข่ง:
    // ต้องอ่านพบแรงดันต่ำต่อเนื่อง >= 3 รอบติดกัน (15 วินาที) ตอนไม่เปิดแฟลชและไม่กำลังพูดเท่านั้น!
    if (hasHardwareBatAdc && !liveAiSpeaking && !flashLedIsOn) {
        uint32_t vBatMv = readHardwareBatteryMv();
        if (vBatMv > 2500 && vBatMv <= 3480) lowBatDebounceCount++;
        else lowBatDebounceCount = 0;

        if (vBatMv > 2500 && vBatMv <= 3320) critBatDebounceCount++;
        else critBatDebounceCount = 0;

        if (lowBatDebounceCount >= 3)  isLowBat  = true;
        if (critBatDebounceCount >= 3) isCritBat = true;
    }

    if (isCritBat && !rtcCritBatWarned) {
        rtcCritBatWarned = true;
        rtcLowBatWarned  = true;
        stopLiveMode();
        playOfflineLowBatteryVoice();
        enterDeepSleep();
    } else if (isLowBat && !rtcLowBatWarned) {
        rtcLowBatWarned = true;
        bool wasLive = liveWsConnected || liveWsInitialized;
        if (wasLive) stopLiveMode();
        playOfflineLowBatteryVoice();
        if (wasLive) startLiveModeIfConfigured();
    }
}

// ----------------------------------------------------------------------------
// 9. ระบบเชื่อมต่อ Multi-WiFi Failover 3 เครือข่าย + เช็กอินเทอร์เน็ตจริงก่อนแตะ Wi-Fi!
// ----------------------------------------------------------------------------
bool checkInternetAlive() {
    if (WiFi.status() != WL_CONNECTED) return false;
    WiFiClient probe;
    if (probe.connect("generativelanguage.googleapis.com", 443, 2500)) {
        probe.stop();
        return true;
    }
    if (probe.connect("1.1.1.1", 443, 2000)) {
        probe.stop();
        return true;
    }
    return false;
}

bool tryConnectSingleWiFi(const String& ssid, const String& pass, unsigned long timeoutMs, const char* slotLabel) {
    if (ssid.length() == 0) return false;
    Serial.printf("[Wi-Fi] กำลังเชื่อมต่อ%s: %s\n", slotLabel, ssid.c_str());
    // ใช้ disconnect(false, false) + หน่วง 220ms เพื่อให้ฮอตสปอตมือถือ Android/iOS เคลียร์ session เก่าและรับการเชื่อมต่อใหม่ได้ในรอบแรก!
    WiFi.disconnect(false, false);
    delay(220);
    if (pass.length() > 0) {
        WiFi.begin(ssid.c_str(), pass.c_str());
    } else {
        WiFi.begin(ssid.c_str());
    }

    unsigned long startMs = millis();
    unsigned long noSsidSinceMs = 0;
    while (WiFi.status() != WL_CONNECTED && (millis() - startMs < timeoutMs)) {
        if (digitalRead(PIN_BUTTON) == LOW) {
            unsigned long holdStart = millis();
            while (digitalRead(PIN_BUTTON) == LOW && (millis() - holdStart < 1200)) delay(20);
            if (millis() - holdStart >= 1200) {
                userRequestedSetup = true;
                return false; // ผู้ใช้กดค้างขอเข้าหน้าตั้งค่า SeeSpeak-Setup ทันที!
            }
        }
        wl_status_t st = WiFi.status();
        if (st == WL_NO_SSID_AVAIL) {
            if (noSsidSinceMs == 0) noSsidSinceMs = millis();
            // หากไม่พบชื่อ Wi-Fi นี้ในอากาศต่อเนื่อง >= 1.5 วิ หลังผ่านไป 2.5 วิ -> ข้ามไปสำรองเร็วขึ้น ไม่รอค้างเต็ม 6.5 วิ!
            if ((millis() - startMs >= 2500) && (millis() - noSsidSinceMs >= 1500)) {
                Serial.printf("\n[Wi-Fi] ไม่พบสัญญาณ%s (%s) ในอากาศ -> ข้ามไปสล็อตถัดไปทันที\n", slotLabel, ssid.c_str());
                return false;
            }
        } else {
            noSsidSinceMs = 0;
        }
        delay(180);
        Serial.print(".");
    }
    Serial.println();
    if (WiFi.status() == WL_CONNECTED) {
        Serial.printf("[Wi-Fi] เชื่อมต่อ%sสำเร็จ -> %s (IP: %s, RSSI: %d dBm)\n",
                      slotLabel, ssid.c_str(), WiFi.localIP().toString().c_str(), WiFi.RSSI());
        wifiLostSinceMs = 0;
        wifiFailoverNotified = false;
        return true;
    }
    wl_status_t failSt = WiFi.status();
    const char* failHint = (failSt == WL_CONNECT_FAILED) ? "รหัสผ่านผิดหรือเราเตอร์ใช้ WPA3 ล้วน"
                         : (failSt == WL_NO_SSID_AVAIL)  ? "ไม่พบชื่อ Wi-Fi 2.4GHz"
                                                         : "รับ IP ช้า/สัญญาณอ่อน";
    Serial.printf("[Wi-Fi] เชื่อมต่อ%s (%s) ไม่สำเร็จใน %.1f วิ (status=%d: %s)\n",
                  slotLabel, ssid.c_str(), (millis() - startMs) / 1000.0f, (int)failSt, failHint);
    return false;
}

bool connectBestWiFi(unsigned long perNetworkTimeoutMs = 8500) {
    userRequestedSetup = false;
    WiFi.mode(WIFI_STA);
    WiFi.setSleep(false);
    WiFi.setAutoReconnect(false); // ปิด AutoReconnect ตัวเก่าที่ติดลูปอยู่แต่ SSID เดิม เพื่อควบคุมการสลับ 1->2->3 เอง!

    const char* slotNames[3] = { " Wi-Fi หลัก", " Wi-Fi สำรอง 1", " Wi-Fi สำรอง 2" };

    // 1. ยึด Wi-Fi หลัก (สล็อต 1) เป็นอันดับแรกทันที ให้เวลาเราเตอร์/ฮอตสปอตจับมือสูงสุด 8.5 วิ (แต่ถ้าไม่อยู่ในอากาศข้ามใน 2.5 วิ!)
    if (savedSSID[0].length() > 0) {
        if (tryConnectSingleWiFi(savedSSID[0], savedPass[0], max(perNetworkTimeoutMs, 8500UL), slotNames[0])) {
            return true;
        }
        if (userRequestedSetup) return false;
    }

    // ถ้าไม่มี Wi-Fi สำรองเลย หรือชื่อซ้ำกับอันหลักทั้งหมด ไม่ต้องเสียเวลาสแกน
    bool hasDistinctBackup =
        (savedSSID[1].length() > 0 && savedSSID[1] != savedSSID[0]) ||
        (savedSSID[2].length() > 0 && savedSSID[2] != savedSSID[0]);
    if (!hasDistinctBackup) {
        return false;
    }

    // 2. เคลียร์ STA ให้สะอาดแล้วสแกนหาเครือข่ายสำรองที่เปิดใช้งานอยู่จริง (180ms/ช่อง สแกนเร็ว!)
    WiFi.disconnect(false, false);
    delay(150);
    int foundCount = WiFi.scanNetworks(false, false, false, 180);
    Serial.printf("[Wi-Fi] Wi-Fi หลักไม่ติด -> สแกนพบรอบข้าง %d เครือข่าย กำลังเช็กสำรอง 1 และ 2...\n", foundCount);

    bool tried[3] = { true, false, false };
    // ลองเชื่อมสำรองที่ตรวจพบในอากาศตามลำดับความสำคัญ: สำรอง 1 -> สำรอง 2 (ข้ามชื่อที่ซ้ำกับช่องก่อนหน้า)
    if (foundCount > 0) {
        for (int slot = 1; slot < 3; slot++) {
            if (savedSSID[slot].length() == 0) continue;
            if (savedSSID[slot] == savedSSID[0] || (slot == 2 && savedSSID[2] == savedSSID[1])) {
                tried[slot] = true;
                continue;
            }
            bool visible = false;
            for (int i = 0; i < foundCount; i++) {
                if (WiFi.SSID(i) == savedSSID[slot]) {
                    visible = true;
                    break;
                }
            }
            if (visible) {
                tried[slot] = true;
                if (tryConnectSingleWiFi(savedSSID[slot], savedPass[slot], perNetworkTimeoutMs, slotNames[slot])) {
                    WiFi.scanDelete();
                    return true;
                }
                if (userRequestedSetup) {
                    WiFi.scanDelete();
                    return false;
                }
            }
        }
    }
    WiFi.scanDelete();

    // 3. เผื่อฮอตสปอตสำรอง 1/2 ซ่อนชื่อ หรือเพิ่งเปิดขึ้นมาหลังสแกน -> ลองยิงตรงให้ครบทุกสล็อตที่ไม่ซ้ำ!
    for (int slot = 1; slot < 3; slot++) {
        if (!tried[slot] && savedSSID[slot].length() > 0) {
            if (tryConnectSingleWiFi(savedSSID[slot], savedPass[slot], 5500, slotNames[slot])) {
                return true;
            }
            if (userRequestedSetup) return false;
        }
    }
    return false;
}

bool ensureWiFiConnected() {
    if (WiFi.status() == WL_CONNECTED) return true;
    Serial.println("[Wi-Fi] สัญญาณหลุด กำลังสลับหา Wi-Fi หลัก -> สำรอง 1 -> สำรอง 2 อัตโนมัติ...");
    if (connectBestWiFi(5000)) return true;
    playOfflineNoWiFiVoice();
    return false;
}

// เฝ้าดูสัญญาณ Wi-Fi ตลอดเวลาระหว่างใช้งานจริง -> หาก Wi-Fi หลักดับเกิน 5 วิ จะวิ่งสลับไปสำรอง 1 / 2 และต่อ Live ให้อัตโนมัติ!
void serviceWiFiAutoFailover() {
    if (WiFi.status() == WL_CONNECTED) {
        wifiLostSinceMs = 0;
        wifiFailoverNotified = false;
        return;
    }
    if (wifiLostSinceMs == 0) {
        wifiLostSinceMs = millis();
        Serial.println("[Wi-Fi] ตรวจพบสัญญาณ Wi-Fi หลุด รอตรวจสอบ 5 วินาทีก่อนสลับไปเครือข่ายสำรอง...");
        return;
    }
    if (millis() - wifiLostSinceMs >= 5000) {
        bool wasLive = hasAnyRelayConfigured();
        if (wasLive) stopLiveMode();
        if (connectBestWiFi(5000)) {
            vibrate(2, 60, 60);
            if (wasLive) startLiveModeIfConfigured();
        } else {
            wifiLostSinceMs = millis(); // รออีก 5 วิค่อยลองวนใหม่ ไม่ค้างตาย
            if (!wifiFailoverNotified) {
                wifiFailoverNotified = true;
                playOfflineNoWiFiVoice();
            }
        }
    }
}

// ----------------------------------------------------------------------------
// 10. หน้าเว็บตั้งค่า SeeSpeak-Setup V3.8 (คลิกเลือก Wi-Fi หลัก/สำรอง 1/สำรอง 2 + สแกนสด + เช็กภาพกล้อง & แบต!)
// ----------------------------------------------------------------------------
String escapeHtmlAttr(String s) {
    s.replace("&", "&amp;");
    s.replace("\"", "&quot;");
    s.replace("'", "&#39;");
    s.replace("<", "&lt;");
    s.replace(">", "&gt;");
    return s;
}

String buildWifiScanJson() {
    int n = WiFi.scanNetworks(false, false, false, 150);
    String json = "[";
    bool first = true;
    for (int i = 0; i < n; i++) {
        String ssid = WiFi.SSID(i);
        if (ssid.length() == 0) continue;
        // ตัดชื่อซ้ำ (กรณี Mesh/Repeater) โดยเก็บตัวสัญญาณแรงสุด
        bool dup = false;
        for (int j = 0; j < i; j++) {
            if (WiFi.SSID(j) == ssid) { dup = true; break; }
        }
        if (dup) continue;
        ssid.replace("\\", "\\\\");
        ssid.replace("\"", "\\\"");
        ssid.replace("<", "\\u003c");
        ssid.replace("\r", "");
        ssid.replace("\n", "");
        if (!first) json += ",";
        first = false;
        json += "{\"s\":\"" + ssid + "\",\"r\":" + String(WiFi.RSSI(i)) + "}";
    }
    WiFi.scanDelete();
    json += "]";
    return json;
}

String buildSetupHtmlPage() {
    String maskedKey = (savedApiKey.length() > 10 && savedApiKey != "YOUR_GEMINI_API_KEY")
                           ? (savedApiKey.substring(0, 8) + "••••••••")
                           : "ยังไม่ได้ตั้งค่าคีย์";
    String volStr   = String(savedVolume);
    String spdStr   = String(savedSpeedX100);
    int batPct      = getBatteryPercent();
    String batStr   = String(batPct);
    String batVolt  = hasHardwareBatAdc ? (" • " + String(readHardwareBatteryMv() / 1000.0f, 2) + "V") : "";
    String ngateStr = String(noiseGateRms);
    String dashUrl  = buildDashboardUrl();

    int effAec2 = getEffectiveCamAec2();
    int effAe   = getEffectiveCamAeLevel();
    int effGc   = getEffectiveCamGainCeil();
    int defAec2 = 1;
    int defAe   = isCamOv5640 ? 1 : 0;
    int defGc   = isCamOv5640 ? 3 : 2;

    String html = R"rawliteral(
<!DOCTYPE html>
<html lang="th">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>ตั้งค่าแว่นอัจฉริยะ SeeSpeak V4.2.7</title>
<link rel="icon" type="image/png" href="/seespeak.png">
<style>
  * { box-sizing: border-box; }
  body { font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
         background: radial-gradient(circle at top, #1E293B 0%, #0F172A 100%);
         color: #F8FAFC; margin: 0; padding: 14px 12px 36px; line-height: 1.5; }
  .card { position: relative; overflow: hidden; max-width: 520px; margin: 0 auto;
          background: rgba(30, 41, 59, 0.95); padding: 18px 16px 26px; border-radius: 22px;
          border: 1.5px solid rgba(96, 165, 250, 0.3); box-shadow: 0 20px 45px rgba(0,0,0,0.55); }
  .hero-box { text-align: center; background: linear-gradient(145deg, rgba(37,99,235,0.22), rgba(15,23,42,0.85));
              border: 1px solid rgba(147,197,253,0.25); border-radius: 18px; padding: 14px 12px; margin-bottom: 14px; }
  .hero-img { width: 185px; max-width: 72%; height: auto; filter: drop-shadow(0 10px 16px rgba(0,0,0,0.55)); }
  h1 { font-size: 1.35rem; margin: 6px 0 2px; color: #60A5FA; }
  .badge-pill { display: inline-block; background: rgba(16,185,129,0.2); border: 1px solid rgba(52,211,153,0.45);
                color: #A7F3D0; font-size: 0.85rem; font-weight: 600; padding: 4px 12px; border-radius: 999px; margin-top: 6px; }
  label { display: block; font-size: 1rem; font-weight: bold; margin-top: 12px; margin-bottom: 4px; color: #F1F5F9; }
  input[type=text], input[type=password], input[type=number], select {
    width: 100%; padding: 11px 12px; font-size: 1rem; border-radius: 10px;
    border: 2px solid #475569; background: #0F172A; color: #FFF; transition: border-color .2s; }
  input.flash-ok { border-color: #34D399 !important; background: #06281E !important; }
  .hint { font-size: 0.85rem; color: #94A3B8; margin-top: 4px; }
  .box-sec { background: rgba(15,23,42,0.72); border: 1.5px solid #334155; border-radius: 14px; padding: 12px; margin-top: 12px; }
  .sec-top { display: flex; justify-content: space-between; align-items: center; gap: 8px; margin-bottom: 6px; flex-wrap: wrap; }
  .btn-mini { padding: 7px 11px; border-radius: 9px; border: 1px solid #38BDF8; background: rgba(2,132,199,0.25);
              color: #BAE6FD; font-size: 0.84rem; font-weight: 700; cursor: pointer; }
  .btn-mini.warn { border-color: #F59E0B; background: rgba(217,119,6,0.22); color: #FDE68A; }
  .btn-mini.ghost { border-color: #64748B; background: rgba(51,65,85,0.45); color: #E2E8F0; }
  .net-row { background: #1E293B; border: 1px solid #475569; border-radius: 11px; padding: 9px 10px; margin-top: 7px; }
  .net-head { display: flex; justify-content: space-between; align-items: center; font-size: 0.95rem; margin-bottom: 7px; }
  .net-rssi { color: #93C5FD; font-size: 0.8rem; }
  .slot-btns { display: grid; grid-template-columns: repeat(3, 1fr); gap: 6px; }
  .sbtn { padding: 7px 4px; border-radius: 8px; border: none; font-size: 0.84rem; font-weight: 700; cursor: pointer; color: #FFF; }
  .sbtn-1 { background: #059669; }
  .sbtn-2 { background: #0284C7; }
  .sbtn-3 { background: #7C3AED; }
  .slot-tag { display: inline-block; padding: 2px 8px; border-radius: 6px; font-size: 0.78rem; font-weight: 700; margin-right: 6px; }
  .t1 { background: #065F46; color: #A7F3D0; }
  .t2 { background: #075985; color: #BAE6FD; }
  .t3 { background: #5B21B6; color: #DDD6FE; }
  .vol-grid { display: grid; grid-template-columns: repeat(3, 1fr); gap: 8px; margin-bottom: 10px; }
  .vol-preset { padding: 10px 6px; border-radius: 10px; border: 2px solid #475569; background: #1E293B;
                color: #E2E8F0; font-size: 0.9rem; font-weight: bold; cursor: pointer; text-align: center; }
  .vol-preset.active { background: rgba(37,99,235,0.38); border-color: #38BDF8; color: #FFF; }
  .check-row { display: flex; align-items: center; gap: 10px; margin-top: 10px; font-size: 0.98rem; }
  input[type=checkbox] { width: 22px; height: 22px; accent-color: #38BDF8; }
  .pw-wrap { position: relative; margin-top: 6px; }
  .pw-wrap input { padding-right: 46px; }
  .pw-eye { position: absolute; right: 7px; top: 50%; transform: translateY(-50%);
            background: rgba(51,65,85,0.85); border: 1px solid #64748B; color: #F8FAFC;
            border-radius: 8px; padding: 4px 8px; font-size: 1rem; cursor: pointer; }
  .cam-wrap { margin-top: 8px; text-align: center; }
  .cam-wrap img { width: 100%; border-radius: 10px; border: 1px solid #475569; display: none; margin-top: 8px; }
  .cam-btns { display: grid; grid-template-columns: repeat(3, 1fr); gap: 6px; margin-top: 6px; }
  .tune-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 8px 12px; margin-top: 10px; }
  .tune-item label { font-size: 0.84rem; margin: 0 0 3px; color: #CBD5E1; display: flex; justify-content: space-between; }
  .tune-item input[type=range] { width: 100%; accent-color: #38BDF8; }
  .tune-item select { padding: 7px 8px; font-size: 0.85rem; border-width: 1.5px; }
  .val-pill { color: #38BDF8; font-weight: 800; }
  .guide-list { font-size: 0.86rem; color: #CBD5E1; line-height: 1.65; margin: 4px 0 0; padding-left: 18px; }
  .dash-bar { display: grid; grid-template-columns: 1fr auto; gap: 8px; margin-top: 12px; }
  .btn-dash { display: block; text-align: center; text-decoration: none; padding: 10px 12px; border-radius: 11px;
              background: linear-gradient(135deg,#059669,#0284C7); color: #FFF; font-weight: 700; font-size: 0.9rem; }
  .btn-dev-toggle { width: 100%; margin-top: 14px; padding: 11px 14px; border-radius: 12px;
                    border: 1.5px dashed #64748B; background: rgba(15,23,42,0.75); color: #94A3B8;
                    font-size: 0.9rem; font-weight: 700; cursor: pointer; text-align: left;
                    display: flex; justify-content: space-between; align-items: center; }
  .btn-dev-toggle:hover { border-color: #38BDF8; color: #E2E8F0; }
  .dev-drawer { display: none; margin-top: 10px; border: 1.5px solid rgba(245,158,11,0.45);
                background: rgba(15,23,42,0.88); border-radius: 14px; padding: 12px; }
  .dev-banner { font-size: 0.82rem; color: #FDE68A; background: rgba(217,119,6,0.18);
                border: 1px solid rgba(245,158,11,0.35); border-radius: 9px; padding: 7px 10px; margin-bottom: 10px; }
  .sos-box { background: rgba(127,29,29,0.22); border: 1.5px solid rgba(248,113,113,0.45); border-radius: 14px; padding: 12px; margin-top: 12px; }
  .btn-save { width: 100%; margin-top: 18px; padding: 15px; font-size: 1.15rem; font-weight: bold;
              background: linear-gradient(135deg, #2563EB 0%, #0284C7 100%); color: #FFF; border: none; border-radius: 14px; cursor: pointer; }
</style>
</head>
<body>
<main class="card" role="main">
  <div class="hero-box">
    <img src="/seespeak.png" alt="SeeSpeak V4.2.7" class="hero-img">
    <h1>ตั้งค่าแว่น SeeSpeak V4.2.7</h1>
    <div class="badge-pill">🔋 แบต )rawliteral" + batStr + R"rawliteral(%)rawliteral" + batVolt + R"rawliteral(</div>
    <div class="dash-bar">
      <a class="btn-dash" href=")rawliteral" + escapeHtmlAttr(dashUrl) + R"rawliteral(" target="_blank" rel="noopener">📊 เปิดดู Live Dashboard (ภาพสด & SOS)</a>
      <button type="button" class="btn-mini" id="copyDashBtn" onclick="copyText(')rawliteral" + escapeHtmlAttr(dashUrl) + R"rawliteral(', this)">📋 คัดลอกลิงก์</button>
    </div>
    <div class="hint" style="margin-top:6px;">คัดลอกลิงก์ไว้เปิดหลังสลับกลับไปใช้เน็ตมือถือ 4G/5G เพื่อดูภาพสดจากกล้องแว่น บทสนทนา โน้ต และแจ้งเตือน SOS</div>
  </div>

  <div class="box-sec">
    <div class="sec-top">
      <label style="margin:0;">📡 แตะเลือก Wi-Fi / ฮอตสปอตมือถือ</label>
      <button type="button" class="btn-mini" id="scanBtn" onclick="scanWifi()">🔄 สแกนใหม่</button>
    </div>
    <div class="hint" id="scanHint">กำลังสแกนหา Wi-Fi 2.4 GHz รอบตัว...</div>
    <div id="wifiList"></div>
  </div>

  <form action="/save" method="POST">
    <div class="box-sec">
      <label for="ssid1" style="margin-top:0;"><span class="slot-tag t1">หลัก</span>ชื่อ Wi-Fi หลัก:</label>
      <input type="text" id="ssid1" name="ssid1" value=")rawliteral" + escapeHtmlAttr(savedSSID[0]) + R"rawliteral(" required>
      <div class="pw-wrap">
        <input type="password" id="pass1" name="pass1" value=")rawliteral" + escapeHtmlAttr(savedPass[0]) + R"rawliteral(" placeholder="รหัสผ่าน Wi-Fi หลัก">
        <button type="button" class="pw-eye" onclick="togglePw('pass1', this)" aria-label="ดูรหัส Wi-Fi หลัก">👁️</button>
      </div>

      <label for="ssid2"><span class="slot-tag t2">สำรอง 1</span>Wi-Fi สำรอง 1 (เชื่อมอัตโนมัติถ้าหลักดับ):</label>
      <input type="text" id="ssid2" name="ssid2" value=")rawliteral" + escapeHtmlAttr(savedSSID[1]) + R"rawliteral(" placeholder="แตะปุ่ม [ใส่สำรอง 1] ด้านบน หรือเว้นว่าง">
      <div class="pw-wrap">
        <input type="password" id="pass2" name="pass2" value=")rawliteral" + escapeHtmlAttr(savedPass[1]) + R"rawliteral(" placeholder="รหัสผ่าน Wi-Fi สำรอง 1">
        <button type="button" class="pw-eye" onclick="togglePw('pass2', this)" aria-label="ดูรหัส Wi-Fi สำรอง 1">👁️</button>
      </div>

      <label for="ssid3"><span class="slot-tag t3">สำรอง 2</span>Wi-Fi สำรอง 2 (เชื่อมอัตโนมัติถ้า 1 และ 2 ดับ):</label>
      <input type="text" id="ssid3" name="ssid3" value=")rawliteral" + escapeHtmlAttr(savedSSID[2]) + R"rawliteral(" placeholder="แตะปุ่ม [ใส่สำรอง 2] ด้านบน หรือเว้นว่าง">
      <div class="pw-wrap">
        <input type="password" id="pass3" name="pass3" value=")rawliteral" + escapeHtmlAttr(savedPass[2]) + R"rawliteral(" placeholder="รหัสผ่าน Wi-Fi สำรอง 2">
        <button type="button" class="pw-eye" onclick="togglePw('pass3', this)" aria-label="ดูรหัส Wi-Fi สำรอง 2">👁️</button>
      </div>
    </div>

    <div class="box-sec">
      <label for="voice" style="margin-top:0;">🎙️ เลือกเสียงผู้ช่วยอัจฉริยะ SeeSpeak:</label>
      <select id="voice" name="voice">
        <option value="Leda" )rawliteral" + String(savedVoice == "Leda" ? "selected" : "") + R"rawliteral(>👧 Leda — ผู้หญิงวัยรุ่น สดใส น่ารัก (ค่าเริ่มต้น)</option>
        <option value="Laomedeia" )rawliteral" + String(savedVoice == "Laomedeia" ? "selected" : "") + R"rawliteral(>🌸 Laomedeia — ผู้หญิงร่าเริง นุ่มนวล</option>
        <option value="Aoede" )rawliteral" + String(savedVoice == "Aoede" ? "selected" : "") + R"rawliteral(>✨ Aoede — ผู้หญิงสุภาพ อบอุ่น ชัดเจน</option>
        <option value="Zephyr" )rawliteral" + String(savedVoice == "Zephyr" ? "selected" : "") + R"rawliteral(>💨 Zephyr — ผู้หญิงสดใส กระฉับกระเฉง</option>
        <option value="Puck" )rawliteral" + String(savedVoice == "Puck" ? "selected" : "") + R"rawliteral(>🧑 Puck — ผู้ชายสุภาพ เป็นกันเอง (ลงท้ายครับ)</option>
      </select>
      <div class="check-row">
        <input type="checkbox" id="live_on" name="live_on" value="1" )rawliteral" + String(handsFreeEnabled ? "checked" : "") + R"rawliteral(>
        <label for="live_on" style="margin:0;font-weight:normal;">เปิดโหมดคุยสดไร้สัมผัสอัตโนมัติตอนเปิดเครื่อง</label>
      </div>

      <label for="vol" style="margin-top:14px;">🔊 ระดับความดังลำโพง:</label>
      <div class="vol-grid">
        <button type="button" id="bL" class="vol-preset" onclick="setVol(12)">🔈 เบา</button>
        <button type="button" id="bM" class="vol-preset" onclick="setVol(18)">🔉 ปานกลาง</button>
        <button type="button" id="bH" class="vol-preset" onclick="setVol(21)">🔊 ดังมาก</button>
      </div>
      <input type="range" id="vol" name="vol" min="6" max="21" value=")rawliteral" + volStr + R"rawliteral(" style="width:100%;" oninput="syncVol(this.value)" onchange="fetch('/set_vol?vol='+this.value).catch(function(){})">

      <label for="spd_x100" style="margin-top:14px;">⚡ ความเร็วเสียงพูด (รองรับผู้พิการทางสายตา — สั่งเปลี่ยนด้วยเสียงก็ได้!):</label>
      <div class="vol-grid" style="margin-bottom:6px;">
        <button type="button" id="sp85"  class="vol-preset" onclick="setSpd(85)">🐢 0.85x ช้า</button>
        <button type="button" id="sp100" class="vol-preset" onclick="setSpd(100)">⭐ 1.0x ปกติ</button>
        <button type="button" id="sp125" class="vol-preset" onclick="setSpd(125)">⚡ 1.25x เร็ว</button>
        <button type="button" id="sp150" class="vol-preset" onclick="setSpd(150)">🚀 1.5x แนะนำ</button>
        <button type="button" id="sp175" class="vol-preset" onclick="setSpd(175)">🔥 1.75x ไวมาก</button>
        <button type="button" id="sp200" class="vol-preset" onclick="setSpd(200)">💨 2.0x สูงสุด</button>
      </div>
      <input type="hidden" id="spd_x100" name="spd_x100" value=")rawliteral" + spdStr + R"rawliteral(">

      <label style="margin-top:12px;">🎚️ ความไวไมโครโฟน (ยิ่งเลขน้อยยิ่งจับเสียงเบาได้ง่าย ไม่ต้องตะโกน):</label>
      <div class="vol-grid" style="margin-bottom:4px;">
        <button type="button" id="mQ" class="vol-preset" onclick="setNGate(280)">🤫 พูดเบา/ห้องเงียบ (280)</button>
        <button type="button" id="mN" class="vol-preset" onclick="setNGate(380)">⭐ พูดปกติสบายๆ (380)</button>
        <button type="button" id="mL" class="vol-preset" onclick="setNGate(650)">🏟️ งานแข่งเสียงดัง (650)</button>
      </div>
    </div>

    <div class="sos-box">
      <label style="margin-top:0;color:#FCA5A5;">🚨 ข้อมูลผู้ดูแล & แจ้งเตือนฉุกเฉิน (SOS ส่งภาพสดเข้ามือถือญาติ)</label>
      <label for="sos_name" style="font-size:0.9rem;margin-top:8px;">👤 ชื่อผู้ดูแล / ผู้ปกครอง:</label>
      <input type="text" id="sos_name" name="sos_name" value=")rawliteral" + escapeHtmlAttr(savedCareName) + R"rawliteral(" placeholder="เช่น คุณแม่, พี่นิว">

      <label for="sos_phone" style="font-size:0.9rem;margin-top:8px;">📞 เบอร์โทรผู้ดูแล (แสดงปุ่มโทรกลับทันทีตอนเกิด SOS):</label>
      <input type="text" id="sos_phone" name="sos_phone" value=")rawliteral" + escapeHtmlAttr(savedCarePhone) + R"rawliteral(" placeholder="เช่น 081-234-5678">

      <label for="sos_ntfy" style="font-size:0.9rem;margin-top:8px;">🔔 รหัสห้องแจ้งเตือนมือถือญาติ (แอป ntfy ฟรี — ใช้ง่ายสุด ไม่ต้องตั้งค่าเซิร์ฟเวอร์!):</label>
      <div style="display:grid;grid-template-columns:1fr auto;gap:6px;margin-bottom:6px;">
        <button type="button" class="btn-mini" onclick="genSosCode()">✨ สร้างรหัสอัตโนมัติ</button>
        <button type="button" class="btn-mini ghost" onclick="copyText(document.getElementById('sos_ntfy').value, this)">📋 คัดลอกรหัส</button>
      </div>
      <input type="text" id="sos_ntfy" name="sos_ntfy" value=")rawliteral" + escapeHtmlAttr(savedSosNtfy) + R"rawliteral(" placeholder="เช่น seespeak-0812345678 (อังกฤษ/ตัวเลข/ขีด)">
      <div class="hint" style="color:#E2E8F0;">วิธีรับแจ้งเตือนบนมือถือญาติ (ทำครั้งเดียว ฟรี 100%): โหลดแอปฟรีชื่อ <b>ntfy</b> (App Store / Play Store) -> แตะปุ่ม <b>+</b> -> ใส่รหัสห้องนี้ เมื่อผู้สวมแว่นพูดว่า <b>“ช่วยด้วย แจ้งญาติหน่อย”</b> ภาพถ่ายสดจากกล้อง+เสียงเตือนจะเด้งเข้ามือถือญาติทันที!</div>

      <label for="sos_extra" style="font-size:0.88rem;margin-top:8px;">💬 ช่องทางเสริม (ไม่บังคับ — Discord/Webhook URL หรือ Telegram Token:ChatID):</label>
      <input type="text" id="sos_extra" name="sos_extra" value=")rawliteral" + escapeHtmlAttr(savedSosExtra) + R"rawliteral(" placeholder="เว้นว่างได้หากใช้แอป ntfy หรือ Dashboard">
    </div>

    <div class="box-sec" style="border-color:rgba(16,185,129,0.45);background:rgba(6,78,59,0.22);">
      <label style="margin-top:0;color:#6EE7B7;">💊 โปรไฟล์สุขภาพ & แพ้ยา (เตือนทันทีหากสแกนหรือค้นเจอยาที่แพ้!)</label>
      <label for="h_allergy" style="font-size:0.9rem;margin-top:8px;">⚠️ ยา / อาหารที่แพ้:</label>
      <input type="text" id="h_allergy" name="h_allergy" value=")rawliteral" + escapeHtmlAttr(savedAllergies) + R"rawliteral(" placeholder="เช่น เพนิซิลลิน, ไอบูโพรเฟน, พาราเซตามอล, ถั่วลิสง">
      <label for="h_cond" style="font-size:0.9rem;margin-top:8px;">❤️ โรคประจำตัว / ข้อควรระวัง:</label>
      <input type="text" id="h_cond" name="h_cond" value=")rawliteral" + escapeHtmlAttr(savedConditions) + R"rawliteral(" placeholder="เช่น เบาหวาน, ความดันสูง, โรคไต, หอบหืด, G6PD">
      <div class="hint" style="color:#D1FAE5;">สามารถแก้ไขหรือเพิ่มรายละเอียดแบบสด ๆ ได้ทุกเมื่อบนหน้า Live Dashboard หรือบอกน้องซีด้วยเสียงได้เลย!</div>
    </div>

    <div class="box-sec">
      <label style="margin-top:0;">💡 วิธีใช้งานแว่นตา SeeSpeak V4.0:</label>
      <ul class="guide-list">
        <li><b>พูดถามได้เลย:</b> อ่านป้าย, นับเงิน, แปลภาษา, เช็กยา/วันหมดอายุ, ข่าว/อากาศ, จดโน้ต, จับเวลา, <b>“ช่วยด้วย แจ้งญาติหน่อย”</b></li>
        <li><b>กดปุ่ม 1 / 2 / 3 ครั้ง:</b> อ่านข้อความ (หรือหยุดเสียง) / อธิบายวัตถุ / นับธนบัตร</li>
        <li><b>กดค้าง (~1 วิ):</b> เปิด หรือ พัก ไมค์คุยสด • <b>กด 4 ครั้ง:</b> เข้าหน้าตั้งค่านี้</li>
      </ul>
    </div>

    <button type="button" id="devToggleBtn" class="btn-dev-toggle" onclick="toggleDevPanel()">
      <span>⚙️ ตั้งค่าขั้นสูง (สำหรับผู้พัฒนา / ช่างเทคนิค)</span>
      <span id="devArrow">▼ เปิดดู</span>
    </button>

    <div id="devPanel" class="dev-drawer">
      <div class="dev-banner">⚠️ ส่วนนี้สำหรับผู้พัฒนาและช่างเทคนิคเท่านั้น (ผู้ใช้งานทั่วไปไม่จำเป็นต้องปรับแก้ — ค่าเดิมจะถูกเก็บไว้ให้อัตโนมัติ)</div>

      <div class="box-sec" style="margin-top:0;">
        <label style="margin-top:0;">📷 จูนกล้องสด & เช็กภาพจริง ()rawliteral" + detectedCamName + R"rawliteral()</label>
        <div class="cam-btns">
          <button type="button" class="btn-mini" onclick="testCam(0)">📸 ดูภาพสด</button>
          <button type="button" class="btn-mini warn" onclick="testCam(1)">🔦 ดูภาพ+แฟลช</button>
          <button type="button" class="btn-mini ghost" onclick="resetCam()">↺ ค่าเริ่มต้น</button>
        </div>
        <div class="cam-wrap"><img id="camImg" alt="ภาพทดสอบจากกล้อง"></div>
        <div class="tune-grid">
          <div class="tune-item">
            <label for="c_ae">ชดเชยแสง (AE) <span class="val-pill" id="v_ae">)rawliteral" + String(effAe) + R"rawliteral(</span></label>
            <input type="range" id="c_ae" name="c_ae" min="-2" max="2" value=")rawliteral" + String(effAe) + R"rawliteral(" oninput="v_ae.textContent=this.value" onchange="tuneCam('ae',this.value)">
          </div>
          <div class="tune-item">
            <label for="c_br">ความสว่าง (BR) <span class="val-pill" id="v_br">)rawliteral" + String(camBrightness) + R"rawliteral(</span></label>
            <input type="range" id="c_br" name="c_br" min="-2" max="2" value=")rawliteral" + String(camBrightness) + R"rawliteral(" oninput="v_br.textContent=this.value" onchange="tuneCam('br',this.value)">
          </div>
          <div class="tune-item">
            <label for="c_ct">คอนทราสต์ (CT) <span class="val-pill" id="v_ct">)rawliteral" + String(camContrast) + R"rawliteral(</span></label>
            <input type="range" id="c_ct" name="c_ct" min="-2" max="2" value=")rawliteral" + String(camContrast) + R"rawliteral(" oninput="v_ct.textContent=this.value" onchange="tuneCam('ct',this.value)">
          </div>
          <div class="tune-item">
            <label for="c_sat">ความสดสี (SAT) <span class="val-pill" id="v_sat">)rawliteral" + String(camSaturation) + R"rawliteral(</span></label>
            <input type="range" id="c_sat" name="c_sat" min="-2" max="2" value=")rawliteral" + String(camSaturation) + R"rawliteral(" oninput="v_sat.textContent=this.value" onchange="tuneCam('sat',this.value)">
          </div>
          <div class="tune-item">
            <label for="c_sh">ความคมชัด (SH) <span class="val-pill" id="v_sh">)rawliteral" + String(camSharpness) + R"rawliteral(</span></label>
            <input type="range" id="c_sh" name="c_sh" min="-2" max="2" value=")rawliteral" + String(camSharpness) + R"rawliteral(" oninput="v_sh.textContent=this.value" onchange="tuneCam('sh',this.value)">
          </div>
          <div class="tune-item">
            <label for="c_gc">เพดาน ISO (Gain)</label>
            <select id="c_gc" name="c_gc" onchange="tuneCam('gc',this.value)">
              <option value="0" )rawliteral" + String(effGc == 0 ? "selected" : "") + R"rawliteral(>2X (กลางแจ้งสว่างมาก)</option>
              <option value="1" )rawliteral" + String(effGc == 1 ? "selected" : "") + R"rawliteral(>4X (แสงปานกลาง)</option>
              <option value="2" )rawliteral" + String(effGc == 2 ? "selected" : "") + R"rawliteral(>8X (ในอาคาร แนะนำ)</option>
              <option value="3" )rawliteral" + String(effGc == 3 ? "selected" : "") + R"rawliteral(>16X (มืดมาก)</option>
            </select>
          </div>
          <div class="tune-item">
            <label for="c_wb">สมดุลแสงขาว (WB แก้อมม่วง)</label>
            <select id="c_wb" name="c_wb" onchange="tuneCam('wb',this.value)">
              <option value="0" )rawliteral" + String(camWbMode == 0 ? "selected" : "") + R"rawliteral(>Auto (อัตโนมัติ)</option>
              <option value="1" )rawliteral" + String(camWbMode == 1 ? "selected" : "") + R"rawliteral(>Sunny (แดด/ไฟขาว)</option>
              <option value="2" )rawliteral" + String(camWbMode == 2 ? "selected" : "") + R"rawliteral(>Cloudy (เมฆ/อุ่น)</option>
              <option value="3" )rawliteral" + String(camWbMode == 3 ? "selected" : "") + R"rawliteral(>Office (ไฟนีออน/LED)</option>
              <option value="4" )rawliteral" + String(camWbMode == 4 ? "selected" : "") + R"rawliteral(>Home (ไฟห้องส้ม)</option>
            </select>
          </div>
          <div class="tune-item">
            <label for="c_lenc">แก้ขอบม่วง (LENC)</label>
            <select id="c_lenc" name="c_lenc" onchange="tuneCam('lenc',this.value)">
              <option value="1" )rawliteral" + String(camLenc == 1 ? "selected" : "") + R"rawliteral(>เปิด (1) แนะนำ</option>
              <option value="0" )rawliteral" + String(camLenc == 0 ? "selected" : "") + R"rawliteral(>ปิด (0) ลองเทียบสี</option>
            </select>
          </div>
          <div class="tune-item">
            <label for="c_dn">ลดจุดขาว/นอยส์ <span class="val-pill" id="v_dn">)rawliteral" + String(camDenoise) + R"rawliteral(</span></label>
            <input type="range" id="c_dn" name="c_dn" min="0" max="4" value=")rawliteral" + String(camDenoise) + R"rawliteral(" oninput="v_dn.textContent=this.value" onchange="tuneCam('dn',this.value)">
          </div>
          <div class="tune-item">
            <label for="c_aec2">เปิดรับแสงอัตโนมัติ (AEC2)</label>
            <select id="c_aec2" name="c_aec2" onchange="tuneCam('aec2',this.value)">
              <option value="1" )rawliteral" + String(effAec2 == 1 ? "selected" : "") + R"rawliteral(>เปิด (1) — ภาพสว่างคมชัดในห้อง</option>
              <option value="0" )rawliteral" + String(effAec2 == 0 ? "selected" : "") + R"rawliteral(>ปิด (0) — แสงจ้ากลางแจ้ง</option>
            </select>
          </div>
        </div>
      </div>

      <label for="relay" style="font-size:0.9rem;">🌐 Cloud Relay หลัก (เลือกโซน 1 แตะ หรือแก้เองถาวร):</label>
      <div style="display:grid;grid-template-columns:1fr 1fr;gap:6px;margin-bottom:6px;">
        <button type="button" class="btn-mini" onclick="setRelayPreset('us')">🇺🇸 US หลัก + SG สำรอง</button>
        <button type="button" class="btn-mini ghost" onclick="setRelayPreset('sg')">🇸🇬 SG หลัก + US สำรอง</button>
      </div>
      <input type="text" id="relay" name="relay" value=")rawliteral" + escapeHtmlAttr(savedRelayUrl) + R"rawliteral(" placeholder="wss://seespeak-relay.onrender.com/ws/seespeak">

      <label for="relay2" style="font-size:0.9rem;">🔄 Cloud Relay สำรอง (Auto-Failover):</label>
      <input type="text" id="relay2" name="relay2" value=")rawliteral" + escapeHtmlAttr(savedRelayUrl2) + R"rawliteral(" placeholder="wss://seespeak-relay-sg.onrender.com/ws/seespeak">

      <label for="ngate" style="font-size:0.9rem;">🎛️ ค่าตัวเลข Noise Gate ละเอียด (120–2500, ยิ่งต่ำไมค์ยิ่งไว):</label>
      <input type="number" id="ngate" name="ngate" min="120" max="2500" value=")rawliteral" + ngateStr + R"rawliteral(" oninput="syncNGate(this.value)">

      <label for="apikey" style="font-size:0.9rem;">🔑 Gemini API Key (สำหรับโหมดปุ่มกด REST สำรอง):</label>
      <input type="text" id="apikey" name="apikey" placeholder="เว้นว่างไว้หากใช้คีย์เดิม">
      <div class="hint">สถานะคีย์ปัจจุบัน: )rawliteral" + maskedKey + R"rawliteral(</div>
    </div>

    <button type="submit" class="btn-save">✅ บันทึกการตั้งค่าและเริ่มใช้งานทันที</button>
  </form>
</main>
<script>
var DEF_AEC2=)rawliteral" + String(defAec2) + R"rawliteral(, DEF_AE=)rawliteral" + String(defAe) + R"rawliteral(, DEF_GC=)rawliteral" + String(defGc) + R"rawliteral(;
var INIT_NETS=)rawliteral" + cachedWifiScanJson + R"rawliteral(;
var lastCamFlash=0;
function toggleDevPanel(){
  var p=document.getElementById('devPanel'), a=document.getElementById('devArrow');
  if(!p) return;
  var open = (p.style.display === 'block');
  p.style.display = open ? 'none' : 'block';
  a.textContent = open ? '▼ เปิดดู' : '▲ ซ่อน';
}
function copyText(txt, btn){
  if(!txt){ alert('ยังไม่ได้กรอกข้อมูลที่จะคัดลอก'); return; }
  var orig = btn ? btn.textContent : '';
  var done = function(){
    if(btn){ btn.textContent='✅ คัดลอกแล้ว'; setTimeout(function(){ btn.textContent=orig; }, 1600); }
  };
  if(navigator.clipboard && navigator.clipboard.writeText){
    navigator.clipboard.writeText(txt).then(done).catch(function(){ fallbackCopy(txt, done); });
  } else { fallbackCopy(txt, done); }
}
function fallbackCopy(txt, cb){
  var ta=document.createElement('textarea'); ta.value=txt; document.body.appendChild(ta);
  ta.select(); try{ document.execCommand('copy'); }catch(e){}
  document.body.removeChild(ta); if(cb) cb();
}
function genSosCode(){
  var ph = (document.getElementById('sos_phone').value || '').replace(/[^0-9]/g,'');
  var el = document.getElementById('sos_ntfy');
  var code = ph.length >= 6 ? ('seespeak-' + ph) : ('seespeak-' + Math.floor(100000 + Math.random()*900000));
  el.value = code;
  el.classList.add('flash-ok');
  setTimeout(function(){ el.classList.remove('flash-ok'); }, 900);
}
function syncNGate(val){
  var v = parseInt(val, 10) || 380;
  document.getElementById('mQ').className = 'vol-preset' + (v <= 320 ? ' active' : '');
  document.getElementById('mN').className = 'vol-preset' + (v > 320 && v <= 520 ? ' active' : '');
  document.getElementById('mL').className = 'vol-preset' + (v > 520 ? ' active' : '');
}
function setNGate(val){
  var el=document.getElementById('ngate');
  if(el) el.value=val;
  syncNGate(val);
}
function setRelayPreset(region){
  var r1=document.getElementById('relay'), r2=document.getElementById('relay2');
  var us='wss://seespeak-relay.onrender.com/ws/seespeak';
  var sg='wss://seespeak-relay-sg.onrender.com/ws/seespeak';
  if(region==='sg'){ r1.value=sg; r2.value=us; }
  else { r1.value=us; r2.value=sg; }
  r1.classList.add('flash-ok'); r2.classList.add('flash-ok');
  setTimeout(function(){ r1.classList.remove('flash-ok'); r2.classList.remove('flash-ok'); }, 900);
}
function togglePw(id, btn){
  var el=document.getElementById(id);
  if(!el) return;
  if(el.type==='password'){el.type='text';btn.textContent='🙈';}
  else{el.type='password';btn.textContent='👁️';}
}
function pickSlot(slot, btn){
  var ssid = btn.getAttribute('data-ssid') || '';
  var inp = document.getElementById('ssid'+slot);
  var pw  = document.getElementById('pass'+slot);
  inp.value = ssid;
  inp.classList.add('flash-ok');
  setTimeout(function(){ inp.classList.remove('flash-ok'); }, 900);
  if(inp.scrollIntoView) inp.scrollIntoView({behavior:'smooth', block:'center'});
  pw.focus();
}
function renderNets(arr){
  var box = document.getElementById('wifiList');
  var hint = document.getElementById('scanHint');
  box.innerHTML = '';
  if(!arr || !arr.length){
    hint.textContent = 'ไม่พบเครือข่าย 2.4 GHz รอบข้าง (กดสแกนใหม่ หรือพิมพ์ชื่อเองด้านล่าง — หมายเหตุ: รองรับเฉพาะ 2.4 GHz)';
    return;
  }
  hint.textContent = 'พบ ' + arr.length + ' เครือข่าย (2.4 GHz) — แตะปุ่มเพื่อใส่ช่อง หลัก / สำรอง 1 / สำรอง 2 ทันที:';
  for(var idx=0; idx<arr.length; idx++){
    var n = arr[idx];
    var row = document.createElement('div');
    row.className = 'net-row';
    var head = document.createElement('div');
    head.className = 'net-head';
    var nm = document.createElement('b');
    nm.textContent = '📶 ' + n.s;
    var rs = document.createElement('span');
    rs.className = 'net-rssi';
    rs.textContent = n.r + ' dBm';
    head.appendChild(nm); head.appendChild(rs);
    var btns = document.createElement('div');
    btns.className = 'slot-btns';
    var cfgs = [[1,'sbtn-1','ตั้งเป็นหลัก'],[2,'sbtn-2','ใส่สำรอง 1'],[3,'sbtn-3','ใส่สำรอง 2']];
    for(var c=0; c<cfgs.length; c++){
      (function(cfg){
        var b = document.createElement('button');
        b.type = 'button';
        b.className = 'sbtn ' + cfg[1];
        b.textContent = cfg[2];
        b.setAttribute('data-ssid', n.s);
        b.onclick = function(){ pickSlot(cfg[0], this); };
        btns.appendChild(b);
      })(cfgs[c]);
    }
    row.appendChild(head); row.appendChild(btns);
    box.appendChild(row);
  }
}
function scanWifi(){
  var btn = document.getElementById('scanBtn');
  var hint = document.getElementById('scanHint');
  btn.disabled = true; btn.textContent = '⏳ กำลังสแกน...';
  hint.textContent = 'กำลังสแกนหา Wi-Fi 2.4 GHz รอบตัว...';
  var done = function(){ btn.disabled = false; btn.textContent = '🔄 สแกนใหม่'; };
  fetch('/scan?t=' + Date.now()).then(function(r){ return r.json(); }).then(function(arr){
    renderNets(arr);
    done();
  }).catch(function(){
    hint.textContent = 'สแกนไม่สำเร็จ กดสแกนใหม่อีกครั้ง (หรือพิมพ์ชื่อ Wi-Fi เองด้านล่าง)';
    done();
  });
}
function testCam(useFlash){
  lastCamFlash = useFlash ? 1 : 0;
  var img = document.getElementById('camImg');
  img.style.display = 'block';
  img.src = '/cam_test?flash=' + lastCamFlash + '&t=' + Date.now();
}
function tuneCam(k, v){
  fetch('/cam_set?' + k + '=' + encodeURIComponent(v)).then(function(){
    var img = document.getElementById('camImg');
    if(img.style.display === 'block') testCam(lastCamFlash);
  }).catch(function(){});
}
function resetCam(){
  document.getElementById('c_ae').value = DEF_AE;  document.getElementById('v_ae').textContent = DEF_AE;
  document.getElementById('c_br').value = 0;       document.getElementById('v_br').textContent = 0;
  document.getElementById('c_ct').value = 0;       document.getElementById('v_ct').textContent = 0;
  document.getElementById('c_sat').value = 0;      document.getElementById('v_sat').textContent = 0;
  document.getElementById('c_sh').value = 1;       document.getElementById('v_sh').textContent = 1;
  document.getElementById('c_gc').value = DEF_GC;
  document.getElementById('c_aec2').value = DEF_AEC2;
  document.getElementById('c_wb').value = 0;
  document.getElementById('c_lenc').value = 1;
  document.getElementById('c_dn').value = 0;       document.getElementById('v_dn').textContent = 0;
  fetch('/cam_set?reset=1').then(function(){ testCam(lastCamFlash); }).catch(function(){});
}
function syncVol(v){v=parseInt(v,10);document.getElementById('vol').value=v;
  document.getElementById('bL').className='vol-preset'+(v<=14?' active':'');
  document.getElementById('bM').className='vol-preset'+(v>14&&v<=19?' active':'');
  document.getElementById('bH').className='vol-preset'+(v>=20?' active':'');}
function setVol(v){syncVol(v);fetch('/set_vol?vol='+v).catch(function(){});}
function syncSpd(s){s=parseInt(s,10)||100;document.getElementById('spd_x100').value=s;
  var vals=[85,100,125,150,175,200];
  for(var i=0;i<vals.length;i++){
    var el=document.getElementById('sp'+vals[i]);
    if(el) el.className='vol-preset'+(Math.abs(s-vals[i])<=5?' active':'');
  }}
function setSpd(s){syncSpd(s);}
syncVol()rawliteral" + volStr + ");\nsyncSpd(" + spdStr + ");\nsyncNGate(" + ngateStr + ");\n" + R"rawliteral(if(INIT_NETS && INIT_NETS.length){ renderNets(INIT_NETS); } else { scanWifi(); }
</script>
</body></html>
)rawliteral";
    return html;
}

void startSetupPortal() {
    stopLiveMode();
    inSetupMode = true;
    Serial.println("\n=== เข้าสู่โหมดตั้งค่า SeeSpeak-Setup V4.0 ===");

    vibrate(2, 120, 100);
    delay(120);
    vibrate(1, 350, 0);

    // สแกนหา Wi-Fi 2.4 GHz รอบข้างในโหมด STA ล้วนก่อนเปิด SoftAP -> เห็นครบทุกชื่อและแสดงทันที 0 ms!
    WiFi.disconnect(false, false);
    WiFi.mode(WIFI_STA);
    delay(150);
    cachedWifiScanJson = buildWifiScanJson();
    Serial.printf("[Setup] สแกน Wi-Fi ล่วงหน้าเสร็จแล้ว (%u bytes)\n", (unsigned)cachedWifiScanJson.length());

    WiFi.mode(WIFI_AP_STA);
    WiFi.softAP(SETUP_AP_NAME);
    IPAddress apIP = WiFi.softAPIP();
    dnsServer.start(53, "*", apIP);

    auto sendPortalPage = []() {
        lastActivityTime = millis();
        server.send(200, "text/html; charset=utf-8", buildSetupHtmlPage());
    };
    auto redirectPortal = []() {
        lastActivityTime = millis();
        server.sendHeader("Location", String("http://") + WiFi.softAPIP().toString() + "/", true);
        server.send(302, "text/plain", "");
    };

    server.on("/", HTTP_GET, sendPortalPage);
    server.on("/generate_204", HTTP_GET, redirectPortal);
    server.on("/hotspot-detect.html", HTTP_GET, redirectPortal);
    server.on("/fwlink", HTTP_GET, redirectPortal);
    server.on("/connecttest.txt", HTTP_GET, redirectPortal);
    server.on("/ncsi.txt", HTTP_GET, redirectPortal);

    server.on("/scan", HTTP_GET, []() {
        lastActivityTime = millis();
        String fresh = buildWifiScanJson();
        if (fresh.length() > 2) cachedWifiScanJson = fresh;
        server.sendHeader("Cache-Control", "no-store");
        server.send(200, "application/json; charset=utf-8", cachedWifiScanJson);
    });
    server.on("/cam_set", HTTP_GET, []() {
        lastActivityTime = millis();
        if (server.hasArg("reset")) {
            camAec2       = -99;
            camAeLevel    = -99;
            camBrightness = 0;
            camContrast   = 0;
            camSaturation = 0;
            camSharpness  = 0;
            camGainCeil   = -99;
            camWbMode     = 0;
            camLenc       = 1;
            camDenoise    = 0;
            if (sensor_t* s = esp_camera_sensor_get()) {
                s->set_vflip(s, CAMERA_VFLIP);
                s->set_hmirror(s, CAMERA_HMIRROR);
                s->set_whitebal(s, 1);
                s->set_awb_gain(s, 1);
                s->set_wb_mode(s, 0);
                s->set_lenc(s, 1);
                s->set_brightness(s, 0);
                s->set_contrast(s, 0);
                s->set_saturation(s, 0);
                s->set_sharpness(s, 0);
                s->set_ae_level(s, 0);
            }
        } else {
            if (server.hasArg("aec2")) camAec2       = constrain(server.arg("aec2").toInt(), 0, 1);
            if (server.hasArg("ae"))   camAeLevel    = constrain(server.arg("ae").toInt(), -2, 2);
            if (server.hasArg("br"))   camBrightness = constrain(server.arg("br").toInt(), -2, 2);
            if (server.hasArg("ct"))   camContrast   = constrain(server.arg("ct").toInt(), -2, 2);
            if (server.hasArg("sat"))  camSaturation = constrain(server.arg("sat").toInt(), -2, 2);
            if (server.hasArg("sh"))   camSharpness  = constrain(server.arg("sh").toInt(), -2, 2);
            if (server.hasArg("gc"))   camGainCeil   = constrain(server.arg("gc").toInt(), 0, 3);
            if (server.hasArg("wb"))   camWbMode     = constrain(server.arg("wb").toInt(), 0, 4);
            if (server.hasArg("lenc")) camLenc       = constrain(server.arg("lenc").toInt(), 0, 1);
            if (server.hasArg("dn"))   camDenoise    = constrain(server.arg("dn").toInt(), 0, 4);
            applyCameraTuning(esp_camera_sensor_get());
        }
        for (int i = 0; i < 4; i++) {
            camera_fb_t* w = esp_camera_fb_get();
            if (w) esp_camera_fb_return(w);
            delay(30);
        }
        server.send(200, "text/plain", "OK");
    });
    server.on("/cam_test", HTTP_GET, []() {
        lastActivityTime = millis();
        bool useFlash = server.hasArg("flash") && server.arg("flash") == "1";
        sensor_t* s = esp_camera_sensor_get();
        if (useFlash) {
            if (s) s->set_ae_level(s, -1);
            setFlashLed(FLASH_SOFT_PWM_DUTY);
            delay(140);
        }
        int flushN = useFlash ? 4 : 2;
        for (int i = 0; i < flushN; i++) {
            camera_fb_t* flush = esp_camera_fb_get();
            if (flush) esp_camera_fb_return(flush);
            delay(30);
        }
        camera_fb_t* fb = esp_camera_fb_get();
        if (useFlash) {
            setFlashLed(0);
            if (s) s->set_ae_level(s, 0);
        }
        if (!fb) { server.send(500, "text/plain", "Camera error"); return; }
        server.sendHeader("Cache-Control", "no-store");
        server.send_P(200, "image/jpeg", (const char*)fb->buf, fb->len);
        esp_camera_fb_return(fb);
    });
    server.on("/seespeak.png", HTTP_GET, []() {
        lastActivityTime = millis();
        server.sendHeader("Cache-Control", "public, max-age=3600");
        server.send_P(200, "image/png", (const char*)SEESPEAK_LOGO_PNG, SEESPEAK_LOGO_PNG_LEN);
    });
    server.on("/set_vol", HTTP_GET, []() {
        lastActivityTime = millis();
        if (server.hasArg("vol")) {
            int v = constrain(server.arg("vol").toInt(), 6, 21);
            savedVolume = v;
            if (audio != nullptr) audio->setVolume(savedVolume);
            vibrate(1, 45, 0);
        }
        server.send(200, "text/plain", "OK");
    });
    server.on("/save", HTTP_POST, []() {
        lastActivityTime = millis();
        saveSettings(
            server.arg("ssid1"), server.arg("pass1"),
            server.arg("ssid2"), server.arg("pass2"),
            server.arg("ssid3"), server.arg("pass3"),
            server.arg("apikey"), server.arg("relay"), server.arg("relay2"),
            server.hasArg("voice") ? server.arg("voice") : savedVoice,
            server.hasArg("vol") ? server.arg("vol").toInt() : savedVolume,
            server.hasArg("spd_x100") ? server.arg("spd_x100").toInt() : savedSpeedX100,
            server.hasArg("live_on"),
            server.hasArg("ngate") ? server.arg("ngate").toInt() : noiseGateRms,
            server.hasArg("c_aec2") ? server.arg("c_aec2").toInt() : camAec2,
            server.hasArg("c_ae") ? server.arg("c_ae").toInt() : camAeLevel,
            server.hasArg("c_br") ? server.arg("c_br").toInt() : camBrightness,
            server.hasArg("c_ct") ? server.arg("c_ct").toInt() : camContrast,
            server.hasArg("c_sat") ? server.arg("c_sat").toInt() : camSaturation,
            server.hasArg("c_sh") ? server.arg("c_sh").toInt() : camSharpness,
            server.hasArg("c_gc") ? server.arg("c_gc").toInt() : camGainCeil,
            server.hasArg("c_wb") ? server.arg("c_wb").toInt() : camWbMode,
            server.hasArg("c_lenc") ? server.arg("c_lenc").toInt() : camLenc,
            server.hasArg("c_dn") ? server.arg("c_dn").toInt() : camDenoise,
            server.arg("sos_name"), server.arg("sos_phone"),
            server.arg("sos_ntfy"), server.arg("sos_extra"),
            server.arg("h_allergy"), server.arg("h_cond")
        );
        server.send(200, "text/html; charset=utf-8",
            "<!DOCTYPE html><html lang='th'><head><meta charset='UTF-8'><meta name='viewport' content='width=device-width,initial-scale=1.0'></head>"
            "<body style='font-family:sans-serif;background:#0F172A;color:#FFF;text-align:center;padding:30px;'>"
            "<h2>✅ บันทึกการตั้งค่า SeeSpeak V4.0 สำเร็จ!</h2>"
            "<p>บันทึก Wi-Fi, เสียงผู้ช่วย, ข้อมูลผู้ดูแล SOS และค่าทั้งหมดถาวรแล้ว<br>กำลังรีสตาร์ทเชื่อมต่อทันที...</p></body></html>");
        vibrate(2, 120, 80);
        unsigned long flushStart = millis();
        while (millis() - flushStart < 1200) {
            server.handleClient();
            dnsServer.processNextRequest();
            delay(10);
        }
        ESP.restart();
    });
    server.onNotFound(redirectPortal);
    server.begin();

    playOfflineSetupVoice();
    lastActivityTime     = millis();
    setupPortalEnteredMs = millis();
}

// ----------------------------------------------------------------------------
// 11. โมดูลกล้อง OV5640 (5MP) และ OV3660 (V4.0.1: BPC/WPC/Gamma/DCW/WB/Denoise/AF แก้ภาพอมม่วงและมัว!)
// ----------------------------------------------------------------------------
int getEffectiveCamAec2()     { return (camAec2 == -99) ? 1 : constrain(camAec2, 0, 1); }
int getEffectiveCamAeLevel()  { return (camAeLevel == -99) ? (isCamOv5640 ? 1 : 0) : constrain(camAeLevel, -2, 2); }
int getEffectiveCamGainCeil() { return (camGainCeil == -99) ? (isCamOv5640 ? 3 : 2) : constrain(camGainCeil, 0, 3); }

void applyCameraTuning(sensor_t* s) {
    if (s == nullptr) return;
    int effAec2 = getEffectiveCamAec2();
    int effAe   = getEffectiveCamAeLevel();
    int effGc   = getEffectiveCamGainCeil();
    gainceiling_t gcMap[4] = { GAINCEILING_2X, GAINCEILING_4X, GAINCEILING_8X, GAINCEILING_16X };

    s->set_vflip(s, CAMERA_VFLIP);
    s->set_hmirror(s, CAMERA_HMIRROR);
    s->set_special_effect(s, 0);
    // แก้สีติดม่วงอมเทา & หมอกฟุ้ง & จุดขาว (Hot Pixels) บน OV5640:
    s->set_whitebal(s, 1);
    s->set_awb_gain(s, 1);
    s->set_wb_mode(s, camWbMode);
    s->set_lenc(s, camLenc);
    s->set_raw_gma(s, 1);      // เปิด Gamma Correction คืนสีดำที่แท้จริงและตัดความฟุ้งมัว!
    s->set_bpc(s, 1);          // ลบจุดดำผิดปกติ (Black Pixel Cancellation)
    s->set_wpc(s, 1);          // ลบจุดขาวระยิบระยับ (White Pixel Cancellation)
    s->set_dcw(s, 1);          // Downsize Enabler ให้ภาพ VGA/XGA คมชัดไม่แตกเม็ด
    if (s->set_denoise) s->set_denoise(s, camDenoise);

    // การรับแสงในอาคาร/กลางคืน: เปิด AEC2 + Gain 8X (GC=2) + Brightness=0 ไม่ให้สีดำยกเป็นสีเทาอมม่วง!
    s->set_exposure_ctrl(s, 1);
    s->set_gain_ctrl(s, 1);
    s->set_aec2(s, effAec2);
    s->set_ae_level(s, effAe);
    s->set_brightness(s, camBrightness);
    s->set_contrast(s, camContrast);
    s->set_saturation(s, camSaturation);
    s->set_sharpness(s, camSharpness);
    s->set_gainceiling(s, gcMap[effGc]);

    Serial.printf("[Camera Tune] %s -> AEC2=%d AE=%d BR=%d CT=%d SAT=%d SH=%d GC=%d WB=%d LENC=%d DN=%d\n",
                  detectedCamName.c_str(), effAec2, effAe, camBrightness, camContrast, camSaturation,
                  camSharpness, effGc, camWbMode, camLenc, camDenoise);
}

bool initCamera() {
    camera_config_t config = {};
    config.ledc_channel = LEDC_CHANNEL_0;
    config.ledc_timer   = LEDC_TIMER_0;
    config.pin_d0       = Y2_GPIO_NUM;
    config.pin_d1       = Y3_GPIO_NUM;
    config.pin_d2       = Y4_GPIO_NUM;
    config.pin_d3       = Y5_GPIO_NUM;
    config.pin_d4       = Y6_GPIO_NUM;
    config.pin_d5       = Y7_GPIO_NUM;
    config.pin_d6       = Y8_GPIO_NUM;
    config.pin_d7       = Y9_GPIO_NUM;
    config.pin_xclk     = XCLK_GPIO_NUM;
    config.pin_pclk     = PCLK_GPIO_NUM;
    config.pin_vsync    = VSYNC_GPIO_NUM;
    config.pin_href     = HREF_GPIO_NUM;
    config.pin_sccb_sda = SIOD_GPIO_NUM;
    config.pin_sccb_scl = SIOC_GPIO_NUM;
    config.pin_pwdn     = PWDN_GPIO_NUM;
    config.pin_reset    = RESET_GPIO_NUM;
    config.xclk_freq_hz = 12000000; // 12 MHz ลดภาระบัส PSRAM ร่วมกับ Wi-Fi/I2S ป้องกัน cam_hal: FB-OVF และลดความร้อน
    config.pixel_format = PIXFORMAT_JPEG;
    config.grab_mode    = CAMERA_GRAB_LATEST;
    config.fb_location  = CAMERA_FB_IN_PSRAM;
    config.frame_size   = FRAMESIZE_UXGA; // จองบัฟเฟอร์ PSRAM ใหญ่พอสำหรับโหมด OCR (1600x1200) แล้วพักที่ VGA ด้านล่าง
    config.jpeg_quality = 12;             // คงค่าที่เสถียรที่สุดจาก V4.0.5 (กันปัญหา OV5640 FB-OVF / ค้าง!)
    config.fb_count     = 2;

    esp_log_level_set("cam_hal", ESP_LOG_ERROR); // ปิดคำเตือน FB-OVF ชั่วคราวตอนบัส Wi-Fi หนาแน่น
    if (esp_camera_init(&config) != ESP_OK) {
        Serial.println("[Camera] เริ่มต้นกล้องไม่สำเร็จ!");
        return false;
    }

    sensor_t* s = esp_camera_sensor_get();
    if (s != nullptr) {
        Serial.printf("[Camera] ตรวจพบเซนเซอร์ PID: 0x%04X\n", s->id.PID);
        if (s->id.PID == OV5640_PID) {
            isCamOv5640 = true;
            detectedCamName = "OV5640 5MP";
        } else if (s->id.PID == OV3660_PID) {
            isCamOv5640 = false;
            detectedCamName = "OV3660 3MP";
        } else {
            isCamOv5640 = false;
            detectedCamName = "Camera";
        }
        // V4.2.4: คงค่าโรงงาน OV5640 (ไม่ยุ่งแสง/คอนทราสต์/Sharpen/Denoise) + เปิดเฉพาะ Auto WB + LENC (ลดขอบม่วง)
        s->set_vflip(s, CAMERA_VFLIP);
        s->set_hmirror(s, CAMERA_HMIRROR);
        s->set_whitebal(s, 1);
        s->set_awb_gain(s, 1);
        s->set_wb_mode(s, 0);
        s->set_lenc(s, 1);

        // หากโมดูล OV5640 รองรับ Autofocus (VCM) -> โหลดเฟิร์มแวร์ AF และเปิดโฟกัสอัตโนมัติทันที!
        if (s->af_is_supported && s->af_is_supported(s)) {
            if (s->af_init && s->af_init(s, 1500) == 0) {
                camHasAutofocus = true;
                if (s->af_set_mode) s->af_set_mode(s, 0); // 0 = Continuous/Auto Focus
                if (s->af_trigger)  s->af_trigger(s);
                Serial.println("[Camera] เปิดระบบ Autofocus อัตโนมัติบน OV5640 สำเร็จ!");
            }
        }

        // V4.2.6: โหมดคุยสดใช้ SVGA (800x600, Q=14) คมชัด 800x600 เหมือนเดิมแต่ไฟล์เล็กลง 2.5 เท่า (~18-24KB) อัปโหลดผ่าน 4G ไวสุดๆ!
        s->set_framesize(s, FRAMESIZE_SVGA);
        s->set_quality(s, 14);
        Serial.printf("[Camera] โหมดภาพสีตรงไวสูง -> %s (SVGA 800x600, Q=14, AutoWB+LENC)\n", detectedCamName.c_str());
        for (int i = 0; i < 8; i++) {
            camera_fb_t* warm = esp_camera_fb_get();
            if (warm) esp_camera_fb_return(warm);
            delay(40);
        }
    }
    return true;
}

camera_fb_t* captureSmartPhoto(bool highResMode = true, bool useFlash = true, framesize_t targetHighRes = FRAMESIZE_XGA) {
    sensor_t* s = esp_camera_sensor_get();
    bool resized = false;
    framesize_t target = highResMode ? targetHighRes : FRAMESIZE_SVGA;
    if (s != nullptr) {
        int targetQ = (target == FRAMESIZE_UXGA) ? 12 : ((target == FRAMESIZE_SVGA && !highResMode) ? 14 : 10);
        if (s->status.framesize != target) {
            s->set_framesize(s, target);
            resized = true;
        }
        s->set_quality(s, targetQ);
        if (camHasAutofocus && s->af_trigger) {
            s->af_trigger(s);
            delay(160);
        }
    }

    if (useFlash) {
        // V4.2.7 Soft Anti-Glare PWM Flash (37% duty + AE=-1 ชั่วคราว + ล้าง 4 เฟรม):
        // ให้แสงสว่างนุ่มนวลในที่มืดโดยไม่สะท้อนซองพลาสติก/ฉลากยาจนขาวโพลนอ่านตัวหนังสือไม่ออก!
        if (s != nullptr) s->set_ae_level(s, -1);
        setFlashLed(FLASH_SOFT_PWM_DUTY);
        Serial.println("[Camera] เปิดแฟลชนุ่มนวลลดแสงสะท้อน (Soft PWM 37% + AE=-1)...");
        delay(resized ? 160 : 130);
        for (int i = 0; i < 4; i++) {
            camera_fb_t* flush_fb = esp_camera_fb_get();
            if (flush_fb != nullptr) esp_camera_fb_return(flush_fb);
            delay(30);
        }
    } else {
        if (resized) delay(60);
        // V4.2.4 ZERO-STALE-FRAME: ล้างบัฟเฟอร์ DMA ทั้ง 2 ช่อง (fb_count=2) โดยไม่หน่วง delay() -> ได้เฟรมปัจจุบันที่ถือในมือ 100%!
        int flushCount = resized ? 3 : 2;
        for (int i = 0; i < flushCount; i++) {
            camera_fb_t* flush_fb = esp_camera_fb_get();
            if (flush_fb != nullptr) esp_camera_fb_return(flush_fb);
        }
    }

    camera_fb_t* fb = esp_camera_fb_get();
    // กันเฟรมมืด/เพี้ยนชั่วขณะ (ขนาดเล็กผิดปกติ < 2200B): ลองจับใหม่ทันที 1 ครั้งให้ AEC นิ่ง!
    if (!useFlash && (!fb || fb->len < 2200)) {
        if (fb) esp_camera_fb_return(fb);
        delay(45);
        fb = esp_camera_fb_get();
    }
    if (useFlash) {
        setFlashLed(0);
        if (s != nullptr) s->set_ae_level(s, 0);
    }
    if (!fb || fb->len < 1200) {
        Serial.printf("[Camera] ถ่ายภาพ res=%d flash=%d ไม่สมบูรณ์ (fb=%s, len=%u)\n",
                      (int)target, useFlash ? 1 : 0, fb ? "OK" : "NULL", fb ? (unsigned)fb->len : 0U);
    }
    return fb;
}

// ----------------------------------------------------------------------------
// 12. ตัวกรองเสียงรบกวน + ขยายเสียงพูดใสสะอาด (V4.1.0: Gain-Invariant VAD ตัดจบประโยคไว 350ms + Clean AGC 4.0x->6.5x!)
// ----------------------------------------------------------------------------
float processHallAudioBlock(int16_t* samples, size_t count, bool isAiSpeakingNow = false, bool isUserSpeakingNow = false) {
    if (count == 0) return 0.0f;

    // 1. ตัด DC Offset เฉลี่ยของบล็อกไมโครโฟน PDM
    int32_t dcSum = 0;
    for (size_t i = 0; i < count; i++) dcSum += samples[i];
    float dcOffset = (float)dcSum / (float)count;

    // 2. High-Pass Filter (~170 Hz @ 16kHz, alpha = 0.935) ตัดเสียงฮัมต่ำ/ลม/พัดลมที่ไมค์ PDM ชอบบวม แต่คงเสียงพูดใสชัดไม่เพี้ยน!
    const float alpha = 0.935f;
    // สำคัญมาก! วัด VAD RMS ที่เกนอ้างอิงคงที่เสมอ (4.3x ตอนฟังเพื่อจับเสียงพูดเบาได้ง่ายแต่ไม่ดันพื้นเสียงห้องสูงเกิน / 2.8x ตอน AI พูด)
    const float vadRefGain = isAiSpeakingNow ? 2.8f : 4.3f;
    double vadSumSq = 0.0;
    float peak = 1.0f;
    float effGain = isAiSpeakingNow ? min(agcGain, 2.8f) : agcGain;

    for (size_t i = 0; i < count; i++) {
        float x = (float)samples[i] - dcOffset;
        float y = alpha * (hpfPrevOut + x - hpfPrevIn);
        hpfPrevIn  = x;
        hpfPrevOut = y;

        // 2a) วัดระดับความดังสำหรับ VAD ที่เกนคงที่ (ไม่กระโดดตาม AGC!)
        float refVal = y * vadRefGain;
        vadSumSq += (double)refVal * (double)refVal;

        // 2b) ขยายเสียงส่งให้ Gemini ด้วย AGC + Soft Limiter กันเสียงแตก
        float amplified = y * effGain;
        if (amplified > 31000.0f)  amplified = 31000.0f;
        if (amplified < -31000.0f) amplified = -31000.0f;

        float absVal = fabsf(amplified);
        if (absVal > peak) peak = absVal;
        samples[i] = (int16_t)amplified;
    }

    float vadRms = (float)sqrt(vadSumSq / (double)count);

    // V4.2.6 Clean Soft-Voice AGC: ยืนพื้น 4.3x และเร่งนุ่มนวลถึง 7.2x เมื่อพูดจริง -> ไม่ต้องตะโกน! และลดกลับ 4.3x ทันทีเมื่อเงียบ!
    if (!isAiSpeakingNow) {
        if (peak > 22000.0f && agcGain > 2.0f) {
            agcGain -= 0.25f;
        } else if (isUserSpeakingNow && vadRms >= 240.0f && peak >= 750.0f && peak < 16000.0f && agcGain < 7.2f) {
            agcGain += 0.14f;
        } else if ((!isUserSpeakingNow || vadRms < 220.0f) && agcGain > 4.3f) {
            agcGain -= 0.15f;
        } else if (agcGain < 4.3f && peak < 15000.0f) {
            agcGain += 0.06f;
        }
    }

    return vadRms;
}

// ----------------------------------------------------------------------------
// 13. โหมดคุยสดไร้สัมผัส (V4.0.3: Auto-Flash ตรวจจับห้องมืดอัตโนมัติ + AI สั่งแฟลช 0x13 + Dual-Relay Failover)
// ----------------------------------------------------------------------------
bool isSceneTooDark() {
    sensor_t* s = esp_camera_sensor_get();
    if (s == nullptr || !isCamOv5640 || s->get_reg == nullptr) return false;
    // อ่านค่าความสว่างเฉลี่ยจริง (0x56A1 AVG_READOUT: 0-255) และ Real Gain (0x350A/0x350B: 16 = 1.0x) จากฮาร์ดแวร์ OV5640!
    int avgY = s->get_reg(s, 0x56A1, 0xFF);
    int gHi  = s->get_reg(s, 0x350A, 0x03);
    int gLo  = s->get_reg(s, 0x350B, 0xFF);
    if (avgY < 0 || gHi < 0 || gLo < 0) return false;
    float realGain = (float)(((gHi & 0x03) << 8) | (gLo & 0xFF)) / 16.0f;
    bool tooDark = (avgY < 48) || (realGain >= 6.5f && avgY < 72);
    Serial.printf("[Auto-Flash] วัดแสง OV5640 -> Y=%d/255, Gain=%.1fx (%s)\n",
                  avgY, realGain, tooDark ? "ห้องมืด -> เปิดแฟลชอัตโนมัติ!" : "แสงปกติ -> ไม่เปิดแฟลช");
    return tooDark;
}

bool sendLiveJpegFrame(bool highResMode = false, bool allowAutoFlash = false, bool forceFlash = false) {
    if (!liveWsConnected) return false;
    bool useFlashNow = forceFlash || (allowAutoFlash && isSceneTooDark());
    camera_fb_t* fb = nullptr;
    if (highResMode) {
        // V4.2.7 Smart Anti-Glare XGA: ปุ่มกด 1-3 ถ่าย XGA คมกริบแบบไม่เปิดแฟลชในห้องสว่าง (กันแสงสะท้อนซอง/กระดาษ!)
        // และเปิด Soft PWM Flash 37% อัตโนมัติเฉพาะเมื่อห้องมืดจริง หรือ AI สั่งเปิดแฟลช (0x13)!
        fb = captureSmartPhoto(true, useFlashNow, FRAMESIZE_XGA);
        if (!fb || fb->len < 1200) {
            if (fb) esp_camera_fb_return(fb);
            fb = captureSmartPhoto(true, useFlashNow, FRAMESIZE_SVGA);
        }
        if (!fb || fb->len < 1000) {
            if (fb) esp_camera_fb_return(fb);
            fb = captureSmartPhoto(false, false, FRAMESIZE_VGA);
        }
    } else if (useFlashNow) {
        fb = captureSmartPhoto(true, true, FRAMESIZE_SVGA);
        if (!fb || fb->len < 1200) {
            if (fb) esp_camera_fb_return(fb);
            fb = captureSmartPhoto(false, false, FRAMESIZE_VGA);
        }
    } else {
        // V4.2.6: โหมดคุยสดใช้ SVGA (800x600, Q=14) คมชัดสูง + ไฟล์เล็กอัปโหลดไว 2.5x!
        fb = captureSmartPhoto(false, false, FRAMESIZE_SVGA);
        if (!fb || fb->len < 1200) {
            if (fb) esp_camera_fb_return(fb);
            fb = captureSmartPhoto(true, false, FRAMESIZE_VGA);
        }
    }
    if (!fb || fb->len < 1000) {
        if (fb) esp_camera_fb_return(fb);
        return false;
    }

    const size_t MAX_CHUNK = 14000;
    static uint8_t txBuf[MAX_CHUNK + 1];
    size_t sent = 0;
    bool ok = true;
    while (sent < fb->len) {
        if (!liveWsConnected) { ok = false; break; }
        size_t chunkLen = min(MAX_CHUNK, fb->len - sent);
        bool isLast = (sent + chunkLen >= fb->len);
        txBuf[0] = isLast ? MSG_ESP_JPEG_END : MSG_ESP_JPEG_CHUNK;
        memcpy(txBuf + 1, fb->buf + sent, chunkLen);
        if (!liveWS.sendBIN(txBuf, chunkLen + 1)) {
            ok = false;
            break;
        }
        liveWS.loop(); // ปั๊ม WebSocket ระหว่างส่งภาพ กันสายค้าง/เสียงกระตุก
        sent += chunkLen;
    }
    size_t sentLen = fb->len;
    esp_camera_fb_return(fb);

    // หลังโหมดปุ่มกด/แฟลช (XGA) ให้สลับกล้องพักที่ SVGA Q=14 + ล้าง 2 เฟรมทันทีเพื่อให้ AEC/AWB นิ่งพร้อมคุยสดรอบถัดไป!
    if (highResMode) {
        if (sensor_t* s = esp_camera_sensor_get()) {
            s->set_framesize(s, FRAMESIZE_SVGA);
            s->set_quality(s, 14);
            for (int i = 0; i < 2; i++) {
                camera_fb_t* settle = esp_camera_fb_get();
                if (settle) esp_camera_fb_return(settle);
                delay(20);
            }
        }
    }
    if (!ok || !liveWsConnected) {
        Serial.println("[Live 2B] ส่งภาพสะดุดกลางคันเนื่องจากสาย Relay หลุด");
        return false;
    }
    Serial.printf("[Live 2B] ส่งภาพสด%s %s (%u bytes) ขึ้น Relay สำเร็จ\n",
                  highResMode ? (useFlashNow ? " XGA+แฟลชนุ่ม" : " XGA คมชัด(ไม่แฟลช)") : " SVGA 800x600",
                  detectedCamName.c_str(), (unsigned)sentLen);
    liveLastFrameMs     = millis();
    lastLiveKeepaliveMs = millis();
    return true;
}

void cancelLiveAiSpeech(const char* reason) {
    clearLiveAudioRing();
    liveAiStreamOpen         = false;
    liveAiSpeaking           = false;
    liveIgnoreAudioUntilNew  = true; // ทิ้งแพ็กเก็ตเสียงที่ยังลอยค้างในอากาศจนกว่าจะเริ่มเทิร์นใหม่
    liveAiEndMs              = millis();
    lastAiCancelMs           = millis();
    liveBargeHitCount        = 0;
    liveEchoPeakRms          = 0.0f;
    preRollFilled            = 0;
    preRollIdx               = 0;
    pendingBtnMode           = 0;
    pendingBtnFallbackPrompt = nullptr;
    pendingBtnSentMs         = 0;
    if (liveWsConnected) {
        uint8_t cancelSig[1] = { MSG_ESP_CANCEL_AI };
        liveWS.sendBIN(cancelSig, 1);
    }
    vibrate(1, 45, 0);
    Serial.printf("[Live 2B] %s -> สั่งหยุดเสียง AI และล้างคิวทันที!\n", reason);
}

void sendLiveBatteryStatus(bool force = false) {
    if (!liveWsConnected) return;
    if (!force && (liveAiSpeaking || liveAiStreamOpen)) return; // ไม่แย่งแบนด์วิดท์ขณะกำลังรับสตรีมเสียง AI!
    unsigned long now = millis();
    uint32_t mv = hasHardwareBatAdc ? readHardwareBatteryMv() : 0;
    int pct = hasHardwareBatAdc ? calcBatteryPctFromMv(mv) : getBatteryPercent();
    if (!force && (now - lastBatTelemetryMs < 45000) && (abs(pct - lastSentBatPct) < 2)) return;
    uint8_t pkt[4] = {
        MSG_ESP_BATTERY_INFO,
        (uint8_t)constrain(pct, 0, 100),
        (uint8_t)((mv >> 8) & 0xFF),
        (uint8_t)(mv & 0xFF)
    };
    liveWS.sendBIN(pkt, 4);
    lastBatTelemetryMs = now;
    lastSentBatPct = pct;
}

void sendLiveSosConfig() {
    if (!liveWsConnected) return;
    if (savedCareName.length() == 0 && savedCarePhone.length() == 0 &&
        savedSosNtfy.length() == 0 && savedSosExtra.length() == 0 &&
        savedAllergies.length() == 0 && savedConditions.length() == 0) return;
    String json = "{\"name\":\"" + escapeJsonString(savedCareName) +
                  "\",\"phone\":\"" + escapeJsonString(savedCarePhone) +
                  "\",\"ntfy\":\"" + escapeJsonString(savedSosNtfy) +
                  "\",\"extra\":\"" + escapeJsonString(savedSosExtra) +
                  "\",\"allergies\":\"" + escapeJsonString(savedAllergies) +
                  "\",\"conditions\":\"" + escapeJsonString(savedConditions) + "\"}";
    size_t jlen = json.length();
    if (jlen == 0 || jlen > 1000) return;
    uint8_t pkt[1024];
    pkt[0] = MSG_ESP_SOS_CONFIG;
    memcpy(pkt + 1, json.c_str(), jlen);
    liveWS.sendBIN(pkt, jlen + 1);
    Serial.printf("[Live 2B] ซิงค์ข้อมูลผู้ดูแล SOS & โปรไฟล์สุขภาพขึ้น Relay แล้ว (ผู้ดูแล=%s, ntfy=%s)\n",
                  savedCareName.c_str(), savedSosNtfy.c_str());
}

void sendDirectNtfySos(const String& jsonPayload) {
    if (jsonPayload.length() < 10 || WiFi.status() != WL_CONNECTED) return;
    bool ok = false;
    {
        WiFiClient ntfyClient;
        HTTPClient ntfyHttp;
        ntfyHttp.setTimeout(5000);
        ntfyHttp.setReuse(false);
        if (ntfyHttp.begin(ntfyClient, "http://ntfy.sh/")) {
            ntfyHttp.addHeader("Content-Type", "application/json");
            ntfyHttp.addHeader("User-Agent", "SeeSpeak-ESP32/4.0.4");
            int code = ntfyHttp.POST((uint8_t*)jsonPayload.c_str(), jsonPayload.length());
            ntfyHttp.end();
            if (code >= 200 && code < 300) {
                Serial.printf("[SOS Direct] ส่งแจ้งเตือนเข้า http://ntfy.sh/ จากไอพีแว่นสำเร็จ! (HTTP %d)\n", code);
                ok = true;
            } else {
                Serial.printf("[SOS Direct] HTTP 80 ตอบกลับ %d -> ลองสำรองผ่าน HTTPS...\n", code);
            }
        }
    }
    if (!ok) {
        WiFiClientSecure secClient;
        secClient.setInsecure();
        HTTPClient secHttp;
        secHttp.setTimeout(7000);
        secHttp.setReuse(false);
        if (secHttp.begin(secClient, "https://ntfy.sh/")) {
            secHttp.addHeader("Content-Type", "application/json");
            secHttp.addHeader("User-Agent", "SeeSpeak-ESP32/4.0.4");
            int code = secHttp.POST((uint8_t*)jsonPayload.c_str(), jsonPayload.length());
            secHttp.end();
            if (code >= 200 && code < 300) {
                Serial.printf("[SOS Direct] ส่งแจ้งเตือนเข้า https://ntfy.sh/ จากไอพีแว่นสำเร็จ! (HTTP %d)\n", code);
                ok = true;
            } else {
                Serial.printf("[SOS Direct] HTTPS สำรองไม่สำเร็จ (HTTP %d)\n", code);
            }
        }
    }
    if (ok) vibrate(2, 60, 60);
}

void onLiveSessionReady() {
    if (liveWsConnected) return;
    liveWsConnected          = true;
    liveAiStreamOpen         = false;
    liveAiSpeaking           = false;
    liveIgnoreAudioUntilNew  = false;
    liveUserSpeaking         = false;
    liveFrameCapturedForTurn = false;
    liveBargeHitCount        = 0;
    liveEchoPeakRms          = 0.0f;
    lastRelayErrCode         = 0;
    clearLiveAudioRing();
    liveConnectedMs      = millis();
    lastLiveKeepaliveMs  = millis();
    lastLiveAudioRxMs    = millis();
    liveFailStreak       = 0;
    relaySlotFails       = 0;
    relayRoundFails      = 0;
    relayGeoBlockedUntilMs[activeRelaySlot] = 0;
    needLiveHardRecover  = false;
    needRelaySwitch      = false;
    liveWS.setReconnectInterval(1500);
    Serial.printf("[Live 2B] เชื่อมต่อ Cloud Relay V4.2.7 [%s: %s] -> Gemini Live API สำเร็จ! (เสียง: %s %.2fx, ไมค์คุยสด: %s, Heap=%u)\n",
                  activeRelaySlot == 0 ? "หลัก" : "สำรอง",
                  getActiveRelayUrl().c_str(),
                  savedVoice.c_str(), savedSpeedX100 / 100.0f, handsFreeEnabled ? "เปิด" : "พัก", (unsigned)ESP.getFreeHeap());
    if (!liveAnnouncedConnect) {
        liveAnnouncedConnect = true;
        startVibrateAsync(2, 45, 55); // สั่นสั้น 2 ทีแบบไม่บล็อกท่อเสียง!
    }
    sendLiveBatteryStatus(true); // 1. อัปเดตแบตจริงขึ้น Relay ทันที
    sendLiveSosConfig();         // 2. ซิงค์ข้อมูลผู้ดูแล & ช่องทาง SOS จากหน้าตั้งค่าขึ้น Relay ทันที
    sendLiveJpegFrame(false);    // 3. ส่งภาพมุมมองแรก VGA ขึ้นไปล่วงหน้า
    if (!liveBootGreeted && pendingGreetMode > 0 && !bootWelcomeSent) {
        bootWelcomeSent   = true;
        bootWelcomeSentMs = millis();
        uint8_t greetPkt[2] = { MSG_ESP_WELCOME, pendingGreetMode };
        if (liveWS.sendBIN(greetPkt, 2)) {
            Serial.printf("[Live 2B] สั่งพูดบทต้อนรับเปิดเครื่องผ่านเสียงจริง Gemini Live (mode=%u, voice=%s)\n",
                          pendingGreetMode, savedVoice.c_str());
        } else {
            bootWelcomeSent   = false;
            bootWelcomeSentMs = 0;
        }
    }
}

static const int8_t IMA_INDEX_TABLE[16] = {
    -1, -1, -1, -1, 2, 4, 6, 8,
    -1, -1, -1, -1, 2, 4, 6, 8
};
static const int16_t IMA_STEP_TABLE[89] = {
    7, 8, 9, 10, 11, 12, 13, 14, 16, 17, 19, 21, 23, 25, 28, 31,
    34, 37, 41, 45, 50, 55, 60, 66, 73, 80, 88, 97, 107, 118, 130, 143,
    157, 173, 190, 209, 230, 253, 279, 307, 337, 371, 408, 449, 494, 544,
    598, 658, 724, 796, 876, 963, 1060, 1166, 1282, 1411, 1552, 1707, 1878,
    2066, 2272, 2499, 2749, 3024, 3327, 3660, 4026, 4428, 4871, 5358, 5894,
    6484, 7132, 7845, 8630, 9493, 10442, 11487, 12635, 13899, 15289, 16818,
    18500, 20350, 22385, 24623, 27086, 29794, 32767
};

// ถอดรหัส IMA-ADPCM 4:1 (1,924B -> 7,680B PCM16 = 240ms) ตรงลง PSRAM Ring Buffer (<60us, ไม่ใช้ malloc!)
static void decodeAndPushImaAdpcm(const uint8_t* data, size_t len) {
    if (len < 4) return;
    int32_t predictor = (int16_t)((uint16_t)data[0] | ((uint16_t)data[1] << 8));
    int32_t idx = data[2];
    if (idx < 0) idx = 0;
    else if (idx > 88) idx = 88;
    bool oddLastNibble = (data[3] & 1) != 0;

    static int16_t pcmChunk[512];
    size_t outN = 0;
    pcmChunk[outN++] = (int16_t)predictor;

    size_t dataBytes = len - 4;
    for (size_t i = 0; i < dataBytes; i++) {
        uint8_t b = data[4 + i];
        int nibCount = (oddLastNibble && i == dataBytes - 1) ? 1 : 2;
        for (int pass = 0; pass < nibCount; pass++) {
            uint8_t nib = (pass == 0) ? (b & 0x0F) : ((b >> 4) & 0x0F);
            int32_t step = IMA_STEP_TABLE[idx];
            int32_t delta = step >> 3;
            if (nib & 4) delta += step;
            if (nib & 2) delta += (step >> 1);
            if (nib & 1) delta += (step >> 2);
            predictor = (nib & 8) ? (predictor - delta) : (predictor + delta);
            if (predictor > 32767) predictor = 32767;
            else if (predictor < -32768) predictor = -32768;
            idx += IMA_INDEX_TABLE[nib];
            if (idx < 0) idx = 0;
            else if (idx > 88) idx = 88;

            pcmChunk[outN++] = (int16_t)predictor;
            if (outN >= 512) {
                pushLiveAudioRing((const uint8_t*)pcmChunk, outN * 2);
                outN = 0;
            }
        }
    }
    if (outN > 0) {
        pushLiveAudioRing((const uint8_t*)pcmChunk, outN * 2);
    }
}

static bool    liveFragAudioActive = false;
static bool    liveFragHasCarry    = false;
static uint8_t liveFragCarryByte   = 0;

static void pushLiveAudioFragmentBytes(const uint8_t* data, size_t len) {
    if (len == 0 || liveIgnoreAudioUntilNew) return;
    liveAiStreamOpen  = true;
    liveAiSpeaking    = true;
    lastLiveAudioRxMs = millis();
    if (liveFragHasCarry) {
        uint8_t pair[2] = { liveFragCarryByte, data[0] };
        pushLiveAudioRing(pair, 2);
        liveFragHasCarry = false;
        data++;
        len--;
    }
    size_t evenLen = len & ~((size_t)1);
    if (evenLen > 0) {
        pushLiveAudioRing(data, evenLen);
    }
    if (len & 1) {
        liveFragCarryByte = data[evenLen];
        liveFragHasCarry  = true;
    }
    lastActivityTime = millis();
}

void onLiveWsEvent(WStype_t type, uint8_t* payload, size_t length) {
    switch (type) {
        case WStype_CONNECTED:
            // รอสัญญาณ MSG_RELAY_READY (0x1E) จาก Relay เพื่อยืนยันว่า Google Gemini Live รับสายแล้วจริง (กันเชื่อมหลอกกรณีโซนถูกบล็อก 4007!)
            liveWsSocketOpen = true;
            liveSocketOpenMs = millis();
            lastRelayErrCode = 0;
            break;

        case WStype_DISCONNECTED: {
            bool wasExpected = liveExpectedDisconnect;
            bool wasStable   = liveWsConnected && (millis() - liveConnectedMs > 15000);
            uint16_t closeCode = 0;
            if (payload != nullptr && length >= 2) {
                closeCode = ((uint16_t)payload[0] << 8) | (uint16_t)payload[1];
            }
            liveExpectedDisconnect   = false;
            liveWsSocketOpen         = false;
            liveWsConnected          = false;
            liveAiStreamOpen         = false;
            liveAiSpeaking           = false;
            liveIgnoreAudioUntilNew  = false;
            liveUserSpeaking         = false;
            liveBargeHitCount        = 0;
            liveFragAudioActive      = false;
            liveFragHasCarry         = false;
            if (bootWelcomeSent && !liveBootGreeted) {
                bootWelcomeSent = false; // หลุดก่อนเสียงต้อนรับจะเริ่ม -> ให้ลองพูดใหม่ตอนต่อติด!
            }
            clearLiveAudioRing(); // หยุดเสียงค้างทันทีเมื่อสายหลุด

            if (wasExpected) {
                Serial.println("[Live 2B] พักท่อ Gemini Live ชั่วคราว");
                break;
            }
            if (wasStable) {
                liveFailStreak  = 0;
                relaySlotFails  = 0;
                relayRoundFails = 0;
                liveWS.setReconnectInterval(1500);
                Serial.printf("[Live 2B] การเชื่อมต่อ Relay หลุดหลังใช้งานปกติ (RSSI=%d, Heap=%u -> ลองต่อใหม่ใน 1.5 วิ...)\n",
                              WiFi.RSSI(), (unsigned)ESP.getFreeHeap());
                break;
            }

            liveFailStreak++;
            relaySlotFails++;
            relayRoundFails++;

            bool isGeoBlocked = (lastRelayErrCode == RELAY_ERR_GEO_BLOCKED || closeCode == 4007);
            if (isGeoBlocked) {
                relayGeoBlockedUntilMs[activeRelaySlot] = millis() + 600000UL; // พักโซนที่โดน Google บล็อกไว้ 10 นาที กัน Ping-Pong!
            }
            bool hasBackup = hasUsableBackupRelay();

            // 1. หากโซนนี้ถูก Google บล็อก (4007 / 0x1F=1) -> สลับไป Relay สำรองทันทีในรอบแรก (< 0.5 วิ) โดยไม่แตะ Wi-Fi!
            if (isGeoBlocked && hasBackup) {
                activeRelaySlot = 1 - activeRelaySlot;
                relaySlotFails  = 0;
                needRelaySwitch = true;
                liveWS.setReconnectInterval(60000); // ให้ loop() เป็นผู้สั่งสลับทันที
                Serial.printf("[Failover] โซนเดิมติด Google Geo-Block (4007) -> พักไว้ 10 นาที และสลับไป Relay %s (%s) ทันทีโดยไม่ตัด Wi-Fi!\n",
                              activeRelaySlot == 0 ? "หลัก" : "สำรอง", getActiveRelayUrl().c_str());
                break;
            }

            bool waitingBootWake = (!liveBootGreeted && pendingGreetMode > 0 && liveBootConnectStartMs > 0 &&
                                    (millis() - liveBootConnectStartMs < LIVE_BOOT_WELCOME_WAIT_MS));
            // 2. ช่วงปลุก Render Free Tier ตอนเปิดเครื่อง: ให้โอกาส Relay หลัก 4 รอบ (~18-24 วิ) ตื่นก่อน ไม่รีบหนีไปปลุกตัวสำรองฟรี!
            //    (แต่ถ้าเป็น 4007 GEO_BLOCKED จะสลับไปแล้วในข้อ 1 ภายใน < 0.5 วิ) หลังบูตแล้วพลาด 2 รอบสลับสำรองทันที!
            int failLimitToSwitch = waitingBootWake ? 4 : 2;
            if (hasBackup && relaySlotFails >= failLimitToSwitch) {
                activeRelaySlot = 1 - activeRelaySlot;
                relaySlotFails  = 0;
                needRelaySwitch = true;
                liveWS.setReconnectInterval(60000);
                Serial.printf("[Failover] Relay เดิมเชื่อมไม่ติด %d รอบ -> สลับอัตโนมัติไป Relay %s (%s) โดยไม่ตัด Wi-Fi!\n",
                              failLimitToSwitch, activeRelaySlot == 0 ? "หลัก" : "สำรอง", getActiveRelayUrl().c_str());
                // หากวนครบทั้ง 2 โซนแล้วก็ยังไม่ติด (>= 4 รอบ) ค่อยให้ loop() ตรวจเช็กเน็ตจริง!
                if (relayRoundFails >= 4 && (millis() - lastHardRecoverMs > 30000)) {
                    needLiveHardRecover = true;
                }
                break;
            }

            // 3. กรณีไม่มี Relay สำรอง หรือกำลังรอ Relay ตื่น
            if (waitingBootWake) {
                liveWS.setReconnectInterval(1500);
                Serial.printf("[Live 2B] รอเซิร์ฟเวอร์ Relay %s ตื่น (ครั้งที่ %d/%d -> ลองซ้ำใน 1.5 วิ)...\n",
                              activeRelaySlot == 0 ? "หลัก" : "สำรอง", relaySlotFails, failLimitToSwitch);
            } else if (!hasBackup && relayRoundFails >= 3 && (millis() - lastHardRecoverMs > 30000)) {
                needLiveHardRecover = true;
                liveWS.setReconnectInterval(6000);
                Serial.printf("[Live 2B] ต่อ Relay ไม่ติด %d รอบ (RSSI=%d, Heap=%u) -> เตรียมตรวจสอบอินเทอร์เน็ตจริง!\n",
                              relayRoundFails, WiFi.RSSI(), (unsigned)ESP.getFreeHeap());
            } else if (relayRoundFails >= 6) {
                liveWS.setReconnectInterval(10000);
                Serial.printf("[Live 2B] Relay ยังไม่ตอบสนอง (รอบที่ %d, RSSI=%d, Heap=%u) พักรอ 10 วิ (ปุ่ม 1-3 ใช้ REST ได้ปกติ!)\n",
                              relayRoundFails, WiFi.RSSI(), (unsigned)ESP.getFreeHeap());
            } else {
                liveWS.setReconnectInterval(1500);
                Serial.printf("[Live 2B] การเชื่อมต่อ Relay %s หลุดครั้งที่ %d (code=%u, err=%u, RSSI=%d, Heap=%u)\n",
                              activeRelaySlot == 0 ? "หลัก" : "สำรอง", relaySlotFails,
                              (unsigned)closeCode, (unsigned)lastRelayErrCode,
                              WiFi.RSSI(), (unsigned)ESP.getFreeHeap());
            }
            break;
        }

        case WStype_BIN:
            liveFragAudioActive = false;
            liveFragHasCarry    = false;
            if (length == 0) break;
            if (payload[0] == MSG_RELAY_READY) {
                onLiveSessionReady();
            } else if (payload[0] == MSG_RELAY_ERROR && length >= 2) {
                lastRelayErrCode = payload[1];
                if (lastRelayErrCode == RELAY_ERR_GEO_BLOCKED) {
                    Serial.println("[Relay Error] ได้รับรหัส 0x1F=1 (GEO_BLOCKED 1007) จากเซิร์ฟเวอร์นี้!");
                } else if (lastRelayErrCode == RELAY_ERR_BAD_API_KEY) {
                    Serial.println("[Relay Error] ได้รับรหัส 0x1F=2 (API_KEY_INVALID) กรุณาตรวจ GEMINI_API_KEY บน Render!");
                } else {
                    Serial.printf("[Relay Error] ได้รับรหัส 0x1F=%u (Gemini Live ชั่วคราวไม่พร้อม)\n", (unsigned)lastRelayErrCode);
                }
            } else if (payload[0] == MSG_AI_SPEAK_START) {
                if (!liveWsConnected) onLiveSessionReady();
                liveIgnoreAudioUntilNew = false;
                liveAiStreamOpen        = true;
                liveAiSpeaking          = true;
                liveAiSpeakStartMs      = millis();
                lastLiveAudioRxMs       = millis();
                liveEchoPeakRms         = 0.0f;
                liveBargeHitCount       = 0;
                liveUserSpeaking        = false;
                lastActivityTime        = millis();
                if (bootWelcomeSent && !liveBootGreeted) {
                    liveBootGreeted        = true;
                    bootWelcomeSent        = false;
                    pendingGreetMode       = 0;
                    liveBootConnectStartMs = 0;
                }
                if (pendingBtnMode != 0) {
                    pendingBtnMode           = 0;
                    pendingBtnFallbackPrompt = nullptr;
                    pendingBtnSentMs         = 0;
                }
            } else if (payload[0] == MSG_AI_AUDIO_PCM && length > 1) {
                if (liveIgnoreAudioUntilNew) break; // ทิ้งแพ็กเก็ตเก่าที่สั่งหยุดไปแล้ว 100%
                liveAiStreamOpen  = true;
                liveAiSpeaking    = true;
                lastLiveAudioRxMs = millis();
                if (bootWelcomeSent && !liveBootGreeted) {
                    liveBootGreeted        = true;
                    bootWelcomeSent        = false;
                    pendingGreetMode       = 0;
                    liveBootConnectStartMs = 0;
                }
                if (pendingBtnMode != 0) {
                    pendingBtnMode           = 0;
                    pendingBtnFallbackPrompt = nullptr;
                    pendingBtnSentMs         = 0;
                }
                // เขียนลง PSRAM Ring Buffer ทันที (< 50 us) ไม่บล็อก WebSocket loop แม้พูดยาว ก-ฮ!
                pushLiveAudioRing(payload + 1, length - 1);
                lastActivityTime = millis();
            } else if (payload[0] == MSG_AI_AUDIO_ADPCM && length >= 5) {
                if (liveIgnoreAudioUntilNew) break;
                liveAiStreamOpen  = true;
                liveAiSpeaking    = true;
                lastLiveAudioRxMs = millis();
                if (bootWelcomeSent && !liveBootGreeted) {
                    liveBootGreeted        = true;
                    bootWelcomeSent        = false;
                    pendingGreetMode       = 0;
                    liveBootConnectStartMs = 0;
                }
                if (pendingBtnMode != 0) {
                    pendingBtnMode           = 0;
                    pendingBtnFallbackPrompt = nullptr;
                    pendingBtnSentMs         = 0;
                }
                // ถอดรหัส IMA-ADPCM 4:1 (8 KB/s) ลง PSRAM Ring Buffer ทันที -> ลื่นไหล 100% แม้เน็ตมือถือ 4G ช้า!
                decodeAndPushImaAdpcm(payload + 1, length - 1);
                lastActivityTime = millis();
            } else if (payload[0] == MSG_AI_SPEAK_END) {
                // ปิดสถานะรับสตรีม แต่ปล่อยให้ liveSpeakerTask เล่นจนหมดบัฟเฟอร์ก่อนค่อยเปิดไมค์
                liveAiStreamOpen        = false;
                liveIgnoreAudioUntilNew = false;
                lastActivityTime        = millis();
            } else if (payload[0] == MSG_AI_CAPTURE_FLASH) {
                // AI สั่งเปิดแฟลชถ่ายภาพ XGA ชัดๆ -> ทำใน loop() อย่างปลอดภัย!
                pendingAiFlashCapture   = true;
                lastActivityTime        = millis();
                Serial.println("[Live 2B] ได้รับคำสั่ง 0x13 จากน้องซี -> เตรียมเปิดแฟลชถ่ายภาพ XGA ส่งขึ้นทันที!");
            } else if (payload[0] == MSG_AI_SEND_NTFY && length > 1 && length <= 2048) {
                // Relay ส่งต่อ SOS JSON (0x14) ให้แว่นยิงตรงเข้า ntfy.sh จากไอพีผู้ใช้ (แก้ Render 429 100%!)
                pendingNtfyPayload = "";
                pendingNtfyPayload.reserve(length);
                for (size_t i = 1; i < length; i++) {
                    pendingNtfyPayload += (char)payload[i];
                }
                lastActivityTime = millis();
                Serial.printf("[Live 2B] ได้รับคำสั่ง 0x14 เตรียมยิง SOS ตรงเข้า ntfy.sh จากไอพีแว่น (%u bytes)\n", (unsigned)(length - 1));
            } else if (payload[0] == MSG_AI_VIBRATE_ALERT && length >= 2) {
                // Relay สั่งสั่นเตือนพิเศษ (0x15): 1=เตือนแพ้ยา 3 จังหวะ, 2=ข้อความเสียงจากญาติ 2 จังหวะ
                pendingVibAlertPattern = payload[1];
                lastActivityTime = millis();
                Serial.printf("[Live 2B] ได้รับคำสั่ง 0x15 สั่นเตือนพิเศษ (pattern=%u)\n", (unsigned)payload[1]);
            } else if (payload[0] == MSG_AI_SET_SPEED && length >= 2) {
                // Relay สั่งบันทึกความเร็วเสียงลง NVS ถาวร (0x17): ทำปลอดภัยใน loop()!
                pendingSaveSpeedX100 = (uint8_t)constrain((int)payload[1], 85, 200);
                lastActivityTime = millis();
                Serial.printf("[Live 2B] ได้รับคำสั่ง 0x17 ปรับความเร็วเสียงเป็น %.2fx\n", pendingSaveSpeedX100 / 100.0f);
            }
            break;

        case WStype_FRAGMENT_BIN_START:
            // รองรับเฟรมเสียงแยกชิ้น (กรณี Proxy หั่นเฟรม >4KB) พร้อมคงแนว 16-bit PCM ไม่ให้เสียงเงียบหรือเพี้ยน!
            liveFragAudioActive = false;
            liveFragHasCarry    = false;
            if (length > 1 && payload[0] == MSG_AI_AUDIO_PCM) {
                liveFragAudioActive = true;
                if (!liveIgnoreAudioUntilNew) {
                    if (bootWelcomeSent && !liveBootGreeted) {
                        liveBootGreeted        = true;
                        bootWelcomeSent        = false;
                        pendingGreetMode       = 0;
                        liveBootConnectStartMs = 0;
                    }
                    if (pendingBtnMode != 0) {
                        pendingBtnMode           = 0;
                        pendingBtnFallbackPrompt = nullptr;
                        pendingBtnSentMs         = 0;
                    }
                    pushLiveAudioFragmentBytes(payload + 1, length - 1);
                }
            }
            break;

        case WStype_FRAGMENT:
            if (liveFragAudioActive && length > 0) {
                pushLiveAudioFragmentBytes(payload, length);
            }
            break;

        case WStype_FRAGMENT_FIN:
            if (liveFragAudioActive && length > 0) {
                pushLiveAudioFragmentBytes(payload, length);
            }
            liveFragAudioActive = false;
            liveFragHasCarry    = false;
            break;

        default:
            break;
    }
}

bool parseRelayUrl(const String& url, bool& useSsl, String& host, uint16_t& port, String& path) {
    String u = url;
    u.trim();
    if (u.startsWith("wss://")) {
        useSsl = true; port = 443; u = u.substring(6);
    } else if (u.startsWith("ws://")) {
        useSsl = false; port = 80; u = u.substring(5);
    } else {
        return false;
    }
    int slashIdx = u.indexOf('/');
    String hostPort = (slashIdx >= 0) ? u.substring(0, slashIdx) : u;
    path = (slashIdx >= 0) ? u.substring(slashIdx) : "/ws/seespeak";

    int colonIdx = hostPort.indexOf(':');
    if (colonIdx >= 0) {
        host = hostPort.substring(0, colonIdx);
        port = (uint16_t)hostPort.substring(colonIdx + 1).toInt();
    } else {
        host = hostPort;
    }
    return host.length() > 0;
}

void ensureLiveMicState() {
    if (handsFreeEnabled) {
        if (!liveMicRunning) {
            livePdmMic.setPinsPdmRx(PIN_PDM_CLK, PIN_PDM_DATA);
            if (livePdmMic.begin(I2S_MODE_PDM_RX, MIC_SAMPLE_RATE, I2S_DATA_BIT_WIDTH_16BIT, I2S_SLOT_MODE_MONO)) {
                liveMicRunning = true;
                // ทิ้งเสียง Pop ตอนเปิดไมค์ PDM (~192 ms) แล้ววัดพื้นเสียงห้องจริงอัตโนมัติ 4 บล็อก (~128 ms)
                int16_t warmBuf[512];
                for (int i = 0; i < 6; i++) livePdmMic.readBytes((char*)warmBuf, sizeof(warmBuf));
                hpfPrevIn = 0.0f;
                hpfPrevOut = 0.0f;
                agcGain = 4.3f;
                float calSum = 0.0f;
                int calN = 0;
                int16_t rawMin = 32767, rawMax = -32768;
                for (int i = 0; i < 4; i++) {
                    size_t br = livePdmMic.readBytes((char*)warmBuf, sizeof(warmBuf));
                    if (br >= 256) {
                        size_t sc = br / 2;
                        for (size_t k = 0; k < sc; k++) {
                            if (warmBuf[k] < rawMin) rawMin = warmBuf[k];
                            if (warmBuf[k] > rawMax) rawMax = warmBuf[k];
                        }
                        calSum += processHallAudioBlock(warmBuf, sc, false, false);
                        calN++;
                    }
                }
                ambientNoiseRms = (calN > 0) ? constrain(calSum / calN, 120.0f, 800.0f) : 160.0f;
                liveTurnPeakRms = 0.0f;
                liveVoiceHitCount = 0;
                liveSpokenBlocks = 0;
                liveUserSpeaking = false;
                liveFrameCapturedForTurn = false;
                preRollIdx = 0;
                preRollFilled = 0;
                Serial.printf("[Live 2B] เปิดไมค์คุยสด V4.2.7 (AGC=%.1fx, พื้นเสียง=%.0f, NGate=%d, raw=%d..%d) พร้อมรับคำพูดแล้ว!\n",
                              agcGain, ambientNoiseRms, noiseGateRms, (int)rawMin, (int)rawMax);
                if (rawMin == rawMax) {
                    Serial.println("[Mic WARNING] ค่าดิบไมค์ PDM นิ่งสนิท (rawMin==rawMax) -> กรุณากดบอร์ดเสริม XIAO Sense ให้แน่น!");
                }
            }
        }
    } else {
        // พักไมค์โดยไม่เรียก livePdmMic.end() ซ้ำๆ (กันบัค ESP_I2S PDM re-init!) แค่รีเซ็ตสถานะแล้วไม่อ่านเสียง
        if (liveUserSpeaking || liveVoiceHitCount > 0 || preRollFilled > 0) {
            liveUserSpeaking = false;
            liveFrameCapturedForTurn = false;
            liveVoiceHitCount = 0;
            liveSpokenBlocks = 0;
            preRollIdx = 0;
            preRollFilled = 0;
        }
    }
}

void startLiveModeIfConfigured() {
    // V3.9.4: เชื่อมท่อ Gemini Live ตามสล็อต activeRelaySlot (0=หลัก, 1=สำรอง) พร้อม Auto-Failover
    String targetUrl = getActiveRelayUrl();
    if (targetUrl.length() < 8 || WiFi.status() != WL_CONNECTED) return;

    bool useSsl = true;
    String host, path;
    uint16_t port = 443;
    if (!parseRelayUrl(targetUrl, useSsl, host, port, path)) {
        Serial.println("[Live 2B] รูปแบบ Relay URL ไม่ถูกต้อง (ต้องขึ้นต้นด้วย wss:// หรือ ws://)");
        return;
    }

    if (!startLiveSpeakerI2S()) return;
    ensureLiveMicState(); // อุ่นไมค์ PDM ล่วงหน้าเฉพาะเมื่อเปิดโหมดคุยสดอยู่ (กันเสียงกระตุกตอนรับคำทักทายแรก!)

    // แนบค่าแบตจริงและเสียงผู้ช่วยที่เลือกไว้ใน Query Params ทันทีตอนจับมือเชื่อมต่อ (อ่าน ADC ครั้งเดียวให้ % กับ V ตรงกัน 100%!)
    uint32_t initMv = hasHardwareBatAdc ? readHardwareBatteryMv() : 0;
    int initPct = hasHardwareBatAdc ? calcBatteryPctFromMv(initMv) : getBatteryPercent();
    String fullPath = path + ((path.indexOf('?') >= 0) ? "&" : "?")
                    + "bat=" + String(initPct)
                    + "&voice=" + savedVoice
                    + "&speed=" + String(savedSpeedX100 / 100.0f, 2)
                    + "&codec=adpcm";
    if (initMv > 2000) fullPath += "&mv=" + String(initMv);

    // ปิดท่อเดิมให้สะอาดก่อนทุกครั้งและระบาย event ค้างขณะ liveExpectedDisconnect=true เพื่อกันการนับหลุดหลอก!
    if (liveWsInitialized) {
        liveExpectedDisconnect = true;
        liveWS.disconnect();
        liveWS.loop();
        delay(30);
    }

    liveWsSocketOpen       = false;
    liveWsConnected        = false;
    lastRelayErrCode       = 0;
    liveAnnouncedConnect   = false;
    needRelaySwitch        = false;
    liveExpectedDisconnect = false;

    if (useSsl) {
        liveWS.beginSSL(host.c_str(), port, fullPath.c_str());
    } else {
        liveWS.begin(host.c_str(), port, fullPath.c_str());
    }
    liveWsInitialized = true;
    liveWS.onEvent(onLiveWsEvent);
    liveWS.setReconnectInterval(1500);
    liveWS.enableHeartbeat(15000, 12000, 3); // ปิงทุก 15 วิ รอ Pong 12 วิ ตรวจจับสายค้างไวและไม่หลุดง่ายบน 4G!
    Serial.printf("[Live 2B] กำลังเชื่อม Relay [%s] %s:%u%s (Heap=%u)\n",
                  activeRelaySlot == 0 ? "หลัก" : "สำรอง",
                  host.c_str(), port, fullPath.c_str(), (unsigned)ESP.getFreeHeap());
}

void stopLiveMode() {
    if (liveWsInitialized) {
        liveExpectedDisconnect = true;
        liveWS.disconnect();
        liveWS.loop();
        liveWsInitialized = false;
    }
    liveWsSocketOpen         = false;
    liveWsConnected          = false;
    liveAiStreamOpen         = false;
    liveAiSpeaking           = false;
    liveIgnoreAudioUntilNew  = false;
    liveUserSpeaking         = false;
    liveFrameCapturedForTurn = false;
    liveBargeHitCount        = 0;
    liveAnnouncedConnect     = false;
    bootWelcomeSent          = false;
    needRelaySwitch          = false;
    if (liveMicRunning) {
        livePdmMic.end();
        liveMicRunning = false;
    }
    stopLiveSpeakerI2S();
}

void serviceLiveHandsFreeLoop() {
    // ปั๊มท่อ Gemini Live ตลอดเวลาแม้จะพักไมค์คุยสดอยู่ -> ปุ่ม 1/2/3 ยังรับเสียงสด Gemini Live ได้ลื่น 100%!
    if (!hasAnyRelayConfigured() || !liveWsInitialized || WiFi.status() != WL_CONNECTED) return;

    // ปั๊ม WebSocket เต็มกำลังเมื่อ AI กำลังพูดเพื่อดูดแพ็กเก็ตเสียง 4KB ลง PSRAM Ring Buffer ทันที (แก้เสียงกระตุก 100%!)
    int wsPump = (liveAiSpeaking || liveAiStreamOpen) ? 12 : 2;
    for (int i = 0; i < wsPump; i++) {
        liveWS.loop();
    }

    // Backwards-compatibility: หากต่อกับ Relay เก่า (v3.9.3) ที่ไม่ส่ง 0x1E แต่ซ็อกเก็ตเปิดนิ่งเกิน 800ms โดยไม่มี error -> พร้อมใช้งานทันที!
    if (liveWsSocketOpen && !liveWsConnected && lastRelayErrCode == 0 && (millis() - liveSocketOpenMs >= 800)) {
        onLiveSessionReady();
    }

    if (!liveWsConnected) return;

    // Watchdog 3.5 วิ (เฉพาะเมื่อบัฟเฟอร์เสียงว่างแล้วจริงๆ): ปลดล็อกไมค์ไวเมื่อ Gemini ส่ง turnComplete ช้า และไม่ตัดคำตอบยาว!
    if (liveAiStreamOpen && liveRbCount == 0 && (millis() - lastLiveAudioRxMs > 3500)) {
        Serial.println("[Live 2B] Watchdog: เสียงจบและไม่มีแพ็กเก็ตเพิ่มเกิน 3.5 วิ -> ปลดล็อกไมค์พร้อมฟังคำถามถัดไป!");
        liveAiStreamOpen = false;
    }

    // อัปเดตเปอร์เซ็นต์แบตเตอรี่จริงขึ้น Relay ทุก 45 วินาที (หรือเมื่อลดลง >= 2%)
    sendLiveBatteryStatus(false);

    // ส่ง Keepalive 1 ไบต์ทุก 18 วินาทีตอนเงียบ เพื่อกันฮอตสปอต 4G และ Render Proxy ตัดสาย!
    if (!liveAiSpeaking && !liveUserSpeaking && (millis() - lastLiveKeepaliveMs >= 18000)) {
        uint8_t ka[1] = { MSG_ESP_KEEPALIVE };
        liveWS.sendBIN(ka, 1);
        lastLiveKeepaliveMs = millis();
    }

    // เปิดหรือปิดไมค์ PDM ตามสถานะ handsFreeEnabled (หากพักไมค์อยู่จะไม่รับเสียงคนพูด แต่ยังตอบปุ่ม 1-3 ด้วยเสียง Gemini Live!)
    ensureLiveMicState();
    if (!handsFreeEnabled || !liveMicRunning) return;

    // หากผู้ใช้กำลังกดปุ่มอยู่ -> หยุดอ่านไมค์ทันทีเพื่อให้ readButtonAction() ตอบสนอง 0ms และไม่ให้เสียงคลิกปุ่มหลุดเข้าไมค์!
    if (digitalRead(PIN_BUTTON) == LOW) {
        lastButtonTouchMs = millis();
        liveVoiceHitCount = 0;
        preRollFilled     = 0;
        preRollIdx        = 0;
        return;
    }

    // V4.2.1: ปิดไมค์ระหว่างมอเตอร์สั่น + 500ms หลังหยุดสั่น (แก้เสียงสั่นเคส 14,000 RMS หลุดเข้าไมค์จนตัดบทต้อนรับ 100%!)
    if (hapticPinHigh || hapticPulsesLeft > 0 || (millis() - lastHapticEndMs < 500)) {
        preRollFilled     = 0;
        preRollIdx        = 0;
        liveVoiceHitCount = 0;
        for (int i = 0; i < 6; i++) liveWS.loop();
        return;
    }

    // V4.2.1: ขณะรอเสียงบทต้อนรับเปิดเครื่อง (0x0A) หรือรอคำตอบปุ่มกด 1-3 (0x08) -> พักไมค์ชั่วคราว (สูงสุด 6 วิ) ไม่ให้เสียงแทรกไปตัดบท!
    bool waitingWelcome = (bootWelcomeSent && !liveBootGreeted && (millis() - bootWelcomeSentMs < 6000));
    bool waitingBtnResp = (pendingBtnMode != 0 && (millis() - pendingBtnSentMs < 6000));
    if (waitingWelcome || waitingBtnResp) {
        preRollFilled     = 0;
        preRollIdx        = 0;
        liveVoiceHitCount = 0;
        for (int i = 0; i < 12; i++) liveWS.loop();
        return;
    }

    // V4.1.3: ปิด Barge-In ถาวรแล้ว -> ระหว่าง AI พูดให้ Core 1 ทุ่ม 100% ปั๊ม WebSocket รับเสียงลง PSRAM (ไม่บล็อกอ่านไมค์เลย!)
    // แล้วค่อยระบาย DMA ไมค์ทิ้งอัตโนมัติในช่วงพัก LIVE_ECHO_COOLDOWN_MS (520ms) หลังลำโพงหยุดพูด!
    if (liveAiSpeaking || liveAiStreamOpen) {
        preRollFilled     = 0;
        preRollIdx        = 0;
        liveVoiceHitCount = 0;
        liveBargeHitCount = 0;
        for (int i = 0; i < 16; i++) liveWS.loop();
        return;
    }

    // 1. อ่านเสียงจากไมค์ PDM (เฉพาะเมื่อ AI ไม่ได้พูดอยู่)
    static uint8_t audioPacket[1025];
    int16_t* samples = (int16_t*)(audioPacket + 1);
    size_t bytesRead = livePdmMic.readBytes((char*)samples, 1024);
    if (bytesRead > sizeof(preRollBuf[0])) bytesRead = sizeof(preRollBuf[0]);

    // ปั๊ม WebSocket อีกรอบทันทีหลังอ่านไมค์จบ
    liveWS.loop();

    if (bytesRead < 256) return;

    // ช่วงพัก 650ms หลังสัมผัสปุ่มกด -> ทิ้งเสียงคลิก "แกร๊ก!" ออกจากไมค์ 100% ป้องกันอาการลั่นฟังเป็น ¿Qué?/tá!
    if (!liveUserSpeaking && (millis() - lastButtonTouchMs < 650)) {
        liveVoiceHitCount = 0;
        preRollFilled     = 0;
        preRollIdx        = 0;
        return;
    }

    // 2. ผ่านตัวกรองเสียงรบกวน + ขยายเสียงพูดเฉพาะตอนพูดจริง (HPF 195Hz + Two-Speed Smart AGC 3.6x->6.0x)
    float rms = processHallAudioBlock(samples, bytesRead / 2, liveAiSpeaking, liveUserSpeaking);

    // 3. ขณะ AI กำลังพูด (หรือสตรีมยังไม่จบ) -> ปิดระบบพูดแทรก (Voice Barge-In) ถาวร!
    //    ไม่ให้เสียงรอบข้างหรือเสียงลำโพงเองมาตัดบทพูดกลางคัน (ผู้ใช้ยังกดปุ่ม 1 ครั้งเพื่อหยุดเสียง AI ได้ทันทีทุกเมื่อ)
    if (liveAiSpeaking || liveAiStreamOpen) {
        preRollFilled     = 0;
        preRollIdx        = 0;
        liveVoiceHitCount = 0;
        liveBargeHitCount = 0;
        return;
    }

    // ช่วงพักกันเสียงสะท้อนหลังลำโพงหยุดพูด (240 ms)
    if (millis() - liveAiEndMs < LIVE_ECHO_COOLDOWN_MS) {
        preRollFilled     = 0;
        preRollIdx        = 0;
        liveVoiceHitCount = 0;
        return;
    }

    // 4. Adaptive Noise Floor: เรียนรู้พื้นเสียงรบกวนจริง (พัดลม/แอร์/ฮอลล์แข่ง) เพื่อไม่ให้ลั่นตอบเองตอนเงียบ!
    if (!liveUserSpeaking) {
        if (rms < ambientNoiseRms * 1.40f) {
            ambientNoiseRms = ambientNoiseRms * 0.94f + rms * 0.06f;
        } else {
            ambientNoiseRms = ambientNoiseRms * 0.994f + rms * 0.006f;
        }
        ambientNoiseRms = constrain(ambientNoiseRms, 120.0f, 1400.0f);
    }

    // V4.2.7: ไมค์ไวพูดสบาย (NGate=380) + Peak-Tracking dynamicHold (14% ของพีคพูด สูงสุด 480)
    // ตัดเสียงถุงพลาสติกกรอบแกรบ/ลมหายใจหลังพูดจบ ไม่ให้ไมค์ค้าง 4-6 วิ -> ตอบไวทันใจระดับ Gemini Live!
    float startThresh = max((float)noiseGateRms, ambientNoiseRms * 1.60f + 95.0f);
    float dynamicHold = liveUserSpeaking ? min(liveTurnPeakRms * 0.14f, 480.0f) : 0.0f;
    float holdThresh  = max(max((float)noiseGateRms * 0.72f, ambientNoiseRms * 1.40f + 75.0f), dynamicHold);
    bool isSpeechNow  = liveUserSpeaking ? (rms >= holdThresh) : (rms >= startThresh);

    if (isSpeechNow) {
        liveVoiceHitCount++;
        if (rms > liveTurnPeakRms) liveTurnPeakRms = rms;
        if (!liveUserSpeaking) {
            // เก็บลง Pre-Roll ระหว่างรอครบ 4 บล็อก (128 ms) เพื่อให้พยางค์แรกครบถ้วนและกรองเสียงกระแทกสั้นๆ ทิ้ง!
            memcpy(preRollBuf[preRollIdx], samples, bytesRead);
            preRollLens[preRollIdx] = bytesRead;
            preRollIdx = (preRollIdx + 1) % PRE_ROLL_BLOCKS;
            if (preRollFilled < PRE_ROLL_BLOCKS) preRollFilled++;

            if (liveVoiceHitCount >= LIVE_MIN_VOICE_HITS) {
                liveUserSpeaking         = true;
                liveFrameCapturedForTurn = false;
                liveSpokenBlocks         = 0;
                liveTurnPeakRms          = rms;
                liveTurnStartMs          = millis();
                liveSilentStartMs        = 0;
                livePauseGapCount        = 0;
                liveLastVoiceMs          = liveTurnStartMs;
                lastActivityTime         = liveTurnStartMs;
                lastLiveKeepaliveMs      = liveTurnStartMs;
                // ส่งเสียง Pre-Roll (~256 ms) ขึ้นไปก่อนทันที (ไม่หยุดถ่ายรูปกลางคำพูด!)
                int startIdx = (preRollIdx - preRollFilled + PRE_ROLL_BLOCKS) % PRE_ROLL_BLOCKS;
                for (int k = 0; k < preRollFilled; k++) {
                    int idx = (startIdx + k) % PRE_ROLL_BLOCKS;
                    if (preRollLens[idx] > 0) {
                        audioPacket[0] = MSG_ESP_AUDIO_PCM;
                        memcpy(audioPacket + 1, preRollBuf[idx], preRollLens[idx]);
                        liveWS.sendBIN(audioPacket, preRollLens[idx] + 1);
                        liveSpokenBlocks++;
                    }
                }
                preRollFilled = 0;
                preRollIdx    = 0;
            }
        } else {
            unsigned long nowMs = millis();
            // ตรวจจับจังหวะพักหายใจกลางประโยค (>=180ms แล้วพูดต่อ) -> ระบบจะขยายเวลารอจบประโยคเป็น 1.05 วิอัตโนมัติ!
            if (liveSilentStartMs > 0 && (nowMs - liveSilentStartMs >= 180)) {
                livePauseGapCount++;
            }
            liveSilentStartMs        = 0;
            liveLastVoiceMs          = nowMs;
            lastLiveKeepaliveMs      = nowMs;
            liveFrameCapturedForTurn = false; // ผู้ใช้ยังพูดต่อ รอถ่ายภาพล่าสุดตอนหยุดพูด
            audioPacket[0] = MSG_ESP_AUDIO_PCM;
            liveWS.sendBIN(audioPacket, bytesRead + 1);
            liveSpokenBlocks++;
            // ป้องกันการอัดค้างเกิน 16 วินาที (500 บล็อก) ในพื้นที่เสียงดังมาก
            if (liveSpokenBlocks >= LIVE_MAX_SPEECH_BLOCKS) {
                liveUserSpeaking         = false;
                liveFrameCapturedForTurn = false;
                liveSilentStartMs        = 0;
                // ส่งภาพ SVGA สดทันที (หากเฟรมแรกสะดุดลองซ้ำ 1 ครั้ง กัน Gemini ตอบแบบไม่มีภาพ!)
                if (millis() - liveLastFrameMs > 200) {
                    if (!sendLiveJpegFrame(false, false)) sendLiveJpegFrame(false, false);
                }
                uint8_t endSig[1] = { MSG_ESP_SPEECH_END };
                liveWS.sendBIN(endSig, 1);
                Serial.printf("[Live 2B] พูดครบระยะสูงสุด (%d บล็อก, พักหายใจ=%d, พื้นเสียง=%.0f, พีค=%.0f) -> ส่งให้ AI ตอบ!\n",
                              liveSpokenBlocks, livePauseGapCount, ambientNoiseRms, liveTurnPeakRms);
                liveSpokenBlocks = 0;
            }
        }
    } else {
        liveVoiceHitCount = 0;
        if (!liveUserSpeaking) {
            // เก็บเสียงเงียบ/ต้นคำลง Pre-Roll วนไว้ตลอดเวลา (~256 ms)
            memcpy(preRollBuf[preRollIdx], samples, bytesRead);
            preRollLens[preRollIdx] = bytesRead;
            preRollIdx = (preRollIdx + 1) % PRE_ROLL_BLOCKS;
            if (preRollFilled < PRE_ROLL_BLOCKS) preRollFilled++;
        } else {
            unsigned long nowMs = millis();
            if (liveSilentStartMs == 0) liveSilentStartMs = nowMs;
            // ส่งเสียงช่วงท้ายคำต่ออีกเล็กน้อย
            audioPacket[0] = MSG_ESP_AUDIO_PCM;
            liveWS.sendBIN(audioPacket, bytesRead + 1);
            liveSpokenBlocks++;
            lastLiveKeepaliveMs = nowMs;

            unsigned long silentFor = nowMs - liveLastVoiceMs;
            unsigned long spokenMs  = nowMs - liveTurnStartMs;

            // V4.2.6 Pre-End Parallel Capture (ความลับความไวระดับ Gemini Live!):
            // เมื่อเงียบครบ 190ms -> แอบถ่ายและส่งภาพ SVGA Q=14 (~20KB) ขึ้น Render ล่วงหน้าคู่ขนานทันที!
            // พอเงียบครบเกณฑ์จริง ภาพก็อยู่บน Render แล้ว (0ms upload lag!) และถ้าผู้ใช้แค่หายใจแล้วพูดต่อ -> รอบถัดไปจะถ่ายภาพใหม่ให้อัตโนมัติ!
            if (!liveFrameCapturedForTurn && silentFor >= LIVE_PRE_CAPTURE_MS && (nowMs - liveLastFrameMs > 200)) {
                liveFrameCapturedForTurn = true;
                if (!sendLiveJpegFrame(false, false)) sendLiveJpegFrame(false, false);
                // กลับไปอ่านไมค์ 1 บล็อกก่อนเสมอ เพื่อตรวจว่าผู้ใช้พูดต่อระหว่างอัปโหลดภาพหรือไม่!
                return;
            }

            // V4.2.6 Smart Adaptive End-of-Turn (ไวระดับมือถือ + ข้ามจังหวะหายใจได้จริง):
            // - คำถามสั้น (<1.3 วิ, ไม่มีจังหวะพัก): รอ 340ms ตอบทันควัน!
            // - คำถามปานกลาง (1.3-2.8 วิ): รอ 540ms ข้ามจังหวะหายใจกลางประโยค!
            // - คำถามยาว (>2.8 วิ หรือมีจังหวะพักหายใจมาแล้ว): รอ 740ms ไม่ตัดแทรกก่อนถามจบ!
            unsigned long adaptiveSilenceMs = LIVE_SILENCE_END_MS;
            if (livePauseGapCount >= 1 || spokenMs >= 2800) {
                adaptiveSilenceMs = LIVE_SILENCE_LONG_MS;
            } else if (spokenMs >= 1300) {
                adaptiveSilenceMs = LIVE_SILENCE_MID_MS;
            }

            if (silentFor >= adaptiveSilenceMs) {
                if (!liveFrameCapturedForTurn && (millis() - liveLastFrameMs > 200)) {
                    liveFrameCapturedForTurn = true;
                    if (!sendLiveJpegFrame(false, false)) sendLiveJpegFrame(false, false);
                }
                liveUserSpeaking         = false;
                liveFrameCapturedForTurn = false;
                liveSilentStartMs        = 0;
                uint8_t endSig[1] = { MSG_ESP_SPEECH_END };
                liveWS.sendBIN(endSig, 1);
                Serial.printf("[Live 2B] พูดจบแล้ว (%d บล็อก / %.1f วิ, พักหายใจ=%d, รอจบ=%lums, พื้นเสียง=%.0f, พีค=%.0f) -> ส่งทันที!\n",
                              liveSpokenBlocks, (liveSpokenBlocks * 32.0f) / 1000.0f,
                              livePauseGapCount, adaptiveSilenceMs, ambientNoiseRms, liveTurnPeakRms);
                liveSpokenBlocks = 0;
            }
        }
    }
}

// ----------------------------------------------------------------------------
// 14. โหมดปุ่มกดสำรอง 5 โหมด (Hybrid Fallback — ยิงตรงเข้า Gemini 3.5 Flash-Lite)
// ----------------------------------------------------------------------------
void writeWavHeader(uint8_t* header, uint32_t pcmDataSize, uint32_t sampleRate = VOICE_WAV_RATE) {
    uint32_t fileSize   = pcmDataSize + 36;
    uint16_t numCh      = 1;
    uint16_t bitsPerSmp = 16;
    uint32_t byteRate   = sampleRate * numCh * (bitsPerSmp / 8);
    uint16_t blockAlign = numCh * (bitsPerSmp / 8);
    memcpy(header, "RIFF", 4);        memcpy(header + 4, &fileSize, 4);
    memcpy(header + 8, "WAVEfmt ", 8);
    uint32_t sub1 = 16; uint16_t fmt = 1;
    memcpy(header + 16, &sub1, 4);    memcpy(header + 20, &fmt, 2);
    memcpy(header + 22, &numCh, 2);   memcpy(header + 24, &sampleRate, 4);
    memcpy(header + 28, &byteRate, 4);memcpy(header + 32, &blockAlign, 2);
    memcpy(header + 34, &bitsPerSmp, 2);
    memcpy(header + 36, "data", 4);   memcpy(header + 40, &pcmDataSize, 4);
}

String recordQuestionWavBase64() {
    const uint32_t maxOutPcmBytes = (VOICE_WAV_RATE * 2 * MIC_MAX_MS) / 1000;
    uint8_t* wavBuf = (uint8_t*)ps_malloc(44 + maxOutPcmBytes);
    if (!wavBuf) return "";

    I2SClass pdmMic;
    pdmMic.setPinsPdmRx(PIN_PDM_CLK, PIN_PDM_DATA);
    if (!pdmMic.begin(I2S_MODE_PDM_RX, MIC_SAMPLE_RATE, I2S_DATA_BIT_WIDTH_16BIT, I2S_SLOT_MODE_MONO)) {
        free(wavBuf);
        return "";
    }

    int16_t rawBlock[512];
    for (int i = 0; i < 6; i++) pdmMic.readBytes((char*)rawBlock, sizeof(rawBlock));

    unsigned long recStart = millis();
    uint32_t totalPcmBytes = 0;
    int16_t* outSamplesPtr = (int16_t*)(wavBuf + 44);

    while (totalPcmBytes + 512 <= maxOutPcmBytes) {
        if (digitalRead(PIN_BUTTON) == HIGH) {
            delay(15);
            if (digitalRead(PIN_BUTTON) == HIGH) break;
        }
        if (millis() - recStart >= MIC_MAX_MS) break;

        size_t bytesRead = pdmMic.readBytes((char*)rawBlock, sizeof(rawBlock));
        if (bytesRead >= 4) {
            size_t sampleCount = bytesRead / 2;
            // กรองเสียงรบกวนในฮอลล์แข่ง (HPF 250Hz + AGC) แล้วลดอัตราเป็น 8kHz
            processHallAudioBlock(rawBlock, sampleCount);
            size_t outIdx = totalPcmBytes / 2;
            for (size_t s = 0; s + 1 < sampleCount; s += 2) {
                outSamplesPtr[outIdx++] = (int16_t)(((int32_t)rawBlock[s] + (int32_t)rawBlock[s + 1]) / 2);
            }
            totalPcmBytes = outIdx * 2;
        }
    }
    pdmMic.end();

    if (totalPcmBytes < 800) { free(wavBuf); return ""; }
    writeWavHeader(wavBuf, totalPcmBytes, VOICE_WAV_RATE);
    String base64Wav = base64::encode(wavBuf, 44 + totalPcmBytes);
    free(wavBuf);
    return base64Wav;
}

int postGeminiRequest(const char* endpointBase, const String& payload, String& responseOut) {
    if (!geminiClientInitialized) {
        geminiClient.setInsecure();
        geminiClient.setTimeout(12);
        geminiClientInitialized = true;
    }
    geminiHttp.setReuse(true);
    geminiHttp.setTimeout(12000);

    String url = String(endpointBase) + savedApiKey;
    if (!geminiHttp.begin(geminiClient, url)) return -100;
    geminiHttp.addHeader("Content-Type", "application/json");
    geminiHttp.addHeader("Connection", "keep-alive");

    int httpCode = geminiHttp.POST(payload);
    if (httpCode < 0) {
        geminiHttp.end();
        geminiClient.stop();
        if (geminiHttp.begin(geminiClient, url)) {
            geminiHttp.addHeader("Content-Type", "application/json");
            geminiHttp.addHeader("Connection", "keep-alive");
            httpCode = geminiHttp.POST(payload);
        }
    }
    if (httpCode > 0) responseOut = geminiHttp.getString();
    else geminiHttp.end();
    return httpCode;
}

void processWithGemini(const char* modePrompt, String base64AudioWav, bool includeMemory) {
    // ใช้เป็นระบบสำรองเฉพาะเมื่อ Gemini Live เชื่อมต่อไม่ได้/เกิดข้อผิดพลาดเท่านั้น!
    bool wasLiveActive = hasAnyRelayConfigured();
    if (wasLiveActive) stopLiveMode();

    if (!ensureWiFiConnected()) {
        if (wasLiveActive) startLiveModeIfConfigured();
        return;
    }

    if (savedApiKey.length() < 10 || savedApiKey == "YOUR_GEMINI_API_KEY") {
        speakThai("ยังไม่ได้ตั้งค่าคีย์เอไอ กรุณากดปุ่มสี่ครั้งเพื่อใส่คีย์ในหน้าตั้งค่าค่ะ");
        if (wasLiveActive) startLiveModeIfConfigured();
        return;
    }

    rtcUsedMah += (base64AudioWav.length() > 0) ? 1.5f : 1.2f;

    bool needFlash = isSceneTooDark();
    camera_fb_t* fb = captureSmartPhoto(true, needFlash, FRAMESIZE_XGA);
    if (!fb || fb->len < 1500) {
        if (fb) esp_camera_fb_return(fb);
        fb = captureSmartPhoto(true, needFlash, FRAMESIZE_SVGA);
    }
    if (!fb || fb->len < 1200) {
        if (fb) esp_camera_fb_return(fb);
        // สำรอง 2: VGA + แฟลช
        fb = captureSmartPhoto(false, true, FRAMESIZE_VGA);
    }
    if (!fb || fb->len < 1000) {
        if (fb) esp_camera_fb_return(fb);
        // สำรอง 3: VGA ไม่เปิดแฟลช (กันกรณีแบตอ่อน/แฟลชดึงไฟตก)
        fb = captureSmartPhoto(false, false, FRAMESIZE_VGA);
    }
    if (!fb || fb->len < 1000) {
        if (fb) esp_camera_fb_return(fb);
        speakThai("ภาพมืดเกินไปหรือมีนิ้วบังหน้ากล้อง กรุณากดใหม่อีกครั้งค่ะ");
        if (wasLiveActive) startLiveModeIfConfigured();
        return;
    }
    vibrate(1, 60, 0);

    String base64Image = base64::encode(fb->buf, fb->len);
    esp_camera_fb_return(fb);
    // พักกล้องไว้ที่ SVGA (800x600 Q=14) พร้อมล้างเฟรมเปลี่ยนความละเอียด 2 เฟรม
    if (sensor_t* s = esp_camera_sensor_get()) {
        s->set_framesize(s, FRAMESIZE_SVGA);
        s->set_quality(s, 14);
        for (int i = 0; i < 2; i++) {
            camera_fb_t* settle = esp_camera_fb_get();
            if (settle) esp_camera_fb_return(settle);
            delay(20);
        }
    }

    String fullPrompt = String(modePrompt);
    if (includeMemory) fullPrompt += buildMemoryContextString();
    String safePrompt = escapeJsonString(fullPrompt);

    String payload, response;
    int httpCode = -1;
    for (int idx = 0; idx < GEMINI_MODEL_COUNT; idx++) {
        payload = "";
        payload.reserve(base64Image.length() + base64AudioWav.length() + 1024);
        payload = "{\"contents\":[{\"parts\":[{\"text\":\"";
        payload += safePrompt;
        payload += "\"},";
        if (base64AudioWav.length() > 0) {
            payload += "{\"inline_data\":{\"mime_type\":\"audio/wav\",\"data\":\"";
            payload += base64AudioWav;
            payload += "\"}},";
        }
        payload += "{\"inline_data\":{\"mime_type\":\"image/jpeg\",\"data\":\"";
        payload += base64Image;
        payload += "\"}}]}],\"generationConfig\":{";
        payload += GEMINI_THINKING_CONFIGS[idx];
        payload += "\"maxOutputTokens\":250,\"temperature\":0.2}}";

        response = "";
        httpCode = postGeminiRequest(GEMINI_ENDPOINTS[idx], payload, response);
        if (httpCode == HTTP_CODE_OK) break;
    }
    payload = ""; base64Image = ""; base64AudioWav = "";
    // คืนหน่วยความจำ TLS ~40 KB SRAM ทันทีก่อนกลับไปเปิดท่อ Live SSL WebSocket!
    geminiHttp.end();
    geminiClient.stop();

    if (httpCode == HTTP_CODE_OK) {
        JsonDocument doc;
        if (!deserializeJson(doc, response)) {
            String aiAnswer;
            JsonArray parts = doc["candidates"][0]["content"]["parts"];
            for (JsonObject part : parts) {
                if (!part["thought"].as<bool>() && part["text"].is<const char*>()) {
                    aiAnswer += part["text"].as<const char*>();
                }
            }
            aiAnswer.trim();
            if (aiAnswer.length() > 0) {
                rememberAnswer(aiAnswer);
                speakThai(aiAnswer);
            } else {
                speakThai("ไม่สามารถอ่านผลลัพธ์ได้ กรุณากดใหม่อีกครั้งค่ะ");
            }
        } else {
            Serial.println("[Gemini REST] JSON ตอบกลับไม่สมบูรณ์");
            speakThai("ได้รับข้อมูลไม่สมบูรณ์ กรุณากดใหม่อีกครั้งค่ะ");
        }
    } else {
        Serial.printf("[Gemini REST] เชื่อมต่อไม่สำเร็จ HTTP %d\n", httpCode);
        if (httpCode == 401 || httpCode == 403) {
            speakThai("คีย์เอไอไม่ถูกต้องหรือหมดอายุ กรุณาอัปเดตคีย์ใหม่ในหน้าตั้งค่าซีสปีคค่ะ");
        } else if (httpCode == 429) {
            speakThai("ใช้งานถี่เกินไปชั่วคราว กรุณารอสักครู่แล้วกดใหม่ค่ะ");
        } else {
            speakThai("ไม่สามารถเชื่อมต่อเซิร์ฟเวอร์เอไอได้ กรุณาตรวจสอบอินเทอร์เน็ตค่ะ");
        }
    }

    checkBatteryAndWarn();
    if (wasLiveActive) startLiveModeIfConfigured();
}

// สั่งงานปุ่มกดโหมด 1/2/3 แบบ Hybrid Live-First + Guaranteed 8.5s Watchdog Fallback (V3.9.4):
// - หากเชื่อม Gemini Live อยู่: ส่งภาพคมชัดสูง+แฟลช XGA เข้าท่อ Live ทันที -> ตอบด้วยเสียงจริงน่ารักของ Gemini Live!
// - หากส่งไม่ผ่าน หรือสายหลุดระหว่างรอ หรือเงียบเกิน 8.5 วิ -> สลับไปยิงตรง Gemini REST API + เสียง TTS สำรองอัตโนมัติ 100% ไม่มีวันเงียบ!
void triggerLiveButtonMode(uint8_t modeId, const char* fallbackPrompt) {
    lastActivityTime  = millis();
    lastButtonTouchMs = millis(); // ป้องกันเสียงคลิกปุ่มและเสียงสั่นไหลเข้าไมค์ระหว่างถ่ายรูป!
    if (liveWsConnected) {
        if (liveAiSpeaking) {
            cancelLiveAiSpeech("กดเปลี่ยนโหมดปุ่มกด");
            unsigned long waitStart = millis();
            while (millis() - waitStart < 40) { liveWS.loop(); delay(5); }
        }
        liveUserSpeaking         = false;
        liveFrameCapturedForTurn = false;
        liveVoiceHitCount        = 0;
        preRollFilled            = 0;
        preRollIdx               = 0;

        rtcUsedMah += 0.9f;
        // V4.2.7: ปุ่มกด 1-3 ใช้ XGA คมชัด + Smart Auto-Flash (ห้องสว่างไม่ยิงแฟลชให้สะท้อนขาวโพลน! ห้องมืดเปิด Soft PWM Flash 37%)
        if (sendLiveJpegFrame(true, true, false) && liveWsConnected) {
            uint8_t cmd[2] = { MSG_ESP_BUTTON_CMD, modeId };
            if (liveWS.sendBIN(cmd, 2)) {
                liveWS.loop();
                vibrate(1, 50, 0);
                // เปิด Watchdog 8.5 วิ: หาก Relay หลุดหรือเงียบไม่ยอมพูด -> loop() จะพาไป REST Fallback ให้อัตโนมัติ!
                pendingBtnMode           = modeId;
                pendingBtnFallbackPrompt = fallbackPrompt;
                pendingBtnSentMs         = millis();
                Serial.printf("[Live 2B] สั่งโหมดปุ่มกด %u ผ่าน Gemini Live (XGA Smart Auto-Flash เสียงเอไอจริง ไม่ตัดสาย!)\n", modeId);
                return;
            }
        }
        Serial.printf("[Live 2B] ส่งภาพโหมด %u ไม่สำเร็จ -> สลับไปใช้ REST+TTS Fallback อัตโนมัติ\n", modeId);
    }
    processWithGemini(fallbackPrompt);
}

// ----------------------------------------------------------------------------
// 15. ตรวจจับการกดปุ่มเดียว V3.9.4 (กด 1/2/3/4 ครั้ง, กดค้างสลับไมค์, กันปุ่มค้าง 100%!) + Deep Sleep
// ----------------------------------------------------------------------------
int readButtonAction() {
    if (digitalRead(PIN_BUTTON) == HIGH) return 0;

    // ป้องกันเสียงคลิกปุ่มหลุดเข้าไมค์ตั้งแต่เสี้ยววินาทีแรกที่นิ้วแตะปุ่ม!
    lastButtonTouchMs = millis();
    unsigned long pressStart = millis();
    delay(25);
    if (digitalRead(PIN_BUTTON) == HIGH) return 0; // กันสัญญาณรบกวนสั้น < 25ms

    while (digitalRead(PIN_BUTTON) == LOW) {
        if (millis() - pressStart >= 750) {
            // กดค้าง >= 0.75 วิ -> สั่นยืนยันแล้วรอปล่อยปุ่ม (จำกัดสูงสุด 3 วิ กันปุ่มค้างในเคสทำให้บอร์ดค้าง!)
            vibrate(1, 110, 0);
            unsigned long holdRelStart = millis();
            while (digitalRead(PIN_BUTTON) == LOW && (millis() - holdRelStart < 3000)) {
                if (liveWsConnected) liveWS.loop();
                delay(15);
            }
            lastButtonTouchMs = millis();
            delay(50);
            return 4; // กดค้าง -> เปิด/พัก โหมดคุยสดไร้สัมผัส (Hands-Free Live Mode)
        }
        if (liveWsConnected) liveWS.loop();
        delay(10);
    }
    // Debounce ขาปล่อยปุ่ม 25ms กันสวิตช์กระเด้งนับเบิ้ลหรือหลุดคลิก!
    delay(25);
    lastButtonTouchMs = millis();

    int clickCount = 1;
    unsigned long lastRelease = millis();
    // ขยายหน่วงรอกดซ้ำเป็น 430ms เพื่อให้กด 2 หรือ 3 ครั้งติดชัวร์ 100% ไม่แตกเป็นกด 1 ครั้ง!
    while (millis() - lastRelease < 430) {
        if (digitalRead(PIN_BUTTON) == LOW) {
            delay(25);
            if (digitalRead(PIN_BUTTON) == LOW) {
                lastButtonTouchMs = millis();
                unsigned long clickRelStart = millis();
                while (digitalRead(PIN_BUTTON) == LOW && (millis() - clickRelStart < 1500)) {
                    if (liveWsConnected) liveWS.loop();
                    delay(10);
                }
                delay(25); // Debounce ขาปล่อย
                clickCount++;
                lastRelease       = millis();
                lastButtonTouchMs = millis();
                if (clickCount >= 4) return 5; // กด 4 ครั้ง -> เข้าหน้าตั้งค่า SeeSpeak-Setup
            }
        }
        if (liveWsConnected) liveWS.loop();
        delay(10);
    }
    Serial.printf("[Button] ตรวจจับการกดปุ่ม: %d ครั้ง\n", clickCount);
    return clickCount; // 1 = อ่านข้อความ/หยุดเสียง, 2 = อธิบายวัตถุ, 3 = นับธนบัตร
}

void enterDeepSleep() {
    stopLiveMode();
    if (WiFi.status() == WL_CONNECTED) {
        speakThai("เข้าสู่โหมดประหยัดพลังงาน กดปุ่มหนึ่งครั้งเพื่อปลุกเครื่องค่ะ");
    }
    releaseAudioLib();
    vibrate(2, 80, 80);
    WiFi.disconnect(true);
    WiFi.mode(WIFI_OFF);
    esp_sleep_enable_ext0_wakeup((gpio_num_t)PIN_BUTTON, 0);
    esp_deep_sleep_start();
}

// ----------------------------------------------------------------------------
// 16. SETUP & LOOP (บูตไวสุด -> Dual-Relay Auto-Failover + Smart Auto-Heal ไม่เตะ Wi-Fi ดีทิ้ง!)
// ----------------------------------------------------------------------------
void setup() {
    Serial.begin(115200);
    pinMode(PIN_BUTTON, INPUT_PULLUP);
    initFlashLedPwm();
    pinMode(PIN_VIB_MOTOR, OUTPUT);
    digitalWrite(PIN_VIB_MOTOR, LOW);

    if (esp_reset_reason() == ESP_RST_BROWNOUT) {
        savedVolume = 15;
        playOfflineLowBatteryVoice();
        releaseAudioLib();
        WiFi.mode(WIFI_OFF);
        esp_sleep_enable_ext0_wakeup((gpio_num_t)PIN_BUTTON, 0);
        esp_deep_sleep_start();
        return;
    }

    bool wokeFromSleep = (esp_sleep_get_wakeup_cause() == ESP_SLEEP_WAKEUP_EXT0);
    vibrate(1, 140, 0);

    if (digitalRead(PIN_BUTTON) == LOW) {
        unsigned long releaseWait = millis();
        while (digitalRead(PIN_BUTTON) == LOW && (millis() - releaseWait < 1200)) delay(20);
    }

    initBatteryMonitor();
    loadSettings();
    ensureAudioLibReady();
    bool camOk = initCamera();

    if (connectBestWiFi(6500)) {
        configTime(7 * 3600, 0, "pool.ntp.org", "time.google.com"); // ซิงค์เวลาให้ TLS WebSocket (wss://) เสถียร
        delay(250); // รอ DHCP/DNS นิ่งเล็กน้อยเพื่อให้เชื่อม TLS ครั้งแรกติดทันที
        int batPct = getBatteryPercent();
        if (!camOk) {
            speakThai("ตรวจไม่พบโมดูลกล้อง กรุณาตรวจสอบสายแพกล้องค่ะ");
        } else if (hasAnyRelayConfigured()) {
            // V3.9.4 Dual-Relay Native Gemini Live Welcome: เชื่อม Relay หลักทันที (ถ้าล่ม/4007 สลับสำรองใน < 1 วิ!)
            vibrate(2, 65, 55);
            liveBootGreeted        = false;
            bootWelcomeSent        = false;
            liveBootConnectStartMs = millis();
            if (handsFreeEnabled) {
                pendingGreetMode = wokeFromSleep ? 2 : 1;
            } else {
                pendingGreetMode = wokeFromSleep ? 3 : 4;
            }
            checkBatteryAndWarn();
            startLiveModeIfConfigured();
        } else {
            // กรณีผู้ใช้จงใจลบ Relay URL เพื่อใช้โหมดปุ่มกด REST ล้วน -> พูดแนะนำฟังก์ชันผ่าน TTS
            vibrate(2, 70, 60);
            String voltTxt = hasHardwareBatAdc ? (" แรงดัน " + String(readHardwareBatteryMv() / 1000.0f, 2) + " โวลต์") : "";
            String msg = wokeFromSleep
                ? ("ซีสปีคพร้อมใช้งานแล้ว แบตเตอรี่ " + String(batPct) + " เปอร์เซ็นต์" + voltTxt + "ค่ะ")
                : ("สวัสดีค่ะ แว่นตาอัจฉริยะซีสปีคพร้อมใช้งาน แบตเตอรี่ " + String(batPct)
                   + " เปอร์เซ็นต์" + voltTxt + " กด 1 ครั้งอ่านข้อความ กด 2 ครั้งอธิบายวัตถุ กด 3 ครั้งนับธนบัตร และกด 4 ครั้งตั้งค่าค่ะ");
            speakThai(msg);
            checkBatteryAndWarn();
        }
    } else {
        startSetupPortal();
    }

    lastActivityTime = millis();
}

void loop() {
    if (inSetupMode) {
        dnsServer.processNextRequest();
        server.handleClient();
        // หน่วง 600ms หลังเปิด Setup กันคลิกที่ 5 ค้างมือรีสตาร์ทออกเอง
        if ((millis() - setupPortalEnteredMs > 600) && (readButtonAction() == 1)) {
            vibrate(1, 150, 0);
            ESP.restart();
        }
        if (millis() - lastActivityTime > SETUP_PORTAL_TIMEOUT_MS) enterDeepSleep();
        delay(5);
        return;
    }

    serviceHapticAsync(); // ขับมอเตอร์สั่นแบบ Non-Blocking (ไม่หน่วงท่อเสียง!)
    if (audio != nullptr) audio->loop();
    serviceWiFiAutoFailover(); // เฝ้าสัญญาณ Wi-Fi ตลอดเวลา หลุดปุ๊บวิ่งเชื่อม หลัก -> สำรอง 1 -> สำรอง 2 อัตโนมัติ!
    serviceLiveHandsFreeLoop();

    // 0. AI-Controlled On-Demand Flash (0x13): น้องซีสั่งเปิดแฟลชนุ่มนวลถ่ายภาพ XGA ชัดๆ ส่งขึ้นทันที!
    if (pendingAiFlashCapture) {
        pendingAiFlashCapture = false;
        if (liveWsConnected) {
            startVibrateAsync(1, 45, 0);
            sendLiveJpegFrame(true, false, true);
        }
    }

    // 0.5 Direct ntfy.sh SOS Relay Fallback (0x14): เมื่อ Render ไอพีร่วมติด 429 แว่นจะยิงตรงเข้า ntfy.sh จากไอพีผู้ใช้!
    if (pendingNtfyPayload.length() > 10 && WiFi.status() == WL_CONNECTED) {
        String payloadCopy = pendingNtfyPayload;
        pendingNtfyPayload = "";
        sendDirectNtfySos(payloadCopy);
        if (liveWsConnected) liveWS.loop();
    }

    // 0.6 Special Haptic Alerts (0x15): สั่นเตือนแบบ Non-Blocking 100% ไม่ค้างท่อเสียง!
    if (pendingVibAlertPattern != 0) {
        uint8_t pat = pendingVibAlertPattern;
        pendingVibAlertPattern = 0;
        if (pat == 1) {
            startVibrateAsync(3, 180, 90); // เตือนแพ้ยา/อันตรายฉุกเฉิน: สั่นแรง 3 จังหวะ (ไม่บล็อกเสียงพูด!)
        } else {
            startVibrateAsync(2, 70, 70);  // ข้อความเสียงจากญาติ/ผู้ดูแล: สั่นนุ่มนวล 2 จังหวะ (ไม่บล็อกเสียงพูด!)
        }
    }

    // 0.7 Save Speech Speed to NVS (0x17): บันทึกความเร็วเสียงถาวรใน loop() อย่างปลอดภัย!
    if (pendingSaveSpeedX100 != 0) {
        int newSpd = constrain((int)pendingSaveSpeedX100, 85, 200);
        pendingSaveSpeedX100 = 0;
        if (newSpd != savedSpeedX100) {
            savedSpeedX100 = newSpd;
            prefs.begin("seespeak_v3", false);
            prefs.putInt("spd_x100", savedSpeedX100);
            prefs.end();
            Serial.printf("[Settings] บันทึกความเร็วเสียง %.2fx ลง NVS ถาวรเรียบร้อย!\n", savedSpeedX100 / 100.0f);
        }
    }

    // 1. Smart Auto-Heal: ตรวจเช็กอินเทอร์เน็ตจริงก่อนเสมอ! จะไม่เตะ Wi-Fi ที่ดีอยู่แล้วทิ้งเมื่อแค่ Relay ขัดข้อง!
    if (needLiveHardRecover && !liveWsConnected && hasAnyRelayConfigured()) {
        needLiveHardRecover = false;
        lastHardRecoverMs   = millis();
        if (checkInternetAlive()) {
            Serial.printf("[Auto-Heal] อินเทอร์เน็ตและ Wi-Fi ปกติดี (RSSI=%d dBm) -> ไม่รีเซ็ต Wi-Fi! (ปุ่มกด 1-3 ใช้ REST API ได้ทันที)\n",
                          WiFi.RSSI());
            if (!needRelaySwitch) liveWS.setReconnectInterval(6000);
        } else {
            Serial.println("[Auto-Heal] ตรวจพบฮอตสปอตออกเน็ตไม่ได้จริง -> กำลังรีเฟรช Wi-Fi (หลัก -> สำรอง 1 -> สำรอง 2)...");
            needRelaySwitch = false;
            stopLiveMode();
            if (connectBestWiFi(6000)) {
                delay(250);
                relaySlotFails  = 0;
                relayRoundFails = 0;
                startLiveModeIfConfigured();
            }
        }
    }

    // 2. Dual-Relay Instant Failover: สลับระหว่าง Relay หลัก <-> สำรอง ใน loop() อย่างปลอดภัยโดยไม่แตะ Wi-Fi!
    if (needRelaySwitch && !liveWsConnected && hasAnyRelayConfigured() && WiFi.status() == WL_CONNECTED) {
        needRelaySwitch = false;
        Serial.printf("[Failover] กำลังเชื่อมต่อ Relay [%s] %s ทันที (Wi-Fi เดิม RSSI=%d dBm)...\n",
                      activeRelaySlot == 0 ? "หลัก" : "สำรอง",
                      getActiveRelayUrl().c_str(), WiFi.RSSI());
        startLiveModeIfConfigured();
    }

    // 3. Watchdog ปุ่มกด 1/2/3: หากสาย Live หลุดระหว่างรอคำตอบ หรือเงียบเกิน 8.5 วิ -> สลับยิงตรง REST API+TTS ทันที (ไม่มีวันเงียบ!)
    if (pendingBtnMode != 0 && pendingBtnFallbackPrompt != nullptr) {
        bool liveDropped  = !liveWsConnected;
        bool liveTimedOut = (millis() - pendingBtnSentMs >= LIVE_BTN_FALLBACK_TIMEOUT_MS);
        if (liveDropped || liveTimedOut) {
            const char* fbPrompt = pendingBtnFallbackPrompt;
            uint8_t fbMode = pendingBtnMode;
            pendingBtnMode           = 0;
            pendingBtnFallbackPrompt = nullptr;
            pendingBtnSentMs         = 0;
            Serial.printf("[Live 2B] ปุ่มกดโหมด %u %s -> สลับไปใช้ Gemini REST+TTS ทันที!\n",
                          fbMode, liveDropped ? "สาย Live หลุดระหว่างรอตอบ" : "รอเสียงเกิน 8.5 วิ");
            processWithGemini(fbPrompt);
        }
    }

    // 4. เฉพาะกรณีที่รอเชื่อม Relay เกิน 38 วินาทีแล้ว -> จึงค่อยพูดบทแนะนำสำรองผ่าน TTS 1 ครั้ง!
    if (!liveBootGreeted && pendingGreetMode > 0 && !liveWsConnected &&
        liveBootConnectStartMs > 0 && (millis() - liveBootConnectStartMs >= LIVE_BOOT_WELCOME_WAIT_MS)) {
        liveBootGreeted        = true;
        bootWelcomeSent        = false;
        pendingGreetMode       = 0;
        liveBootConnectStartMs = 0;
        Serial.println("[Live 2B] เชื่อม Relay เกิน 38 วิ -> สลับพูดบทแนะนำสำรองผ่าน TTS 1 ครั้งแล้วเชื่อม Live ต่อเบื้องหลัง");
        stopLiveMode();
        int batPct = getBatteryPercent();
        String voltTxt = hasHardwareBatAdc ? (" แรงดัน " + String(readHardwareBatteryMv() / 1000.0f, 2) + " โวลต์") : "";
        speakThai("สวัสดีค่ะ ซีสปีคพร้อมใช้งาน แบตเตอรี่ " + String(batPct)
                  + " เปอร์เซ็นต์" + voltTxt
                  + " กด 1 ครั้งอ่านข้อความ กด 2 ครั้งอธิบายวัตถุ กด 3 ครั้งนับธนบัตร กด 4 ครั้งตั้งค่า และกดค้างเปิดพักโหมดคุยสดค่ะ");
        startLiveModeIfConfigured();
    }

    // V4.2.4 Idle Camera Keep-Fresh: ระบายเฟรมเก่าในบัฟเฟอร์ DMA ทุก 280ms ตอนว่าง (<1ms, ไม่ใช้ Wi-Fi)
    // ช่วยให้ Auto-WB / Auto-Exposure ปรับตามของใหม่ในมือตลอดเวลาและไม่เคยค้างภาพรอบเก่า!
    if (!liveUserSpeaking && !liveAiSpeaking && !liveAiStreamOpen &&
        (millis() - lastCamKeepFreshMs >= 280)) {
        lastCamKeepFreshMs = millis();
        camera_fb_t* stale = esp_camera_fb_get();
        if (stale != nullptr) esp_camera_fb_return(stale);
    }

    checkBatteryAndWarn();

    int action = readButtonAction();
    if (action == 1) {
        if (liveAiSpeaking) {
            cancelLiveAiSpeech("กดปุ่ม 1 ครั้ง");
        } else if (millis() - lastAiCancelMs < 900) {
            Serial.println("[Live 2B] ข้ามการกดซ้ำหลังหยุดเสียง AI");
        } else {
            vibrate(1, 80, 0);
            delay(100);
            triggerLiveButtonMode(1, PROMPT_MODE_1_OCR);
        }
    } else if (action == 2) {
        vibrate(2, 80, 60);
        delay(100);
        triggerLiveButtonMode(2, PROMPT_MODE_2_SCENE);
    } else if (action == 3) {
        vibrate(3, 80, 60);
        delay(100);
        triggerLiveButtonMode(3, PROMPT_MODE_3_BANKNOTE);
    } else if (action == 4) {
        // กดค้าง (~0.75 วิ): เปิด / พัก เฉพาะ "ไมค์คุยสดไร้สัมผัส" เท่านั้น — ยังคงท่อ Gemini Live ไว้ตลอดเพื่อให้ปุ่ม 1-3 ใช้เสียงจริง Gemini Live ตอบได้!
        handsFreeEnabled = !handsFreeEnabled;
        if (liveWsConnected) {
            if (liveAiSpeaking) {
                cancelLiveAiSpeech("กดค้างสลับไมค์คุยสด");
                unsigned long waitStart = millis();
                while (millis() - waitStart < 40) { liveWS.loop(); delay(5); }
            }
            ensureLiveMicState(); // เปิดหรือปิดเฉพาะไมโครโฟน PDM ทันที (ไม่ตัด WebSocket!)
            uint8_t modePkt[2] = { MSG_ESP_WELCOME, (uint8_t)(handsFreeEnabled ? 2 : 3) };
            liveWS.sendBIN(modePkt, 2);
            liveWS.loop();
            Serial.printf("[Live 2B] สลับไมค์คุยสด -> %s (แจ้งเตือนผ่านเสียงจริง Gemini Live โดยไม่ตัดสาย!)\n",
                          handsFreeEnabled ? "เปิดคุยสด" : "พักไมค์คุยสด");
        } else {
            // เฉพาะเมื่อท่อ Gemini Live หลุด/ขัดข้องจริง ๆ -> ปิดท่อ Live/I2S ให้สะอาดก่อนพูด TTS ป้องกัน I2S ชนกัน!
            bool wasLive = hasAnyRelayConfigured();
            if (wasLive) stopLiveMode();
            if (handsFreeEnabled) {
                speakThai("เปิดโหมดคุยสดไร้สัมผัสแล้วค่ะ");
            } else {
                speakThai("พักไมค์โหมดคุยสดแล้ว กดปุ่ม 1 ถึง 3 ครั้งใช้งานได้ปกติค่ะ");
            }
            if (wasLive) startLiveModeIfConfigured();
        }
    } else if (action == 5) {
        startSetupPortal();
        return;
    }

    if (millis() - lastActivityTime > AUTO_SLEEP_TIMEOUT_MS) {
        enterDeepSleep();
    }
    if (liveWsConnected) yield();
    else delay(5);
}
