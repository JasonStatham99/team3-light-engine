from machine import Pin, ADC, I2C
import neopixel
import time
import ssd1306

# Инициализация периферии
NUM_LEDS = 16
pixels = neopixel.NeoPixel(Pin(16), NUM_LEDS)
i2c = I2C(0, scl=Pin(22), sda=Pin(21))
oled = ssd1306.SSD1306_I2C(128, 64, i2c)
ldr = ADC(Pin(34))
ldr.atten(ADC.ATTN_11DB) # Для чтения до 3.3В

current_scene = 0
scenes = ["Rainbow", "Static Red", "Pulse Blue", "Glow White"]

def get_brightness():
    # Реализация TT_7: Датчик освещенности
    val = ldr.read()
    return max(10, min(255, 255 - (val // 16))) # Инверсия: темнее вокруг -> ярче лента

def apply_scene(scene_idx, brightness):
    # Реализация TT_3 и RT_6 (Логика и плавность)
    if scene_idx == 0: # Rainbow
        for i in range(NUM_LEDS):
            pixels[i] = (brightness, 0, brightness // 2)
    elif scene_idx == 1:
        pixels.fill((brightness, 0, 0))
    elif scene_idx == 2:
        pixels.fill((0, 0, brightness))
    else:
        pixels.fill((brightness, brightness, brightness))
    pixels.write()

def update_display():
    # Реализация TT_4: OLED
    oled.fill(0)
    oled.text("Light Engine", 0, 0)
    oled.text(f"Mode: {scenes[current_scene]}", 0, 20)
    oled.text(f"Lux Br: {get_brightness()}", 0, 40)
    oled.show()

print("READY: System starting...")

while True:
    br = get_brightness()
    apply_scene(current_scene, br)
    update_display()
    
    # Эмуляция переключения (для TT_5 позже добавим прерывания)
    # Сейчас просто меняем сцену каждые 5 секунд для теста
    time.sleep(5)
    current_scene = (current_scene + 1) % len(scenes)
