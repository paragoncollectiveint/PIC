import machine
import network
import time
import urequests # The library that lets ESP32 act like a web browser

# --- 1. SETUP SENSOR ---
pir_sensor = machine.Pin(27, machine.Pin.IN)

# --- 2. SETUP WI-FI ---
SSID = "Your_Network_Name"
PASSWORD = "Your_Wifi_Password"

# THE TARGET: Put Node 2's IP address here!
NODE_2_URL_ON = "http://192.168.1.45/?action=on"  

wlan = network.WLAN(network.STA_IF)
wlan.active(False)
time.sleep(0.5)
wlan.active(True)
wlan.connect(SSID, PASSWORD)

print("Node 1 (Sensor) Connecting...")
while not wlan.isconnected():
    pass
print("SUCCESS! Node 1 is online.")

# --- 3. MAIN SENSOR LOOP ---
# Track if we already turned the light on, to prevent spamming the network
light_currently_on = False 
timer = 0

print("Node 1 is watching for motion...")

while True:
    motion = pir_sensor.value()
    
    if motion == 1 and not light_currently_on:
        print("Motion detected! Telling Node 2 to turn light ON...")
        try:
            # This is the ESP32 "visiting" Node 2's website
            response = urequests.get(NODE_2_URL_ON)
            response.close() # Always hang up the phone
            light_currently_on = True
            timer = 15 # Keep the light on for 15 seconds
        except OSError:
            print("Failed to reach Node 2. Is it powered on?")
            
    # Timer logic to turn the light off after motion stops
    if light_currently_on:
        timer -= 1
        if timer <= 0:
            print("Room empty. Light cycle complete.")
            light_currently_on = False
            # Optional challenge: Make it send a /?action=off request here!
            
    time.sleep(1) # Check the room once per second
