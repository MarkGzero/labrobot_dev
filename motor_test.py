import time
from machine import Pin, PWM, Timer

# --- LED & flasher ---
led = Pin("LED", Pin.OUT)
_led_timer = Timer()
_led_flashing = False
_motorA_active = False
_motorB_active = False

def _led_toggle(t):
    led.value(0 if led.value() else 1)

def _update_led():
    global _led_flashing
    if _motorA_active or _motorB_active:
        if not _led_flashing:
            _led_timer.init(freq=4, mode=Timer.PERIODIC, callback=_led_toggle)
            _led_flashing = True
    else:
        if _led_flashing:
            _led_timer.deinit()
            led.value(0)
            _led_flashing = False

# --- Motor A pins (OLD mapping) ---
ENA = PWM(Pin(3))          # GP3
IN1 = Pin(5, Pin.OUT)      # GP5
IN2 = Pin(4, Pin.OUT)      # GP4
ENA.freq(1000)

# --- Motor B pins (OLD mapping) ---
ENB = PWM(Pin(13))         # GP13
IN3 = Pin(11, Pin.OUT)     # GP11
IN4 = Pin(12, Pin.OUT)     # GP12
ENB.freq(1000)

def motorA(speed: int):
    global _motorA_active
    if speed > 0:
        IN1.value(1); IN2.value(0)
    elif speed < 0:
        IN1.value(0); IN2.value(1)
    else:
        IN1.value(0); IN2.value(0)
    duty = int(min(abs(speed), 65535))
    ENA.duty_u16(duty)
    _motorA_active = (duty > 0)
    _update_led()

def motorB(speed: int):
    global _motorB_active
    if speed > 0:
        IN3.value(1); IN4.value(0)
    elif speed < 0:
        IN3.value(0); IN4.value(1)
    else:
        IN3.value(0); IN4.value(0)
    duty = int(min(abs(speed), 65535))
    ENB.duty_u16(duty)
    _motorB_active = (duty > 0)
    _update_led()

def stop():
    motorA(0)
    motorB(0)

def demo():
    motorA(32768)
    motorB(32768)
    time.sleep(1)
    motorA(-32768)
    motorB(-32768)
    time.sleep(1)
    stop()
    
def demo_loop():
    while True:
        demo()
        time.sleep(3)
