def ramp_motor(motor_func, start, end, duration, steps=20):
    # Smoothly ramp motor speed from start to end over duration seconds
    step_time = duration / steps
    for i in range(steps + 1):
        val = int(start + (end - start) * i / steps)
        motor_func(val)
        time.sleep(step_time)

# Ramp both motors together to avoid unwanted turns
def ramp_motors(startA, endA, startB, endB, duration, steps=20):
    step_time = duration / steps
    for i in range(steps + 1):
        valA = int(startA + (endA - startA) * i / steps)
        valB = int(startB + (endB - startB) * i / steps)
        motorA(valA)
        motorB(valB)
        time.sleep(step_time)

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

def test_motorA():
    print("Testing Motor A forward (full speed)")
    motorA(65535)
    time.sleep(3)
    print("Testing Motor A backward (full speed)")
    motorA(-65535)
    time.sleep(3)
    motorA(0)
    print("Motor A stopped")

def test_motorB():
    print("Testing Motor B forward (full speed)")
    motorB(65535)
    time.sleep(3)
    print("Testing Motor B backward (full speed)")
    motorB(-65535)
    time.sleep(3)
    motorB(0)
    print("Motor B stopped")

def demo():
    # move robot forward
    # get date time as yyyyMMddHHMMSS (MicroPython has no strftime)
    dt = time.localtime()
    datetime_str = ("%04d%02d%02d%02d%02d%02d" % (dt[0], dt[1], dt[2], dt[3], dt[4], dt[5]))
    print(f"Starting demo at {datetime_str}: Moving forward")
    # Ramp up forward
    ramp_motors(0, 60000, 0, 60000, 1.0)
    time.sleep(3)
    # Ramp down forward
    ramp_motors(60000, 0, 60000, 0, 1.0)
    print(f"{datetime_str}: Moving backward")
    # Ramp up backward
    ramp_motors(0, -60000, 0, -60000, 1.0)
    time.sleep(3)
    # Ramp down backward
    ramp_motors(-60000, 0, -60000, 0, 1.0)
    print(f"{datetime_str}: Turning right")
    # Ramp up turn right (A fwd, B back)
    ramp_motors(0, 60000, 0, -60000, 1.0)
    time.sleep(3)
    # Ramp down turn right
    ramp_motors(60000, 0, -60000, 0, 1.0)
    print(f"{datetime_str}: Turning left")
    # Ramp up turn left (A back, B fwd)
    ramp_motors(0, -60000, 0, 60000, 1.0)
    time.sleep(3)
    # Ramp down turn left
    ramp_motors(-60000, 0, 60000, 0, 1.0)
    stop()
    print(f"{datetime_str}: Stopped")

def demo_loop():
    while True:
        demo()
        time.sleep(3)
