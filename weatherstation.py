import machine
import time
import network
import socket
import dht

# --- 1. HARDWARE SETUP ---
weather_sensor = dht.DHT11(machine.Pin(4))
led_green = machine.Pin(12, machine.Pin.OUT)
led_yellow = machine.Pin(13, machine.Pin.OUT)
led_red = machine.Pin(14, machine.Pin.OUT)
buzzer = machine.Pin(15, machine.Pin.OUT)

def all_off():
    led_green.value(0)
    led_yellow.value(0)
    led_red.value(0)
    buzzer.value(0)

# Thresholds
WARN_TEMP = 75.0
CRIT_TEMP = 82.0 

# Global variables to store the latest data
current_temp = 0.0
current_hum = 0
system_status = "INITIALIZING"

# --- 2. WI-FI SETUP ---
SSID = "Your_Network_Name"
PASSWORD = "Your_Wifi_Password"

wlan = network.WLAN(network.STA_IF)
wlan.active(True)
wlan.connect(SSID, PASSWORD)

print(f"Connecting to Wi-Fi: {SSID}...")
while not wlan.isconnected():
    pass
print("SUCCESS! IP Address:", wlan.ifconfig()[0])

# --- 3. HTML FACTORY ---
def build_html(temp, humidity, status):
    # This matches the HTML provided in the section below
    # We use {{ }} for CSS so Python doesn't confuse it with variables
    html = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <title>Server Room Monitor</title>
        <meta name="viewport" content="width=device-width, initial-scale=1">
        <meta http-equiv="refresh" content="5"> 
        <style>
            body {{ font-family: Arial; text-align: center; margin-top: 40px; background-color: #111; color: #eee; }}
            .data-box {{ border: 3px solid #555; padding: 20px; display: inline-block; border-radius: 10px; background-color: #222; }}
            .status {{ font-size: 24px; font-weight: bold; margin-top: 20px; }}
            .normal {{ color: #4CAF50; }}
            .warning {{ color: #FFC107; }}
            .critical {{ color: #F44336; text-transform: uppercase; letter-spacing: 2px; }}
        </style>
    </head>
    <body>
        <h1>Server Room Dashboard</h1>
        <div class="data-box">
            <h2>Temperature: {temp}&deg;F</h2>
            <h2>Humidity: {humidity}%</h2>
        </div>
        <div class="status">
            SYSTEM STATUS: <span class="{status.lower()}">{status}</span>
        </div>
        <p style="color:#777; font-size:12px;">Auto-refreshes every 5 seconds</p>
    </body>
    </html>
    """
    return html

# --- 4. SERVER SETUP ---
s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
s.bind(('', 80))
s.listen(5)
s.settimeout(0.5) # THE MAGIC: Only wait 0.5 seconds for a web request

print("System Active. Monitoring environment and hosting dashboard...")

loop_counter = 4 # Start at 4 so it reads the sensor immediately on boot

# --- 5. THE MULTITASKING LOOP ---
while True:
    
    # TASK A: CHECK THE SENSOR & HARDWARE ALARM (Every 2 seconds)
    loop_counter += 1
    if loop_counter >= 4:
        try:
            weather_sensor.measure() 
            current_temp = (weather_sensor.temperature() * 1.8) + 32
            current_hum = weather_sensor.humidity()
            
            # Logic Cascade
            if current_temp >= CRIT_TEMP:
                system_status = "CRITICAL"
                all_off()
                led_red.value(1)
                buzzer.value(1)
            elif current_temp >= WARN_TEMP:
                system_status = "WARNING"
                all_off()
                led_yellow.value(1)
            else:
                system_status = "NORMAL"
                all_off()
                led_green.value(1)
                
        except OSError:
            print("Sensor Error")
            
        loop_counter = 0 # Reset the counter

    # TASK B: HANDLE WEB REQUESTS
    try:
        conn, addr = s.accept()
        # If we get here, someone connected!
        print(f"Web request received from {addr}")
        request = conn.recv(1024)
        
        # Build and send the page using our live variables
        response = build_html(current_temp, current_hum, system_status)
        
        conn.send('HTTP/1.1 200 OK\n')
        conn.send('Content-Type: text/html\n')
        conn.send('Connection: close\n\n')
        conn.sendall(response)
        conn.close()
        
    except OSError:
        # This catches the timeout. If no one asked for the webpage in 
        # the last 0.5 seconds, we just pass and loop back to the top.
        pass 
