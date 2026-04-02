from machine import Pin 
import time

led = Pin(25, Pin.OUT)

while True:
    led(0)  # same as led.off()
    time.sleep(1 )
    led(1)  # same as led.on()
    time.sleep(1 )
    print("LED toggled")
