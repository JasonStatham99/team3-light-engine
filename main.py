from machine import Pin
import neopixel
import time

# Печать маркера запуска для логов
print("READY: Light Engine system starting...")

# Инициализация ленты (16 светодиодов на GPIO16)
NUM_LEDS = 16
led_pin = Pin(16, Pin.OUT)
strip = neopixel.NeoPixel(led_pin, NUM_LEDS)

# Тестовая проверка: зажжем первый светодиод зеленым (чтобы видеть работу в Wokwi)
strip[0] = (0, 255, 0) 
strip.write()

print(f"Initialized {NUM_LEDS} pixels on GPIO16")

while True:
    # Здесь будет логика смены сцен и опрос датчиков
    time.sleep(0.5)
