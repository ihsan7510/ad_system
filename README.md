# Smart Wi-Fi Digital Advertisement Banner System

A complete digital signage solution for Raspberry Pi Zero W with PIR motion detection.

## 📂 Project Structure
```
/ad_system
    /database       # SQLite database
    /static         # CSS, JS, and Uploaded Media
    /templates      # HTML Templates (Login, Dashboard, Player)
    app.py          # Main Flask Application
    config.py       # Configuration
    models.py       # Database Models
    auth.py         # Authentication Blueprint
    pir_service.py  # Motion Detection Script
    start_kiosk.sh  # Kiosk Startup Script
    *.service       # Systemd Service Files
```

## 🔌 Wiring Details (Raspberry Pi Zero W)
**PIR Motion Sensor (HC-SR501)**
- **VCC** -> 5V (Pin 2 or 4)
- **GND** -> GND (Pin 6 or 9)
- **OUT** -> GPIO 17 (Pin 11)

**Display**
- HDMI -> Mini HDMI Adapter -> Pi Zero HDMI Port
- USB Power -> Pi USB Power Port (Ensure 2.5A+ supply)

## 🚀 Installation & Setup

1. **System Preparation**
   Install Raspberry Pi OS Lite. Enable SSH and Wi-Fi.
   ```bash
   sudo apt update
   sudo apt install python3-pip python3-flask python3-sqlalchemy python3-flask-login chromium-browser unclutter -y
   ```

2. **Deploy Code**
   Copy the `ad_system` folder to `/home/pi/`.

3. **Install Python Libraries**
   ```bash
   cd /home/pi/ad_system
   pip3 install RPi.GPIO
   ```
   *(Note: Flask dependencies are installed via apt above, or use a venv)*

4. **Setup Services (Auto-start)**
   ```bash
   sudo cp ad_server.service /etc/systemd/system/
   sudo cp ad_pir.service /etc/systemd/system/
   sudo systemctl daemon-reload
   sudo systemctl enable ad_server.service
   sudo systemctl enable ad_pir.service
   sudo systemctl start ad_server.service
   sudo systemctl start ad_pir.service
   ```

5. **Setup Kiosk Mode**
   Add the start script to autostart:
   ```bash
   chmod +x start_kiosk.sh
   # Add to .bashrc or use a display manager autostart
   echo "/home/pi/ad_system/start_kiosk.sh" >> /home/pi/.bashrc
   ```

## 🛡️ Security Notes
- **Default Login**: Username: `admin`, Password: `admin` (Change immediately in DB or code upon first deploy).
- **Network**: The admin panel is exposed on port 5000. Ensure the Pi is on a trusted local network.
- **Uploads**: The system accepts MP4 and Images. Ensure SD card has sufficient space.

## 🔮 Future Upgrades
- **Scheduler**: Add time-based scheduling for different ads.
- **Remote Cloud**: Sync ads from a central cloud server.
- **Weather Widget**: Overlay local weather on the player.
