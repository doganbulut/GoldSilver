# GoldSilver Monitor 📈

GoldSilver Monitor is a comprehensive tool for tracking real-time prices of precious metals (Gold, Silver, Platinum, Palladium). It provides instant alerts via Telegram, Text-to-Speech (TTS), and visual indicators for significant market movements.

## Features ✨

*   **Real-Time Monitoring:** Live price tracking using Binance API.
*   **Multi-Platform:**
    *   🖥️ **Desktop App:** Tkinter-based GUI for Windows/Linux.
    *   🌐 **Web Dashboard:** Flask-based responsive web interface (Mobile friendly).
*   **Smart Alerts:**
    *   🔔 **Price Limits:** Set High/Low price targets.
    *   📉 **Volatility & Stop-Loss:** Detect sudden drops or spikes within specific timeframes.
    *   🗣️ **TTS (Text-to-Speech):** Audio announcements for alerts (Turkish).
    *   📱 **Telegram Integration:** Receive rich notifications and control the bot remotely.
*   **Raspberry Pi Support:** optimized for running 24/7 on a Raspberry Pi.

## Installation 🛠️

1.  **Clone the repository:**
    ```bash
    git clone https://github.com/doganbulut/GoldSilver.git
    cd GoldSilver
    ```

2.  **Install dependencies:**
    ```bash
    pip install -r requirements.txt
    ```

## Usage 🚀

### Desktop Application
To run the desktop GUI (requires a display):
```bash
python main.py
```

### Web Application / Headless Mode
To run the web server (ideal for Raspberry Pi or background service):
```bash
python web_app.py
```
Access the dashboard at: `http://localhost:5000`

## Raspberry Pi & Remote Access 🍓

This project includes optimized scripts for deploying to a Raspberry Pi and setting up remote access via **Ngrok**.

👉 **[Read the Raspberry Pi Setup Guide](README_PI.md)** for detailed instructions on:
*   Automated installation script.
*   Setting up Ngrok for external access.
*   Running as a system service (systemd).

## Configuration ⚙️

*   **Telegram:** Enter your Bot Token and Chat ID in the Settings menu.
*   **Alerts:** Configure limit prices and volatility percentages via the UI.
*   **Sound/TTS:** Can be toggled on/off in Settings.

## License 📄
MIT License
