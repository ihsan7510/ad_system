#!/bin/bash

# Disable screen sleep
xset s noblank
xset s off
xset -dpms

# Hide cursor (requires 'unclutter' package)
unclutter -idle 0.1 -root &

# Launch Chromium in Kiosk Mode
# Pointing to the local Flask server player route
chromium-browser --noerrdialogs --disable-infobars --kiosk http://localhost:5000/player
