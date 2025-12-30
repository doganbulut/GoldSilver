
import tkinter as tk
import winsound
import requests
from ui.gui import GoldSilverApp, SettingsWindow
from ui.rules_window import RulesWindow
from core.price_monitor import PriceMonitor
from core.database import Database
from core.telegram_bot import TelegramBot
import time
from datetime import datetime, timedelta
import pandas as pd
from gtts import gTTS
import pygame
import os

def play_alarm():
    # Play a sound asynchronously
    winsound.PlaySound("SystemExclamation", winsound.SND_ALIAS | winsound.SND_ASYNC)

class MainController:
    def __init__(self):
        self.root = tk.Tk()
        self.db = Database()
        self.monitor = PriceMonitor()
        self.app = GoldSilverApp(self.root, self.start_monitoring, self.stop_monitoring, self.open_rules_window, self.mute_alarm_callback, self.open_settings_window)
        
        self.rules_window = None
        self.settings_window = None
        self.muted_metals = {} # metal -> timestamp of mute
        self.bot = None

        # Load config
        tts_val = self.db.get_config("tts_enabled")
        self.tts_enabled = True if tts_val is None or tts_val == "1" else False

        snd_val = self.db.get_config("sound_enabled")
        self.sound_enabled = True if snd_val is None or snd_val == "1" else False

        tel_val = self.db.get_config("telegram_enabled")
        self.telegram_enabled = True if tel_val is None or tel_val == "1" else False

        # Try to start Telegram Bot if config exists
        # Try to start Telegram Bot if config exists
        # self.start_telegram_bot() -> It is defined below but called here. Python allows this if defined in class scope.
        # But wait, self.start_telegram_bot() is not defined yet??
        # Ah, we are IN __init__. The method is defined later in class. That is fine in Python.
        self.start_telegram_bot()
        
        # Initialize pygame mixer
        try:
            pygame.mixer.init()
        except Exception as e:
            print(f"Pygame mixer init error: {e}")

        # Load saved settings
        saved_settings = self.db.load_settings()
        if saved_settings:
            self.app.set_settings(saved_settings)
        
        self.monitor.add_callback(self.on_price_update)
        
        self.last_check_prices = {
            "gold": None, "silver": None, "platinum": None, "palladium": None
        }
        self.initial_prices = {
            "gold": None, "silver": None, "platinum": None, "palladium": None
        } # Base for percentage calculation

    def start_telegram_bot(self):
        token = self.db.get_config("telegram_token")
        chat_id = self.db.get_config("telegram_chat_id")
        
        if token and chat_id:
            try:
                if self.bot: self.bot.stop()
                self.bot = TelegramBot(token, chat_id, self)
                self.bot.start()
                print("Telegram Bot Started via Main")
            except Exception as e:
                print(f"Telegram Bot Start Error: {e}")

    def remote_mute(self, metal, mute_state):
        self.root.after(0, lambda: self._safe_remote_mute(metal, mute_state))

    def _safe_remote_mute(self, metal, mute_state):
        if metal in self.app.mute_buttons:
            btn = self.app.mute_buttons[metal]
            current_text = btn.cget("text")
            if mute_state and current_text == "Alarmı Sustur":
                self.app.mute_alarm(metal)
            elif not mute_state and current_text == "Alarmı Aktif Et":
                self.app.mute_alarm(metal)

    def remote_toggle_monitoring(self, state):
        self.root.after(0, lambda: self._safe_remote_toggle(state))

    def _safe_remote_toggle(self, state):
        if state and not self.app.is_monitoring:
            self.app.toggle_monitoring()
        elif not state and self.app.is_monitoring:
            self.app.toggle_monitoring()

    def start_monitoring(self):
        # Save current settings to DB
        current_settings = self.app.get_settings()
        for metal, values in current_settings.items():
            self.db.save_setting(metal, values["high"], values["low"], values["pct"])

        self.initial_prices = {
            "gold": None, "silver": None, "platinum": None, "palladium": None
        } # Reset base prices on start
        self.monitor.start(interval=10) # Update every 10 seconds

    def stop_monitoring(self):
        self.monitor.stop()

    def on_price_update(self, prices, history):
        # Update GUI
        self.app.update_prices(prices)
        
        # Check for alarms
        self.check_alarms(prices)
        self.check_time_rules(prices, history)

    def open_rules_window(self):
        if self.rules_window is None or not self.rules_window.window.winfo_exists():
            self.rules_window = RulesWindow(self.root, self.db)

    def open_settings_window(self):
        # Reload current config values incase changed outside? 
        # But for TTS we want to update self.tts_enabled when saved. 
        # Window saves to DB. We can reload from DB periodically or just here.
        if self.settings_window is None or not self.settings_window.window.winfo_exists():
            self.settings_window = SettingsWindow(self.root, self.db, self.test_telegram)
            # Add a protocol to handle close if necessary or just let it close.
            # When closed/saved, we should update internal state from DB.
            self.settings_window.window.protocol("WM_DELETE_WINDOW", self.on_settings_close)
            
    def on_settings_close(self):
        if self.settings_window:
            self.settings_window.window.destroy()
        # Refresh config
        tts_val = self.db.get_config("tts_enabled")
        self.tts_enabled = True if tts_val is None or tts_val == "1" else False
        
        snd_val = self.db.get_config("sound_enabled")
        self.sound_enabled = True if snd_val is None or snd_val == "1" else False
        
        tel_val = self.db.get_config("telegram_enabled")
        self.telegram_enabled = True if tel_val is None or tel_val == "1" else False

        print(f"Config loaded. TTS: {self.tts_enabled}, Sound: {self.sound_enabled}, Telegram: {self.telegram_enabled}")
        
    def test_telegram(self, token, chat_id):
        return self.send_telegram("Bu bir test mesajıdır.\nGoldSilver Monitor çalışıyor.", token, chat_id)

    def send_telegram(self, message, token=None, chat_id=None):
        if not token:
            token = self.db.get_config("telegram_token")
        if not chat_id:
            chat_id = self.db.get_config("telegram_chat_id")
            
        if not token or not chat_id:
            return False, "Token/ID eksik"
        
        try:
            url = f"https://api.telegram.org/bot{token}/sendMessage"
            data = {"chat_id": chat_id, "text": message}
            response = requests.post(url, data=data, timeout=5)
            if response.status_code == 200:
                print("Telegram mesajı gönderildi.")
                return True, "OK"
            else:
                print(f"Telegram hatası: {response.text}")
                return False, f"HTTP {response.status_code}"
        except Exception as e:
            print(f"Telegram hatası: {e}")
            return False, str(e)

    def mute_alarm_callback(self, metal, mute_state):
        if mute_state:
             print(f"Muted alarm for {metal}")
             self.muted_metals[metal] = time.time()
        else:
             print(f"Unmuted alarm for {metal}")
             if metal in self.muted_metals:
                 del self.muted_metals[metal]

    def check_time_rules(self, current_prices, history):
        try:
            rules = self.db.get_time_rules()
            # rules: list of (id, metal, duration, percent)
            
            for rule in rules:
                rule_id, metal, duration, percent = rule
                
                if metal not in history or history[metal] is None or history[metal].empty:
                    continue

                current_price = current_prices.get(metal)
                if current_price is None:
                    continue

                # Find price X minutes ago
                df = history[metal]
                # Ensure index is datetime and localized/timezone aware matches
                # yfinance returns timezone aware index. 
                
                target_time = pd.Timestamp.now(tz=df.index.tz) - pd.Timedelta(minutes=duration)
                
                # Find index closest to target_time
                # We need data BEFORE or AT target_time
                
                # Simple approach: get data closest to target_time
                # truncate to target time
                past_data = df[df.index <= target_time]
                
                if not past_data.empty:
                    old_price = past_data['Close'].iloc[-1]
                    
                    # Calculate drop
                    change_pct = (current_price - old_price) / old_price * 100
                    
                    # Log for debug
                    # print(f"Rule {metal} {duration}m: Now:{current_price} Old:{old_price} Chg:{change_pct:.2f}% Target:{percent}%")

                    if change_pct < 0 and abs(change_pct) >= percent:
                        # Natural Language Message for TTS
                        tts_msg = f"{metal.title()} son {duration} dakikada yüzde {abs(change_pct):.1f} düştü"
                        visual_msg = f"DİKKAT! {metal.upper()} Son {duration} dk içinde %{abs(change_pct):.2f} düştü! (Eski: {old_price:.2f})"
                        
                        # Rich Telegram Msg
                        tg_msg = f"🔴 📉 *ANİ DÜŞÜŞ UYARISI* 📉 🔴\n\n"
                        tg_msg += f"• *Metal:* {metal.upper()}\n"
                        tg_msg += f"• *Süre:* Son {duration} dakika\n"
                        tg_msg += f"• *Değişim:* %{change_pct:.2f} (Düşüş)\n"
                        tg_msg += f"• *Eski Fiyat:* ${old_price:.2f}\n"
                        tg_msg += f"• *Güncel Fiyat:* ${current_price:.2f}"
                        
                        self.trigger_alarm(visual_msg, "low", metal, "red", tts_msg, telegram_message=tg_msg)
                        
        except Exception as e:
            print(f"Kural kontrol hatası: {e}")

    def check_alarms(self, prices):
        settings = self.app.get_settings()
        
        metals = ["gold", "silver", "platinum", "palladium"]
        for metal in metals:
            price = prices.get(metal)
            setting = settings.get(metal)

            if price is None:
                continue
            
            # Set initial price if not set
            if self.initial_prices[metal] is None:
                self.initial_prices[metal] = price
            
            # Check Limits
            low_limit = setting.get("low")
            high_limit = setting.get("high")
            pct_limit = setting.get("pct")

            message_type = None
            tts_msg = None

            if low_limit is not None and price < low_limit:
                message_type = ("PRICE", "low")
                tts_msg = f"{metal.title()} fiyatı {price:.2f} doların altına düştü"
            elif high_limit is not None and price > high_limit:
                message_type = ("PRICE", "high")
                tts_msg = f"{metal.title()} fiyatı {price:.2f} doların üzerine yükseldi"
            elif pct_limit is not None:
                 # For PERCENT change, we need initial price. 
                 if self.initial_prices[metal]:
                     initial = self.initial_prices[metal]
                     change_pct = (price - initial) / initial * 100
                     if abs(change_pct) >= pct_limit:
                          stype = "high" if change_pct > 0 else "low"
                          message_type = ("PRICE", stype)
                          direction = "yükseldi" if change_pct > 0 else "düştü"
                          tts_msg = f"{metal.title()} fiyatı yüzde {abs(change_pct):.1f} {direction}"
            
            if message_type:
                msg_text, stype = message_type
                # Construct message
                base_msg = "Limit Aşıldı" if msg_text == "PRICE" else "Yüzde Değişim"
                # Determine color based on stype (high/low)
                color = "green" if stype == "high" else "red"
                visual_msg = f"DİKKAT! {metal.upper()} {base_msg}: {price}"
                
                # Rich Telegram Message
                icon = "🟢 📈" if stype == "high" else "🔴 📉"
                title = "YÜKSELİŞ ALARMI" if stype == "high" else "DÜŞÜŞ ALARMI"
                
                tg_msg = f"{icon} *{title}* {icon}\n\n"
                tg_msg += f"• *Metal:* {metal.upper()}\n"
                tg_msg += f"• *Fiyat:* ${price:.2f}\n"
                
                if low_limit and stype == 'low':
                    tg_msg += f"• *Limit:* ${low_limit} altı\n"
                elif high_limit and stype == 'high':
                    tg_msg += f"• *Limit:* ${high_limit} üstü\n"
                elif pct_limit:
                    tg_msg += f"• *Limit:* %{pct_limit} değişim\n"

                self.trigger_alarm(visual_msg, stype, metal, color, tts_msg, telegram_message=tg_msg)

    def play_tts(self, text):
        try:
            timestamp = int(time.time())
            filename = f"alert_{timestamp}.mp3"
            
            print(f"TTS Oynatılıyor: {text}")
            tts = gTTS(text=text, lang='tr')
            tts.save(filename)
            
            # Stop previous if any
            if pygame.mixer.get_init():
                pygame.mixer.music.stop()
                pygame.mixer.music.unload()
            
            pygame.mixer.music.load(filename)
            pygame.mixer.music.play()
            
            # Cleanup old files
            try:
                for f in os.listdir("."):
                    if f.startswith("alert_") and f.endswith(".mp3") and f != filename:
                        try:
                            # Try to remove if not locked
                            os.remove(f)
                        except:
                            pass
            except:
                pass

        except Exception as e:
            print(f"TTS Hatası: {e}")
            # Fallback handled in trigger_alarm (winsound)

    def trigger_alarm(self, message, sound_type="high", metal=None, color_override=None, tts_message=None, telegram_message=None):
        # Determine metal if not passed
        if not metal:
            for m in ["gold", "silver", "platinum", "palladium"]:
                if m.upper() in message:
                    metal = m
                    break
        
        # Check if muted
        if metal and metal in self.muted_metals:
            # Maybe unmute if condition cleared? 
            # For now, simplistic mute: if muted, don't sound or blink.
            return

        print(f"ALARM: {message}")
        
        if metal:
            # Determine alert type text
            alert_text = "PRICE"
            final_color = color_override

            if "düştü" in message.lower() and "dk içinde" in message.lower():
                alert_text = "STOP LOSS"
                sound_type = "low" # Force low sound for stop loss
                final_color = "red" # Stop loss is bad -> red
            
            # Default colors if not overriden
            if not final_color:
                if sound_type == "high":
                    final_color = "green"
                else: 
                    final_color = "red"
            
            self.app.show_alert(metal, alert_text, final_color)
        
        # Send Telegram (Non-blocking ideally, but requests is blocking. Short timeout used.)
        # If telegram_message is provided, use it. Otherwise use generic 'message'.
        final_tg_msg = telegram_message if telegram_message else message
        
        # Rate limit
        current_time = time.time()
        last_sent = getattr(self, "last_telegram_sent", {})
        if metal:
             last_time = last_sent.get(metal, 0)
             if current_time - last_time > 60: # 1 minute cooldown
                 if self.telegram_enabled:
                     self.send_telegram(final_tg_msg) # Use saved config
                     last_sent[metal] = current_time
                     self.last_telegram_sent = last_sent

        # Try TTS if available and enabled
        if tts_message and self.tts_enabled:
            self.play_tts(tts_message)
        
        # Play standard sound if enabled (independent of TTS)
        if self.sound_enabled:
              try:
                 sound_file = f"sounds/{sound_type}.wav"
                 winsound.PlaySound(sound_file, winsound.SND_FILENAME | winsound.SND_ASYNC)
              except:
                 pass

    def run(self):
        # Auto-start monitoring
        self.app.toggle_monitoring()
        
        self.root.mainloop()
        self.monitor.stop() # Ensure threads are stopped on exit

if __name__ == "__main__":
    controller = MainController()
    controller.run()
