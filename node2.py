import machine
import network
import socket
import time

# --- 1. SETUP SERVO ---
servo_pin = machine.PWM(machine.Pin(13), freq=50)

def move_servo(angle):
    duty = int(((angle / 180) * 97) + 26)
    servo_pin.duty(duty)

# Start at Neutral position
move_servo(90) 

# --- 2. SETUP WI-FI ---
SSID = "Your_Network_Name"
PASSWORD = "Your_Wifi_Password"

wlan = network.WLAN(network.STA_IF)
wlan.active(False)
time.sleep(0.5)
wlan.active(True)
wlan.connect(SSID, PASSWORD)

print("Node 2 (Servo) Connecting...")
while not wlan.isconnected():
    pass
    
# CRITICAL: Write this IP address down!
my_ip = wlan.ifconfig()[0]
print("SUCCESS! Node 2 IP Address:", my_ip)

# --- 3. SERVER LOOP ---
s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
s.bind(('', 80))
s.listen(5)

print("Node 2 is listening for commands...")

while True:
    conn, addr = s.accept()
    request = str(conn.recv(1024))
    
    # Check what the other ESP32 is asking us to do
    if '/?action=on' in request:
        print("Command Received: TURN ON")
        move_servo(30)   # Strike UP
        time.sleep(0.5)
        move_servo(90)   # Return to Neutral
        
    elif '/?action=off' in request:
        print("Command Received: TURN OFF")
        move_servo(150)  # Strike DOWN
        time.sleep(0.5)
        move_servo(90)   # Return to Neutral
        
    # Send a simple "Message Received" back to Node 1
    conn.send('HTTP/1.1 200 OK\nConnection: close\n\nOK')
    conn.close()
