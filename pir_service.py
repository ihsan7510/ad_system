import RPi.GPIO as GPIO
import time
import os
import signal
import sys

# Configuration
PIR_PIN = 17
BASE_DIR = os.path.abspath(os.path.dirname(__file__))
STATE_FILE = os.path.join(BASE_DIR, 'motion.state')

# Setup GPIO
GPIO.setmode(GPIO.BCM)
GPIO.setup(PIR_PIN, GPIO.IN)

def update_state(is_active):
    try:
        with open(STATE_FILE, 'w') as f:
            f.write('1' if is_active else '0')
    except Exception as e:
        print(f"Error writing state: {e}")

def cleanup(signum, frame):
    print("\nExiting...")
    GPIO.cleanup()
    sys.exit(0)

# Handle exit signals
signal.signal(signal.SIGINT, cleanup)
signal.signal(signal.SIGTERM, cleanup)

print(f"Starting PIR Sensor on GPIO {PIR_PIN}")
print(f"State file: {STATE_FILE}")

try:
    # Initial state
    update_state(False)
    
    while True:
        if GPIO.input(PIR_PIN):
            # Motion Detected
            print("Motion Detected!")
            update_state(True)
            
            # Simple debounce/hold to prevent flickering
            time.sleep(2) 
            
            # Wait until motion stops to avoid constant writing
            while GPIO.input(PIR_PIN):
                time.sleep(0.5)
                
            print("Motion Stopped")
            
            # Use small delay before clearing to allow frontend to catch up if polling slow
            # But frontend handles timeout, so we can clear immediately.
            # Actually, let's keep it 1 for "Active" so app knows user is there.
        else:
            update_state(False)
            
        time.sleep(0.1)

except Exception as e:
    print(f"Error: {e}")
    GPIO.cleanup()
