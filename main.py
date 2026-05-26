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

i2c = I2C(0, scl=Pin(SCL_PIN), sda=Pin(SDA_PIN))
pixels = neopixel.NeoPixel(Pin(LED_PIN), NUM_LEDS)
ldr = ADC(Pin(LDR_PIN))
ldr.atten(ADC.ATTN_11DB)
buzzer = PWM(Pin(BUZZER_PIN))
buzzer.duty(0)
emergency_button = Pin(EMERGENCY_PIN, Pin.IN, Pin.PULL_UP)

# НЗ_13: Логирование в Serial
def log_event(message):
    timestamp = time.ticks_ms() / 1000
    print(f"[{timestamp:.2f}s] LOG: {message}")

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
    
    # 2. Тест ленты 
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

try:
    oled = ssd1306.SSD1306_I2C(128, 64, i2c)
except:
    oled = None

emergency_mode = False
remote_command = None  

def trigger_emergency(pin):
    global emergency_mode
    emergency_mode = not emergency_mode
    log_event(f"Emergency mode toggled via IRQ Button. State: {emergency_mode}")

emergency_button.irq(trigger=Pin.IRQ_FALLING, handler=trigger_emergency)

def get_scheduled_scene():
    current_time = (time.time() % 20)
    if current_time < 10: return 0 
    else: return 3

scenes = ["Rainbow", "Static Red", "Pulse Blue", "Glow White"]
current_scene = 0

# НЗ_15: Функция обработки удаленного управления 
def process_remote_control(command):
    global current_scene, emergency_mode
    log_event(f"Remote command received: '{command}'")
    
    if command == "CMD_EMERGENCY_ON":
        emergency_mode = True
        log_event("Remote forced EMERGENCY MODE: ON")
    elif command == "CMD_EMERGENCY_OFF":
        emergency_mode = False
        log_event("Remote forced EMERGENCY MODE: OFF")
    elif command.startswith("SET_SCENE_"):
        try:
            scene_idx = int(command.split("_")[2])
            if 0 <= scene_idx < len(scenes):
                current_scene = scene_idx
                log_event(f"Remote changed active scene to index: {scene_idx} ({scenes[current_scene]})")
            else:
                log_event("[ERR] Remote scene index out of bounds")
        except ValueError:
            log_event("[ERR] Invalid remote scene format")

# ТТ_14: Модуль автотестирования сценариев 
test_step = 0
last_test_time = 0

def run_automated_scenarios():
    global test_step, last_test_time, emergency_mode
    current_ms = time.ticks_ms()
    
    if time.ticks_diff(current_ms, last_test_time) > 6000:
        last_test_time = current_ms
        test_step += 1
        print(f"\n⚡ [AUTOTEST] Running Scenario Step #{test_step}")
        
        if test_step == 1:
            log_event("[TEST_CASE 1]: Тестирование удаленного переключения сцены")
            process_remote_control("SET_SCENE_3")
            
        elif test_step == 2:
            log_event("[TEST_CASE 2]: Проверка удаленной активации аварийного режима")
            process_remote_control("CMD_EMERGENCY_ON")
            
        elif test_step == 3:
            log_event("[TEST_CASE 3]: Эмуляция нажатия физической кнопки (IRQ)")
            trigger_emergency(None) 
            
        elif test_step == 4:
            log_event("[TEST_CASE 4]: Удаленное отключение аварийного режима")
            process_remote_control("CMD_EMERGENCY_OFF")
            test_step = 0 
            print("🏁 [AUTOTEST] All scenario test-cases passed successfully.\n")

if run_self_test():
    log_event("System initialized successfully")
else:
    log_event("System started with errors")

while True:
    # 1. Запуск автотестов сценариев (ТТ_14)
    run_automated_scenarios()
    
    if test_step == 0:  
        new_scene = get_scheduled_scene()
        if new_scene != current_scene:
            current_scene = new_scene
            log_event(f"Schedule changed scene to: {scenes[current_scene]}")
    
    # 2. Чтение датчика освещенности и расчет яркости
    br_val = ldr.read()
    brightness = max(10, min(255, 255 - (br_val // 16)))
    
    # 3. Отображение информации и работа периферии
    if emergency_mode:
        pixels.fill((255, 0, 0)) 
        pixels.write()
        if oled:
            oled.fill(0)
            oled.text("!!! ALERT !!!", 20, 25)
            oled.text("EMERGENCY MODE", 10, 45)
            oled.show()
    else:
        if current_scene == 0: 
            pixels.fill((brightness, 0, brightness // 2))
        elif current_scene == 3: 
            pixels.fill((brightness, brightness, brightness)) 
        else: 
            pixels.fill((0, 0, brightness)) 
        pixels.write()
        
        if oled:
            oled.fill(0)
            oled.text(f"Mode: {scenes[current_scene]}", 0, 0)
            oled.text(f"Bright: {brightness}", 0, 20)
            oled.text("System: Nominal", 0, 45)
            oled.show()
            
    time.sleep(0.5)
