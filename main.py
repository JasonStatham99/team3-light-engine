from machine import Pin, ADC, I2C, PWM
import neopixel
import time
import ssd1306

NUM_LEDS = 16
LED_PIN = 16
SDA_PIN = 21
SCL_PIN = 22
LDR_PIN = 34
BUZZER_PIN = 18
EMERGENCY_PIN = 4

print("--- System Booting ---")

#  Инициализация периферии 
i2c = I2C(0, scl=Pin(SCL_PIN), sda=Pin(SDA_PIN))
pixels = neopixel.NeoPixel(Pin(LED_PIN), NUM_LEDS)
ldr = ADC(Pin(LDR_PIN))
ldr.atten(ADC.ATTN_11DB)
buzzer = PWM(Pin(BUZZER_PIN))
buzzer.duty(0)
emergency_button = Pin(EMERGENCY_PIN, Pin.IN, Pin.PULL_UP)

# ТТ_12: Самодиагностика
def run_self_test():
    print("[TEST] Starting Self-Diagnosis...")
    errors = 0
    
    # 1. Проверка I2C (OLED)
    devices = i2c.scan()
    if not devices:
        print("[ERR] I2C devices not found!")
        errors += 1
    else:
        print(f"[OK] I2C devices found: {len(devices)}")
    
    # 2. Тест ленты (вспышка белым)
    try:
        pixels.fill((50, 50, 50))
        pixels.write()
        time.sleep(0.3)
        pixels.fill((0, 0, 0))
        pixels.write()
        print("[OK] LED Strip responded")
    except:
        print("[ERR] LED Strip failure")
        errors += 1
        
    # 3. Тест датчика света
    if ldr.read() == 0:
        print("[WARN] LDR reading is 0. Check connection or light level.")
        
    if errors == 0:
        print("[SUCCESS] All systems nominal.")
        return True
    else:
        print(f"[CRITICAL] Diagnosis failed with {errors} errors.")
        return False

# НЗ_13: Логирование в Serial
def log_event(message):
    timestamp = time.ticks_ms() / 1000
    print(f"[{timestamp:.2f}s] LOG: {message}")

# Функции системы
try:
    oled = ssd1306.SSD1306_I2C(128, 64, i2c)
except:
    oled = None

emergency_mode = False

def trigger_emergency(pin):
    global emergency_mode
    emergency_mode = not emergency_mode
    log_event(f"Emergency mode toggled. State: {emergency_mode}")

emergency_button.irq(trigger=Pin.IRQ_FALLING, handler=trigger_emergency)

def get_scheduled_scene():
    current_time = (time.time() % 20)
    if current_time < 10: return 0 
    else: return 3

scenes = ["Rainbow", "Static Red", "Pulse Blue", "Glow White"]
current_scene = 0

# Запуск самодиагностики
if run_self_test():
    log_event("System initialized successfully")
else:
    log_event("System started with errors")

while True:
    new_scene = get_scheduled_scene()
    if new_scene != current_scene:
        current_scene = new_scene
        log_event(f"Schedule changed scene to: {scenes[current_scene]}")
    
    br_val = ldr.read()
    brightness = max(10, min(255, 255 - (br_val // 16)))
    
    # Визуализация и OLED
    if emergency_mode:
        pixels.fill((255, 0, 0))
        pixels.write()
        if oled:
            oled.fill(0)
            oled.text("!!! ALERT !!!", 20, 30)
            oled.show()
    else:
        if current_scene == 0: pixels.fill((brightness, 0, brightness // 2))
        else: pixels.fill((0, 0, brightness))
        pixels.write()
        
        if oled:
            oled.fill(0)
            oled.text(f"Mode: {scenes[current_scene]}", 0, 0)
            oled.text(f"Bright: {brightness}", 0, 20)
            oled.show()
            
    time.sleep(0.5)
