from time import sleep as slp
from RPLCD.i2c import CharLCD
import RPi.GPIO as GPIO
import time, math, smbus, requests
import board
import adafruit_dht

USER = "pi_1"

bus = smbus.SMBus(1)
address = 0x4b

pin = 4
button = 17

SERVER_URL = "http://127.0.0.1:5000/upload"

GPIO.setmode(GPIO.BCM)
GPIO.setup(button, GPIO.IN, pull_up_down=GPIO.PUD_UP)

dht = adafruit_dht.DHT11(board.D4)

lcd = CharLCD(
    i2c_expander='PCF8574',
    address=0x27,
    port=1,
    cols=16,
    rows=2,
    charmap='A00'
)

def readAdc(channel=0):
    bus.write_byte(address, 0x84 | (channel << 4))
    return bus.read_byte(address)

def readDht():
    for _ in range(3):
        try:
            h = dht.humidity
            t = dht.temperature
            if h is not None and t is not None:
                return h, t
        except RuntimeError:
            slp(0.2)
    return None, None

def magPerArcsecSq(adc):
    adc = max(adc, 1)
    return -2.5 * math.log10(adc / 255) + 20

def bortle(sqm):
    if sqm >= 21.99: return 1
    if sqm >= 21.89: return 2
    if sqm >= 21.69: return 3
    if sqm >= 20.49: return 4
    if sqm >= 19.50: return 5
    if sqm >= 18.94: return 6
    if sqm >= 18.38: return 7
    if sqm >= 17.80: return 8
    return 9

def logReading(adc, sqm, b, temp, hum):
    with open("skylog.csv", "a") as f:
        f.write(f"{time.time()}, {adc}, {sqm}, {b}, {temp}, {hum}\n")

def show(sqm, b, t, h):
    try:
        lcd.clear()
        lcd.write_string(f"SQM:{sqm:.2f}")
        lcd.cursor_pos = (1, 0)
        lcd.write_string(f"B{b} {t}C {h}%")
    except OSError:
        pass

def upload(sqm, b, t, h):
    data = {
        "user": USER,
        "sqm": sqm,
        "bortle": b,
        "temp": t,
        "humidity": h,
        "timestamp": time.time()
    }

    try:
        r = requests.post(SERVER_URL, json=data, timeout=3)
        print("UPLOAD:", r.status_code)
    except Exception as e:
        print("UPLOAD ERROR:", e)

lcd.clear()
lcd.write_string("READY")

while True:
    if GPIO.input(button) == 0:
        try:
            lcd.clear()
            lcd.write_string("MEASURING")
        except OSError:
            pass

        vals = [readAdc(0) for _ in range(20)]
        avg = sum(vals) / len(vals)

        sqm = magPerArcsecSq(avg)
        zone = bortle(sqm)

        humidity, temperature = readDht()

        if humidity is None or temperature is None:
            humidity, temperature = -1, -1

        show(sqm, zone, temperature, humidity)
        logReading(avg, sqm, zone, temperature, humidity)

        upload(sqm, zone, temperature, humidity)

        slp(1)