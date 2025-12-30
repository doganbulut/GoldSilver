import time
import os
try:
    import pygame
    PYGAME_AVAILABLE = True
except ImportError:
    PYGAME_AVAILABLE = False
    print("Warning: Pygame not found. Sound disabled.")

from gtts import gTTS
from .database import Database
from .price_monitor import PriceMonitor
from .telegram_bot import TelegramBot
import threading

# Cross-platform sound player
def play_sound(file_path):
    if not PYGAME_AVAILABLE: return
    try:
        pygame.mixer.music.load(file_path)
        pygame.mixer.music.play()
    except Exception as e:
        print(f"Sound play error: {e}")

class HeadlessController:
    def __init__(self):
        self.db = Database()
        self.bot = None
        self.is_monitoring = False
        
        # Application State for Web UI
        self.state = {
            "prices": {"gold": 0, "silver": 0, "platinum": 0, "palladium": 0},
            "alerts": {}, # metal -> {"type": "PRICE/STOP", "msg": "...", "color": "red/green", "time": timestamp}
            "monitoring": False,
            "muted": {} # metal -> timestamp
        }

        # Load config
        self.reload_config()

        self.monitor = PriceMonitor(source=self.data_source)

        # Initialize pygame mixer for TTS and Sounds
        if PYGAME_AVAILABLE:
            try:
                pygame.mixer.init()
            except Exception as e:
                print(f"Pygame mixer init error: {e}")
        else:
             self.sound_enabled = False # Force disable if lib missing

        # Start Telegram Bot
        self.start_telegram_bot() # Enabled for user request
        
        # Callbacks
        self.monitor.add_callback(self.on_price_update)
        
        # Logic vars
        self.last_check_prices = {
            "gold": None, "silver": None, "platinum": None, "palladium": None
        }
        self.initial_prices = {
            "gold": None, "silver": None, "platinum": None, "palladium": None
        }
        self.last_telegram_sent = {}

    def reload_config(self):
        tts_val = self.db.get_config("tts_enabled")
        self.tts_enabled = True if tts_val is None or tts_val == "1" else False
        
        snd_val = self.db.get_config("sound_enabled")
        self.sound_enabled = True if snd_val is None or snd_val == "1" else False
        
        tel_val = self.db.get_config("telegram_enabled")
        self.telegram_enabled = True if tel_val is None or tel_val == "1" else False

        dl_val = self.db.get_config("data_source")
        self.data_source = dl_val if dl_val else "binance"

    def set_data_source(self, source):
        self.db.save_config("data_source", source)
        self.reload_config()
        self.monitor.set_source(source)

    def start_telegram_bot(self):
        token = self.db.get_config("telegram_token")
        chat_id = self.db.get_config("telegram_chat_id")
        
        if token and chat_id:
            try:
                if self.bot: self.bot.stop()
                
                # Mock 'app' object for compatibility
                class MockApp:
                    def __init__(self, parent): self.parent = parent
                    @property
                    def is_monitoring(self): return self.parent.is_monitoring
                
                self.app = MockApp(self) 
                
                self.bot = TelegramBot(token, chat_id, self)
                self.bot.start()
                print("Telegram Bot Started (Headless)")
            except Exception as e:
                print(f"Telegram Bot Start Error: {e}")

    # Telegram Bot Callback Methods
    def remote_mute(self, metal, mute_state):
        if mute_state:
            self.state["muted"][metal] = time.time()
        elif metal in self.state["muted"]:
            del self.state["muted"][metal]

    def remote_toggle_monitoring(self, state):
        if state and not self.is_monitoring:
            self.start_monitoring()
        elif not state and self.is_monitoring:
            self.stop_monitoring()

    def start_monitoring(self):
        if self.is_monitoring: return
        self.is_monitoring = True
        self.state["monitoring"] = True
        
        # Initial prices reset
        self.initial_prices = {k: None for k in self.initial_prices}
        self.state["alerts"] = {} # Clear old alerts
        
        self.monitor.start(interval=10)

    def stop_monitoring(self):
        self.is_monitoring = False
        self.state["monitoring"] = False
        self.monitor.stop()

    def on_price_update(self, prices, history):
        # Update State
        self.state["prices"] = prices
        self.state["history"] = history # Store for charting
        
        # Check for alarms
        self.check_alarms(prices)
        self.check_time_rules(prices, history)

    def check_alarms(self, prices):
        # Load settings from DB directly every time or cache? loading is safer for web updates.
        settings = self.db.load_settings() # Returns {metal: {high, low, pct}}
        if not settings: return

        for metal in ["gold", "silver", "platinum", "palladium"]:
             price = prices.get(metal)
             if price is None: continue
             
             setting = settings.get(metal, {})
             
             # Set initial price
             if self.initial_prices[metal] is None:
                 self.initial_prices[metal] = price
             
             low_limit = float(setting.get("low")) if setting.get("low") else None
             high_limit = float(setting.get("high")) if setting.get("high") else None
             pct_limit = float(setting.get("pct")) if setting.get("pct") else None

             message_type = None
             tts_msg = None

             if low_limit is not None and price < low_limit:
                 message_type = ("PRICE", "low")
                 tts_msg = f"{metal} fiyatı {price:.2f} doların altına düştü" # Simplified title()
             elif high_limit is not None and price > high_limit:
                 message_type = ("PRICE", "high")
                 tts_msg = f"{metal} fiyatı {price:.2f} doların üzerine yükseldi"
             elif pct_limit is not None:
                  if self.initial_prices[metal]:
                      initial = self.initial_prices[metal]
                      change_pct = (price - initial) / initial * 100
                      if abs(change_pct) >= pct_limit:
                           stype = "high" if change_pct > 0 else "low"
                           message_type = ("PRICE", stype)
                           direction = "yükseldi" if change_pct > 0 else "düştü"
                           tts_msg = f"{metal} fiyatı yüzde {abs(change_pct):.1f} {direction}"
             
             if message_type:
                 msg_text, stype = message_type
                 base_msg = "Limit Aşıldı" if msg_text == "PRICE" else "Yüzde Değişim"
                 color = "green" if stype == "high" else "red"
                 visual_msg = f"{metal.upper()} {base_msg}: {price}"
                 
                 # Rich dict for web
                 web_msg = {
                     "title": "YÜKSELİŞ" if stype == "high" else "DÜŞÜŞ",
                     "body": visual_msg,
                     "price": price,
                     "limit": f"{float(low_limit or 0):.2f}" if stype == 'low' else f"{float(high_limit or 0):.2f}"
                 }

                 # Rich Telegram Message
                 icon = "🟢 📈" if stype == "high" else "🔴 📉"
                 title = "YÜKSELİŞ ALARMI" if stype == "high" else "DÜŞÜŞ ALARMI"
                 
                 tg_msg = f"{icon} *{title}* {icon}\n\n"
                 tg_msg += f"• *Metal:* {metal.upper()}\n"
                 tg_msg += f"• *Fiyat:* ${price:.2f}\n"

                 self.trigger_alarm(visual_msg, stype, metal, color, tts_msg, telegram_message=tg_msg)


    def check_time_rules(self, current_prices, history):
        try:
            rules = self.db.get_time_rules()
            now_ms = time.time() * 1000 # Current time in ms
            
            for rule in rules:
                rule_id, metal, duration, percent = rule
                duration_mins = int(duration)
                percent = float(percent)
                
                # Retrieve history list for metal
                # Format: [{"t": ms, "y": price}, ...]
                candle_list = history.get(metal, [])
                if not candle_list: continue
                
                current_price = current_prices.get(metal)
                if not current_price: continue

                # Find data point closest to (now - duration)
                target_time_ms = now_ms - (duration_mins * 60 * 1000)
                
                # Find candle with t <= target_time from the *end* backwards (assuming sorted)
                # Or just iterate to find first one <= target
                # List is typically sorted by time ascending.
                # We want the price AT target_time (or closest before it)
                
                old_price = None
                
                # Reverse search for efficiency?
                # Find the latest candle that is <= target_time
                found_candle = None
                for candle in reversed(candle_list):
                    if candle["t"] <= target_time_ms:
                        found_candle = candle
                        break
                
                if found_candle:
                    old_price = found_candle["y"]
                    change_pct = (current_price - old_price) / old_price * 100
                    
                    # Volatility Check (Up or Down)
                    if abs(change_pct) >= percent:
                        direction_str = "YÜKSELİŞ" if change_pct > 0 else "DÜŞÜŞ"
                        direction_verb = "yükseldi" if change_pct > 0 else "düştü"
                        emoji_icon = "🟢 📈" if change_pct > 0 else "🔴 📉"
                        alarm_type = "high" if change_pct > 0 else "low"
                        
                        tts_msg = f"{metal} son {duration_mins} dakikada yüzde {abs(change_pct):.1f} {direction_verb}"
                        visual_msg = f"ANİ {direction_str}! {metal.upper()} %{abs(change_pct):.2f}"
                        
                        tg_msg = f"{emoji_icon} *ANİ {direction_str} UYARISI* {emoji_icon}\n\n"
                        tg_msg += f"• *Metal:* {metal.upper()}\n"
                        tg_msg += f"• *Süre:* Son {duration_mins} dakika\n"
                        tg_msg += f"• *Değişim:* %{change_pct:.2f}\n"
                        tg_msg += f"• *Eski Fiyat:* ${old_price:.2f}\n"
                        tg_msg += f"• *Güncel Fiyat:* ${current_price:.2f}"

                        self.trigger_alarm(visual_msg, alarm_type, metal, "red" if alarm_type=="low" else "green", tts_msg, telegram_message=tg_msg)
        except Exception as e:
            print(f"Time Rule Error: {e}")

    def trigger_alarm(self, message, sound_type="high", metal=None, color_override=None, tts_message=None, telegram_message=None):
        if metal and metal in self.state["muted"]:
            return

        # Update Web State
        self.state["alerts"][metal] = {
            "msg": message,
            "type": sound_type,
            "color": color_override or ("green" if sound_type=="high" else "red"),
            "timestamp": time.time()
        }

        # Telegram
        current_time = time.time()
        last_sent = self.last_telegram_sent.get(metal, 0)
        if metal and current_time - last_sent > 60:
             if self.telegram_enabled:
                 self.send_telegram(telegram_message if telegram_message else message)
                 self.last_telegram_sent[metal] = current_time

        # TTS
        if tts_message and self.tts_enabled:
            self.play_tts(tts_message)
        
        # WAV Sound
        if self.sound_enabled and PYGAME_AVAILABLE:
             try:
                 sound_file = f"sounds/{sound_type}.wav"
                 if os.path.exists(sound_file):
                     pygame.mixer.Sound(sound_file).play()
             except Exception as e:
                 print(f"Sound Error: {e}")

    def send_telegram(self, message):
        import requests
        token = self.db.get_config("telegram_token")
        chat_id = self.db.get_config("telegram_chat_id")
        if not token or not chat_id: return
        
        try:
            url = f"https://api.telegram.org/bot{token}/sendMessage"
            data = {"chat_id": chat_id, "text": message, "parse_mode": "Markdown"}
            requests.post(url, data=data, timeout=5)
        except Exception as e:
            print(f"TG Send Error: {e}")

    def play_tts(self, text):
        if not PYGAME_AVAILABLE: return
        try:
            timestamp = int(time.time())
            filename = f"alert_{timestamp}.mp3"
            tts = gTTS(text=text, lang='tr')
            tts.save(filename)
            
            if pygame.mixer.music.get_busy():
                pygame.mixer.music.stop()
            pygame.mixer.music.load(filename)
            pygame.mixer.music.play()
        except Exception as e:
             print(f"TTS Error: {e}")

    def get_web_data(self):
        # Prepare data structure for frontend API
        return {
            "prices": self.state["prices"],
            "alerts": self.state["alerts"],
            "monitoring": self.state["monitoring"],
            "muted": list(self.state["muted"].keys()),
            "settings": self.db.load_settings(), 
            "stop_loss_rules": self.db.get_time_rules() 
        }

    def get_metal_history(self, metal):
        # Return history for charting
        # History is now already in correct [{"t": ts, "y": price}] format from PriceMonitor
        return self.state.get("history", {}).get(metal, [])
