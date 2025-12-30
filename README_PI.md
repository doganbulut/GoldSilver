# Raspberry Pi Deployment Guide

This guide explains how to deploy the GoldSilver Monitor application to your Raspberry Pi using a separate virtual environment to avoid conflicts with the system Python.

## Prerequisites
- Raspberry Pi (Any model, but Pi 3/4 recommended for best performance. Pi 1/Zero will be slow due to Pandas).
- Python 3 installed (Script will attempt to install if missing).

## Installation Steps

1. **Transfer Files**: Copy all files in this project folder to your Raspberry Pi (e.g., to `/home/pi/goldsilver`).

2. **Make Script Executable**:
   Open a terminal on your Pi, navigate to the folder, and run:
   ```bash
   chmod +x deploy_pi.sh
   ```

3. **Run Deployment Script**:
   ```bash
   ./deploy_pi.sh
   ```
   *This script will create a folder named `venv` (virtual environment) and install all necessary libraries inside it.*

## Running the Application

To run the application, you must verify you are using the virtual environment:

```bash
# Activate the environment
source venv/bin/activate

# Run the app
python3 web_app.py
```

## Running on Boot (Optional)

To start automatically when the Pi turns on, create a systemd service:

1. Create file: `sudo nano /etc/systemd/system/goldsilver.service`
2. Paste content (Adjust paths if needed):
   ```ini
   [Unit]
   Description=GoldSilver Monitor Web App
   After=network.target

   [Service]
   User=pi
   WorkingDirectory=/home/pi/goldsilver
   ExecStart=/home/pi/goldsilver/venv/bin/python3 web_app.py
   Restart=always

   [Install]
   WantedBy=multi-user.target
   ```
3. Enable servce:
   ```bash
   sudo systemctl enable goldsilver.service
   sudo systemctl start goldsilver.service
   ```

## Note for Raspberry Pi 1 Models
Usage of `pandas` on older hardware (Pi 1 / Zero) takes significant time to load (10-20 seconds). Please be patient during startup.

## Dışarıdan Erişim (Ngrok Kurulumu)
Sabit adresiniz (`your-static-domain.ngrok-free.dev`) ile dışarıdan erişmek için şu adımları uygulayın:

1. **Scripti Çalıştırılabilir Yapın:**
   ```bash
   chmod +x install_ngrok.sh
   ```

2. **Kurulumu Başlatın:**
   ```bash
   ./install_ngrok.sh <NGROK_AUTH_TOKEN> <yours-static-domain.ngrok-free.dev>
   ```
   *Eğer domain belirtmezseniz varsayılan placeholder kullanılır.*

3. **Erişim:**
   Kurulum bittiğinde telefonunuzdan belirlediğiniz adrese girebilirsiniz.
