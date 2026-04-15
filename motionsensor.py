import machine
import time
import network
import socket

# 1. Hardware Setup
pir_sensor = machine.Pin(27, machine.Pin.IN)
led = machine.Pin(12, machine.Pin.OUT)

system_mode = "AUTO"  # Can be AUTO, FORCE_ON, FORCE_OFF
motion_detected = False

# 2. Wi-Fi Setup (Standard Boilerplate)
SSID = "SAGELY KG"
PASSWORD = "SAGELY00"
wlan = network.WLAN(network.STA_IF)
wlan.active(False)
time.sleep(0.5)
wlan.active(True)
wlan.connect(SSID, PASSWORD)

print("Connecting...")
while not wlan.isconnected():
    pass
print("IP Address:", wlan.ifconfig()[0])

# 3. HTML Factory with Buttons
def build_html(mode, motion):
    # Determine what to show on screen
    status_text = "MOTION DETECTED" if motion else "SAFE (No Motion)"
    status_color = "red" if motion else "green"
    
    html = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <meta name="viewport" content="width=device-width, initial-scale=1">
        <style>
            body {{ font-family: Arial; text-align: center; background: #222; color: #fff; }}
            .button {{ padding: 15px 30px; font-size: 18px; margin: 10px; cursor: pointer; }}
            .btn-auto {{ background: #2196F3; color: white; }}
            .btn-on {{ background: #4CAF50; color: white; }}
            .btn-off {{ background: #f44336; color: white; }}
        </style>
    </head>
    <body>
        <h1>Security Node</h1>
        <h2 style="color: {status_color};">{status_text}</h2>
        <h3>Mode: {mode}</h3>
        
        <a href="/?mode=auto"><button class="button btn-auto">AUTO</button></a>
        <a href="/?mode=on"><button class="button btn-on">FORCE ON</button></a>
        <a href="/?mode=off"><button class="button btn-off">FORCE OFF</button></a>
    </body>
    </html>
    """
    return html

# 4. Server Setup
s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
s.bind(('', 80))
s.listen(5)
s.settimeout(0.2) # Fast timeout for responsive buttons

print("System Active.")

# 5. Main Loop
while True:
    # --- HARDWARE LOGIC ---
    # Read the sensor (1 = Motion, 0 = No Motion)
    motion_detected = bool(pir_sensor.value()) 
    
    # Execute the light logic based on the mode
    if system_mode == "FORCE_ON":
        led.value(1)
    elif system_mode == "FORCE_OFF":
        led.value(0)
    elif system_mode == "AUTO":
        if motion_detected:
            led.value(1)
        else:
            led.value(0)

    # --- WEB SERVER LOGIC ---
    try:
        conn, addr = s.accept()
        request = str(conn.recv(1024))
        
        # Parse the URL for our button clicks!
        if '/?mode=auto' in request:
            system_mode = "AUTO"
        elif '/?mode=on' in request:
            system_mode = "FORCE_ON"
        elif '/?mode=off' in request:
            system_mode = "FORCE_OFF"
            
        # Send the updated page
        response = build_html(system_mode, motion_detected)
        conn.send('HTTP/1.1 200 OK\nContent-Type: text/html\nConnection: close\n\n')
        conn.sendall(response)
        conn.close()
    except OSError:
        pass # Nobody knocked on the web door
