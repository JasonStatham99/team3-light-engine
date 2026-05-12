from machine import Pin, ADC, I2C, PWM
import neopixel
import time
import ssd1306

NUM_LEDS = 16
pixels = neopixel.NeoPixel(Pin(16), NUM_LEDS)
i2c = I2C(0, scl=Pin(22), sda=Pin(21))
oled = ssd1306.SSD1306_I2C(128, 64, i2c)
ldr = ADC(Pin(34))
ldr.atten(ADC.ATTN_11DB)

# НЗ_11: Звуковое подтверждение (Buzzer на Pin 18)
buzzer = PWM(Pin(18))
buzzer.duty(0)

def beep(freq=1000, duration=0.1):
    buzzer.freq(freq)
    buzzer.duty(512)
    time.sleep(duration)
    buzzer.duty(0)

# TT_10: Аварийный режим
emergency_mode = False
emergency_button = Pin(4, Pin.IN, Pin.PULL_UP)

def trigger_emergency(pin):
    global emergency_mode
    emergency_mode = not emergency_mode
    # Звуковое оповещение об изменении режима
    if emergency_mode: beep(2000, 0.5)
    else: beep(800, 0.2)

# Настройка прерывания для кнопки
emergency_button.irq(trigger=Pin.IRQ_FALLING, handler=trigger_emergency)

# TT_9: Расписание режимов (Упрощенная эмуляция часов)
def get_scheduled_scene():
    # Эмуляция: до 10 секунд - режим 0, после - режим 1
    current_time = (time.time() % 20)
    if current_time < 10: return 0  # "Дневной" режим
    else: return 3                   # "Ночной" режим

scenes = ["Rainbow", "Static Red", "Pulse Blue", "Glow White"]
current_scene = 0

def apply_scene(scene_idx, brightness):
    if emergency_mode:
        for _ in range(2):
            pixels.fill((255, 0, 0))
            pixels.write()
            time.sleep(0.1)
            pixels.fill((0, 0, 0))
            pixels.write()
            time.sleep(0.1)
        return

    if scene_idx == 0: 
        for i in range(NUM_LEDS): pixels[i] = (brightness, 0, brightness // 2)
    elif scene_idx == 1: pixels.fill((brightness, 0, 0))
    elif scene_idx == 2: pixels.fill((0, 0, brightness))
    else: pixels.fill((brightness, brightness, brightness))
    pixels.write()

def update_display():
    oled.fill(0)
    if emergency_mode:
        oled.text("!!! ALERT !!!", 10, 20)
        oled.text("EMERGENCY MODE", 5, 40)
    else:
        oled.text("Light Engine", 0, 0)
        oled.text(f"Mode: {scenes[current_scene]}", 0, 20)
        oled.text(f"Lux Br: {ldr.read() // 16}", 0, 40)
        oled.text("Auto Schedule ON", 0, 55)
    oled.show()

print("READY: System starting...")
beep(1500, 0.2) # Сигнал запуска

while True:
    # TT_9: Приоритет расписания над ручным переключением
    current_scene = get_scheduled_scene()
    
    br = 255 - (ldr.read() // 16)
    br = max(10, min(255, br))
    
    apply_scene(current_scene, br)
    update_display()
    time.sleep(0.5) 
